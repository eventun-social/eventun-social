"""Picture + voice -> talking video with LTX-2.5 on Modal.

POST https://WORKSPACE--lachbarn-video.modal.run  (header "Authorization: Bearer ID.SECRET", a Modal proxy auth token)
JSON {"image": base64 jpg/png, "audio": base64 wav/mp3 (1 to 15 s), "prompt": str, "seed": int} -> mp4, 768x1344, 24 fps.
Costs nothing while idle: the one GPU container stops 45 s after the last clip.
"""
import modal

REPO, MODELS = "Lightricks/LTX-2.5", "/models/ltx-2.5"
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
    .pip_install(f"ltx-core @ {LTX}ltx-core", f"ltx-pipelines @ {LTX}ltx-pipelines", "fastapi[standard]")
    .env({"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
)


@app.function(image=loader_image, volumes={"/models": volume}, timeout=3600, secrets=[modal.Secret.from_local_environ(["HF_TOKEN"])])
def download():
    """Once: put the model files (about 71 GB) on the volume. No GPU."""
    import os

    from huggingface_hub import snapshot_download

    snapshot_download(REPO, allow_patterns=list(FILES.values()), local_dir=MODELS, token=os.environ["HF_TOKEN"])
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

    def _make(self, image: bytes, audio: bytes, prompt: str, seed: int) -> bytes:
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

    @modal.fastapi_endpoint(method="POST", label="lachbarn-video", requires_proxy_auth=True)
    def video(self, item: dict):
        import base64
        import time

        from fastapi import Response

        try:
            t0 = time.time()
            out = self._make(base64.b64decode(item["image"]), base64.b64decode(item["audio"]), str(item.get("prompt", "")), int(item.get("seed", 11)))
            return Response(out, media_type="video/mp4", headers={"X-GPU-Seconds": f"{time.time() - t0:.1f}"})
        except (KeyError, ValueError) as e:
            return Response(str(e), status_code=400)
