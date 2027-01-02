"""Lachbarn on Modal: pictures with FLUX.2 klein, talking clips (picture + voice) with LTX-2.5.

One address for both: POST https://WORKSPACE--lachbarn-video.modal.run  (header "Authorization: Bearer ID.SECRET", a Modal proxy auth token)
  {"image": base64, "audio": base64 (1 to 15 s), "prompt": str, "seed": int, "size": [1088, 1920]}   order a clip, 24 fps (768x1344 without size)  -> {"id": ..}
  {"refs": [base64, ..], "prompt": str, "seed": int, "size": [576, 1024]}      order a picture                 -> {"id": ..}
  {"usage": 1}  -> the cost of the account this month, as saved at the last install
  {"get": id}   -> 202 while it works, then the mp4 or png, or 500 with the reason
Costs nothing while idle: the GPU machines stop by themselves shortly after the last order.
"""
import modal
import modal.exception

REPO, MODELS = "Lightricks/LTX-2.5", "/models/ltx-2.5"
KLEIN, KLEIN_DIR = "black-forest-labs/FLUX.2-klein-4B", "/models/klein"
FILES = {
    "transformer": "diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
    "text_encoder": "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
    "video_vae": "vae/ltx-2.5-video-vae-conv-bf16.safetensors",
    "audio_vae": "vae/ltx-2.5-audio-vae-bf16.safetensors",
    "upsampler": "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
}
LTX = "git+https://github.com/Lightricks/LTX-2@4f521619ae0029e8fbb64d555030c2b121a33b4f#subdirectory=packages/"
W, H, FPS = 768, 1344, 24

app = modal.App("lachbarn")
volume = modal.Volume.from_name("lachbarn-models", create_if_missing=True)
loader_image = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub")
gpu_image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install(f"ltx-core @ {LTX}ltx-core", f"ltx-pipelines @ {LTX}ltx-pipelines", "huggingface_hub")
    .env({"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
)
picture_image = modal.Image.debian_slim(python_version="3.12").pip_install("diffusers==0.41.0", "transformers<5.15", "accelerate", "safetensors", "torch", "torchvision", "pillow")
web_image = modal.Image.debian_slim(python_version="3.12").pip_install("fastapi[standard]")


@app.function(image=loader_image, volumes={"/models": volume}, timeout=3600, secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def download():
    """Once: put the model files (about 71 + 16 GB) on the volume. No GPU."""
    import os

    from huggingface_hub import snapshot_download

    snapshot_download(REPO, allow_patterns=list(FILES.values()), local_dir=MODELS, token=os.environ["HF_TOKEN"])
    snapshot_download(KLEIN, ignore_patterns=["flux-2-klein-4b.safetensors", "*.jpg"], local_dir=KLEIN_DIR)
    volume.commit()
    print({k: round(os.path.getsize(f"{MODELS}/{f}") / 1e9, 2) for k, f in FILES.items()})


@app.cls(image=gpu_image, gpu="RTX-PRO-6000", volumes={"/models": volume}, max_containers=1, scaledown_window=45,
         timeout=900, startup_timeout=900, memory=16384)
class Video:
    @modal.enter()
    def load(self):
        import torch
        from ltx_core.allocator_trim_strategy import AllocatorTrimStrategy
        from ltx_core.loader.placement import Placement, RetentionPolicy
        from ltx_core.loader.registry import ModelRegistry
        from ltx_pipelines.a2vid_two_stage import A2VidPipelineTwoStage
        from ltx_pipelines.utils.model_paths import ModelPaths

        p = {k: f"{MODELS}/{f}" for k, f in FILES.items()}
        on_gpu = Placement(torch.device("cuda"))
        self.pipe = A2VidPipelineTwoStage(
            model_paths=ModelPaths.from_split(transformer_path=p["transformer"], text_encoder_path=p["text_encoder"],
                                              video_vae_path=p["video_vae"], audio_vae_path=p["audio_vae"]),
            distilled_lora=[], spatial_upsampler_path=p["upsampler"], loras=[],
            registry=ModelRegistry(placement_policy=RetentionPolicy(clean=on_gpu, active=on_gpu)),
            alloc_trim_strategy=AllocatorTrimStrategy.DEFER,
        )

    @modal.method()
    def make(self, image: bytes, audio: bytes, prompt: str, seed: int, size=None) -> bytes:
        W, H = size or (globals()["W"], globals()["H"])  # multiples of 64; 1088x1920 = Full HD, about twice the time of 768x1344
        import math
        import pathlib
        import subprocess
        import tempfile
        import time

        import torch
        from ltx_core.components.guiders import MultiModalGuiderParams
        from ltx_core.model.video_vae import AUTO_TILING
        from ltx_pipelines.utils.constants import DISTILLED_SIGMAS
        from ltx_pipelines.utils.media_io import encode_media_segments
        from ltx_pipelines.utils.types import ImageConditioningInput

        t0 = time.time()
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            (d / "i").write_bytes(image)
            (d / "a").write_bytes(audio)
            run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
            run("ffmpeg", "-v", "error", "-y", "-i", str(d / "i"), "-frames:v", "1", "-vf",
                f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}", str(d / "i.png"))
            seconds = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(d / "a")))
            if not 1 <= seconds <= 15.05:
                raise ValueError(f"audio must be 1 to 15 seconds, got {seconds:.2f}")
            frames = max(1, math.ceil((seconds * FPS - 1) / 8)) * 8 + 1  # the model works on 8k+1 frames
            run("ffmpeg", "-v", "error", "-y", "-i", str(d / "a"), "-af", "apad", "-t", str(frames / FPS + 0.05), "-ac", "2",
                "-ar", "48000", "-c:a", "pcm_s16le", str(d / "a.wav"))
            with torch.inference_mode():
                chunks, _, _ = self.pipe.stream_chunks(
                    prompt=prompt, negative_prompt="", seed=seed, height=H, width=W, num_frames=frames, frame_rate=FPS,
                    num_inference_steps=8, video_guider_params=MultiModalGuiderParams(), stage_1_sigmas=DISTILLED_SIGMAS,
                    images=[ImageConditioningInput.at(str(d / "i.png"), 0, 1.0)], audio_path=str(d / "a.wav"),
                    audio_max_duration=frames / FPS, tiling_config=AUTO_TILING,
                )
                encode_media_segments(chunks, fps=FPS, output_path=d / "o.mp4", video_chunks_number=None, crf=17, preset="veryfast")
            print(f"clip {seconds:.2f} s, {frames} frames, {time.time() - t0:.1f} s GPU, peak {torch.cuda.max_memory_allocated() / 1e9:.1f} GB")
            return (d / "o.mp4").read_bytes()


@app.cls(image=picture_image, gpu="A10G", volumes={"/models": volume}, max_containers=1, scaledown_window=30, timeout=300, startup_timeout=600)
class Picture:
    @modal.enter()
    def load(self):
        import torch
        from diffusers import Flux2KleinPipeline

        self.pipe = Flux2KleinPipeline.from_pretrained(KLEIN_DIR, torch_dtype=torch.bfloat16)
        self.pipe.enable_model_cpu_offload()

    @modal.method()
    def make(self, refs: list[bytes], prompt: str, seed: int, size: list[int]) -> bytes:
        import io

        import torch
        from PIL import Image

        images = [Image.open(io.BytesIO(r)).convert("RGB") for r in refs]
        out = self.pipe(prompt=prompt, image=images or None, width=size[0], height=size[1], num_inference_steps=4, guidance_scale=1.0,
                        generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        b = io.BytesIO()
        out.save(b, "PNG")
        return b.getvalue()


@app.function(image=web_image, max_containers=2, volumes={"/models": volume})
@modal.fastapi_endpoint(method="POST", label="lachbarn-video", requires_proxy_auth=True)
def video(item: dict):
    import base64

    from fastapi import Response
    from fastapi.responses import JSONResponse

    if "usage" in item:  # what the account used, written by the workflow; answered only with the access key
        volume.reload()
        try:
            return {n: open(f"/models/{n}.json").read() for n in ("summary", "report", "rates")}
        except OSError as e:
            return JSONResponse({"error": str(e)}, status_code=500)
    if "get" in item:
        try:
            out = modal.FunctionCall.from_id(str(item["get"])).get(timeout=20)
        except modal.exception.FunctionTimeoutError as e:
            return JSONResponse({"error": f"took too long: {e}"}, status_code=500)
        except (TimeoutError, modal.exception.TimeoutError):
            return JSONResponse({"status": "working"}, status_code=202)
        except Exception as e:
            return JSONResponse({"error": f"{type(e).__name__}: {e}"[:1500]}, status_code=500)
        return Response(out, media_type="image/png" if out[:4] == b"\x89PNG" else "video/mp4")
    prompt, seed = str(item.get("prompt", "")), int(item.get("seed", 11))
    if "audio" in item:
        call = Video().make.spawn(base64.b64decode(item["image"]), base64.b64decode(item["audio"]), prompt, seed, item.get("size"))
    else:
        call = Picture().make.spawn([base64.b64decode(r) for r in item.get("refs", [])][:4], prompt, seed, list(item.get("size", [576, 1024])))
    return {"id": call.object_id}
