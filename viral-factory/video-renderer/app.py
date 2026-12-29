"""video-renderer: schneidet aus Clips, Standbildern, Stimme, Effekten und Musik
ein fertiges Instagram Reel (1080x1920, 30 fps, H.264 + AAC).

Endpunkte
  GET  /health            Status des Dienstes
  POST /upload            Datei (z. B. ElevenLabs MP3) ablegen, liefert "upload://..."
  POST /render            Render-Auftrag starten, liefert job_id
  GET  /jobs/{job_id}     Status und Ergebnis eines Auftrags
  GET  /videos/{datei}    fertiges MP4 (auch öffentlich über den Reverse Proxy)
  GET  /history           letzte Themen (Anti-Wiederholung)
  POST /history           Thema speichern oder aktualisieren
"""

from __future__ import annotations

import base64
import difflib
import gc
import json
import logging
import math
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import httpx
import numpy as np
import pyphen
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from fontTools.ttLib import TTFont
from PIL import ImageFont
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("video-renderer")

# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------


def env_str(name: str, default: str) -> str:
    """Leere Werte aus der .env zählen wie nicht gesetzt."""
    return os.getenv(name, "").strip() or default


WIDTH, HEIGHT, FPS = 1080, 1920, 30

DATA_DIR = Path(env_str("DATA_DIR", "/data"))
MUSIC_DIR = Path(env_str("MUSIC_DIR", "/music"))
MODEL_DIR = Path(env_str("MODEL_DIR", "/models"))
FONT_FILE = Path(env_str("FONT_FILE", "/app/fonts/Montserrat-ExtraBold.ttf"))
FONT_NAME = env_str("FONT_NAME", "Montserrat ExtraBold")

UPLOAD_DIR = DATA_DIR / "uploads"
WORK_DIR = DATA_DIR / "work"
OUTPUT_DIR = DATA_DIR / "output"
JOBS_DIR = DATA_DIR / "jobs"
HISTORY_FILE = DATA_DIR / "history.json"
for _directory in (UPLOAD_DIR, WORK_DIR, OUTPUT_DIR, JOBS_DIR):
    _directory.mkdir(parents=True, exist_ok=True)

WHISPER_MODEL = env_str("WHISPER_MODEL", "small")
WHISPER_THREADS = int(env_str("WHISPER_THREADS", "0"))
X264_PRESET = env_str("X264_PRESET", "medium")
X264_CRF = int(env_str("X264_CRF", "19"))
KEEP_DAYS = int(env_str("KEEP_DAYS", "30"))
INTERNAL_BASE_URL = env_str("INTERNAL_BASE_URL", "http://video-renderer:8000").rstrip("/")
PUBLIC_BASE_URL = env_str("PUBLIC_BASE_URL", "").rstrip("/")

# Lautheit in LUFS. Die Stimme ist die Referenz, Musik liegt deutlich darunter
# und wird während der Sprache zusätzlich per Sidechain abgesenkt.
VOICE_LUFS = -16.0
MUSIC_LUFS = float(env_str("MUSIC_LUFS", "-23"))
FINAL_LUFS = -14.0
SFX_PEAK_DB = -5.0

TAIL_SECONDS = 0.25  # kurzer Nachlauf, damit der Loop nahtlos wirkt
MIN_SECONDS, MAX_SECONDS = 3.0, 90.0  # Instagram Reels: mindestens 3 Sekunden
MIN_SCENE_SECONDS = 0.5
JUMP_CUT_EVERY = 1.8  # spätestens alle ~2 Sekunden ein neuer Bildausschnitt

# Untertitel: mittig im Bereich, den die Instagram-Oberfläche nicht verdeckt.
SUB_CENTER_Y = 1180
SUB_MAX_WIDTH = 820
SUB_EM = 104  # Schriftgröße in Pixeln (Geviert)
SUB_MIN_ONE_LINE_EM = 62  # darunter wird ein Riesenwort getrennt statt weiter verkleinert
SUB_MAX_WORDS, SUB_MAX_CHARS = 3, 18
SUB_OUTLINE, SUB_SHADOW = 9, 5

HOOK_SECONDS = 2.5
HOOK_TOP_Y = 270
HOOK_MAX_WIDTH = 840
HOOK_EM, HOOK_MIN_EM, HOOK_MAX_LINES = 84, 48, 3

NEON_YELLOW, NEON_GREEN = "FFE600", "39FF14"

MAX_DOWNLOAD_BYTES = 200 * 1024 * 1024
FFMPEG_TIMEOUT = 1800


class RenderError(Exception):
    """Fehler mit einer Meldung, die direkt im Telegram-Chat verständlich ist."""


# ---------------------------------------------------------------------------
# Datenmodell der API
# ---------------------------------------------------------------------------


class Scene(BaseModel):
    type: Literal["image", "video"]
    url: str = Field(min_length=1)
    text: str = Field(
        default="",
        description="Sprechertext dieser Szene. Der Schnitt sitzt dann genau auf dem ersten Wort. "
        "Leer = stumme Reaktionsszene, sie teilt sich die Zeit mit der Szene davor.",
    )
    duration: float = Field(default=2.5, gt=0, le=30, description="Gewichtung bzw. Dauer in Sekunden")
    effects: list[Literal["punch_in", "shake", "slow_zoom"]] = Field(default_factory=list)
    punch_at: float = Field(default=0.45, ge=0, le=1, description="Zeitpunkt des Punch-in, 0 bis 1")


class SoundEffect(BaseModel):
    url: str = Field(min_length=1)
    at: float | None = Field(default=None, ge=0, description="Sekunde im Video")
    at_scene: int | None = Field(
        default=None, ge=1, description="Szene (1 = erste), trifft deren Punch-in oder Schnitt"
    )
    at_word: str | None = Field(default=None, description="Wort, auf dem der Effekt sitzt")
    volume: float = Field(default=1.0, ge=0, le=2)


class RenderRequest(BaseModel):
    scenes: list[Scene] = Field(min_length=1, max_length=12)
    voice: str = Field(min_length=1, description="URL, upload://... oder data:audio/...;base64,...")
    script: str = Field(default="", description="Nur nötig, wenn die Szenen keinen text haben")
    hook_text: str = Field(default="", max_length=90)
    sfx: list[SoundEffect] = Field(default_factory=list, max_length=6)
    music: Literal["goofy", "epic", "doku", "chaos", "sad", "none"] = "goofy"
    highlight: Literal["yellow", "green", "auto"] = "yellow"


class HistoryEntry(BaseModel):
    topic: str = Field(min_length=1)
    format: str = Field(min_length=1)
    hook: str = ""
    job_id: str = ""
    status: str = "generated"


class Word(BaseModel):
    text: str
    start: float
    end: float


# ---------------------------------------------------------------------------
# FFmpeg-Helfer
# ---------------------------------------------------------------------------


def run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=FFMPEG_TIMEOUT,
            stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired as exc:
        raise RenderError(f"{command[0]} hat das Zeitlimit von {FFMPEG_TIMEOUT} s überschritten") from exc
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-12:])
        log.error("Befehl fehlgeschlagen: %s\n%s", " ".join(command), tail)
        raise RenderError(f"{command[0]} fehlgeschlagen: {tail[-900:]}")
    return result


def ffmpeg(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], cwd=cwd)


def probe(path: Path) -> dict[str, Any]:
    result = run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]
    )
    return json.loads(result.stdout or "{}")


def media_duration(path: Path) -> float:
    info = probe(path)
    candidates = [info.get("format", {}).get("duration")]
    candidates += [stream.get("duration") for stream in info.get("streams", [])]
    for value in candidates:
        try:
            seconds = float(value)
        except (TypeError, ValueError):
            continue
        if seconds > 0:
            return seconds
    return 0.0


def has_stream(path: Path, kind: Literal["video", "audio"]) -> bool:
    try:
        streams = probe(path).get("streams", [])
    except RenderError:
        return False
    return any(stream.get("codec_type") == kind for stream in streams)


def is_still(path: Path) -> bool:
    """Erkennt Bilder am Inhalt, nicht am Dateinamen oder an der Angabe im JSON."""
    name = probe(path).get("format", {}).get("format_name", "")
    return name == "image2" or name.endswith("_pipe")


def measure_lufs(path: Path) -> float | None:
    """Integrierte Lautheit. None bei Stille oder zu kurzem Material."""
    result = ffmpeg("-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-")
    match = re.search(r'"input_i"\s*:\s*"([^"]+)"', result.stderr)
    value = float(match.group(1)) if match else -math.inf
    return value if math.isfinite(value) and value > -70 else None


def measure_peak_db(path: Path) -> float | None:
    result = ffmpeg("-i", str(path), "-af", "volumedetect", "-f", "null", "-")
    match = re.search(r"max_volume:\s*(-?[\d.]+) dB", result.stderr)
    return float(match.group(1)) if match else None


# ---------------------------------------------------------------------------
# Dateien laden
# ---------------------------------------------------------------------------


def fetch(source: str, target: Path) -> Path:
    """Lädt http(s)-URL, upload://-Referenz oder data:-URI nach target."""
    if source.startswith("upload://"):
        path = UPLOAD_DIR / Path(source.removeprefix("upload://")).name
        if not path.is_file():
            raise RenderError(f"Upload nicht gefunden: {source}")
        shutil.copyfile(path, target)
        return target

    if source.startswith("data:"):
        try:
            target.write_bytes(base64.b64decode(source.split(",", 1)[1], validate=True))
        except (IndexError, ValueError) as exc:
            raise RenderError("Ungültige data:-URI") from exc
        return target

    if not source.startswith(("http://", "https://")):
        raise RenderError(f"Nicht unterstützte Quelle: {source[:80]}")

    last_error: Exception | None = None
    for attempt in range(4):
        try:
            with httpx.stream(
                "GET", source, follow_redirects=True, timeout=httpx.Timeout(120, connect=20)
            ) as response:
                response.raise_for_status()
                size = 0
                with target.open("wb") as handle:
                    for chunk in response.iter_bytes(1 << 16):
                        size += len(chunk)
                        if size > MAX_DOWNLOAD_BYTES:
                            raise RenderError(f"Datei größer als 200 MB: {source[:120]}")
                        handle.write(chunk)
            if size == 0:
                raise RenderError(f"Leere Datei: {source[:120]}")
            return target
        except httpx.HTTPStatusError as exc:
            code = exc.response.status_code
            last_error = RenderError(f"HTTP {code}")
            if code < 500 and code not in {408, 425, 429}:
                break  # 403/404 wird durch Wiederholen nicht besser
            time.sleep(2**attempt)
        except httpx.HTTPError as exc:
            last_error = exc
            log.warning("Download-Versuch %d fehlgeschlagen: %s", attempt + 1, exc)
            time.sleep(2**attempt)
    raise RenderError(f"Download fehlgeschlagen: {source[:120]} ({last_error})")


# ---------------------------------------------------------------------------
# Text: Wörter zerlegen und mit der Sprachaufnahme abgleichen
# ---------------------------------------------------------------------------


def split_words(text: str) -> list[str]:
    """Zerlegt Text in Anzeigewörter. Regie-Tags fallen weg, lose Satzzeichen
    hängen am vorherigen Wort."""
    text = re.sub(r"<[^>]*>|\[[^\]]*\]", " ", text)
    words: list[str] = []
    for token in text.split():
        if any(char.isalnum() for char in token) or not words:
            words.append(token)
        elif token not in {"–", "—", "-"}:
            words[-1] += token
    return [word for word in words if any(char.isalnum() for char in word)]


def normalize(word: str) -> str:
    word = word.lower().replace("ß", "ss").replace("€", "euro")
    return "".join(char for char in word if char.isalnum())


def spread(words: list[str], start: float, end: float) -> list[Word]:
    """Verteilt Wörter proportional zu ihrer Länge auf ein Zeitfenster."""
    weights = [len(normalize(word)) + 2 for word in words]
    total = sum(weights)
    result, position = [], start
    for word, weight in zip(words, weights):
        length = (end - start) * weight / total
        result.append(Word(text=word, start=position, end=position + length))
        position += length
    return result


def transcribe(voice: Path) -> list[Word]:
    """Wortgenaue Zeitstempel mit faster-whisper. Das Modell wird nach jedem
    Auftrag freigegeben, damit der Server zwischen den Videos keinen RAM verliert."""
    from faster_whisper import WhisperModel

    # Selbst dekodieren statt den Pfad zu übergeben: faster-whisper 1.2.1 ruft PyAV
    # mit einem Parameter auf, den aktuelle PyAV-Versionen nicht mehr kennen.
    samples = voice.with_suffix(".f32")
    ffmpeg("-i", str(voice), "-ac", "1", "-ar", "16000", "-f", "f32le", str(samples))

    model = WhisperModel(
        WHISPER_MODEL,
        device="cpu",
        compute_type="int8",
        cpu_threads=WHISPER_THREADS,
        download_root=str(MODEL_DIR),
    )
    try:
        segments, _ = model.transcribe(
            np.fromfile(samples, dtype=np.float32),
            language="de",
            beam_size=5,
            word_timestamps=True,
            condition_on_previous_text=False,
        )
        return [
            Word(text=word.word.strip(), start=float(word.start), end=float(word.end))
            for segment in segments
            for word in (segment.words or [])
            if normalize(word.word)
        ]
    finally:
        del model
        gc.collect()


def align_script(script: list[str], heard: list[Word], duration: float) -> list[Word]:
    """Legt die Whisper-Zeiten auf den Originaltext. So stehen im Untertitel nie
    Hörfehler, sondern exakt das Skript."""
    timed: list[Word | None] = [None] * len(script)
    matcher = difflib.SequenceMatcher(
        a=[normalize(word) for word in script], b=[normalize(word.text) for word in heard], autojunk=False
    )
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag in ("delete", "insert"):
            continue
        if a1 - a0 == b1 - b0:
            for offset in range(a1 - a0):
                source = heard[b0 + offset]
                timed[a0 + offset] = Word(text=script[a0 + offset], start=source.start, end=source.end)
        else:
            timed[a0:a1] = spread(script[a0:a1], heard[b0].start, heard[b1 - 1].end)

    # Lücken: Skriptwörter, die Whisper nicht gehört hat, zwischen die Nachbarn legen.
    index = 0
    while index < len(timed):
        if timed[index] is not None:
            index += 1
            continue
        stop = index
        while stop < len(timed) and timed[stop] is None:
            stop += 1
        first = index
        previous = timed[index - 1] if index > 0 else None
        following = timed[stop] if stop < len(timed) else None
        left = previous.end if previous else 0.0
        right = following.start if following else max(duration, left)
        if right - left < 0.12 * (stop - index) and previous is not None:
            first, left = index - 1, previous.start
        timed[first:stop] = spread(script[first:stop], left, max(right, left + 0.05))
        index = stop

    return tidy([word for word in timed if word is not None], duration)


def tidy(words: list[Word], duration: float) -> list[Word]:
    """Sorgt für streng aufsteigende Zeiten innerhalb der Aufnahme."""
    cursor = 0.0
    for word in words:
        word.start = min(max(word.start, cursor), max(duration - 0.02, 0.0))
        word.end = min(max(word.end, word.start + 0.02), duration)
        cursor = word.end
    return words


def speech_regions(voice: Path, duration: float) -> list[tuple[float, float]]:
    """Abschnitte, in denen gesprochen wird (Gegenstück zu silencedetect)."""
    output = ffmpeg(
        "-i", str(voice), "-af", "silencedetect=noise=-38dB:d=0.22", "-f", "null", "-"
    ).stderr
    starts = [float(value) for value in re.findall(r"silence_start: (-?[\d.]+)", output)]
    ends = [float(value) for value in re.findall(r"silence_end: (-?[\d.]+)", output)]
    regions, cursor = [], 0.0
    for number, silence_start in enumerate(starts):
        if silence_start - cursor > 0.05:
            regions.append((cursor, silence_start))
        cursor = ends[number] if number < len(ends) else duration
    if duration - cursor > 0.05:
        regions.append((cursor, duration))
    return regions or [(0.0, duration)]


def estimate_words(script: list[str], voice: Path, duration: float) -> list[Word]:
    """Rückfallebene ohne Whisper: verteilt das Skript auf die Sprechabschnitte."""
    regions = speech_regions(voice, duration)
    spoken = sum(end - start for start, end in regions)

    def to_real_time(position: float) -> float:
        for start, end in regions:
            if position <= end - start:
                return start + position
            position -= end - start
        return regions[-1][1]

    words = [
        Word(text=word.text, start=to_real_time(word.start + 0.001), end=to_real_time(word.end))
        for word in spread(script, 0.0, spoken)
    ]
    return tidy(words, duration)


def time_words(script: list[str], voice: Path, duration: float, warnings: list[str]) -> tuple[list[Word], str]:
    try:
        heard = transcribe(voice)
    except Exception as exc:  # Modell-Download, RAM, defekte Datei: das Video soll trotzdem fertig werden
        log.exception("Whisper fehlgeschlagen")
        warnings.append(f"Whisper nicht verfügbar, Zeitstempel geschätzt ({type(exc).__name__})")
        heard = []

    if not script:
        return tidy(heard, duration), "whisper"
    if not heard:
        if not any("Whisper" in warning for warning in warnings):
            warnings.append("Whisper hat keine Sprache erkannt, Zeitstempel geschätzt")
        return estimate_words(script, voice, duration), "estimate"

    matcher = difflib.SequenceMatcher(
        a=[normalize(word) for word in script], b=[normalize(word.text) for word in heard], autojunk=False
    )
    if matcher.ratio() < 0.35:
        # Whisper erfindet bei unklarem Ton gern Sätze. Solchen Zeiten nicht vertrauen.
        warnings.append("Stimme und Skript passen kaum zusammen, Zeitstempel geschätzt, bitte Video prüfen")
        return estimate_words(script, voice, duration), "estimate"
    return align_script(script, heard, duration), "whisper"


# ---------------------------------------------------------------------------
# Zeitplan der Szenen
# ---------------------------------------------------------------------------


def plan_scenes(scenes: list[Scene], words: list[Word], total_frames: int) -> list[int]:
    """Liefert die Schnittpunkte in Frames, inklusive 0 und total_frames."""
    count = len(scenes)
    cuts = [0.0] * (count + 1)
    cuts[count] = float(total_frames)

    anchors: dict[int, float] = {0: 0.0, count: float(total_frames)}
    position = 0
    for index, scene in enumerate(scenes):
        length = len(split_words(scene.text))
        if length and index > 0 and position < len(words):
            # Zwei Frames vor dem Wort schneiden: das Bild kommt gefühlt genau auf den Ton.
            anchors[index] = max(words[position].start * FPS - 2, 0.0)
        position += length

    known = sorted(anchors)
    for left, right in zip(known, known[1:]):
        weights = [scenes[index].duration for index in range(left, right)]
        span, cursor = anchors[right] - anchors[left], anchors[left]
        for index, weight in zip(range(left, right), weights):
            cuts[index] = cursor
            cursor += span * weight / sum(weights)

    minimum = min(MIN_SCENE_SECONDS * FPS, total_frames / count)
    # Erst rückwärts: zu kurze Szenen holen sich Zeit von der Szene davor, die Wortanker bleiben stehen.
    for index in range(count - 1, 0, -1):
        cuts[index] = min(cuts[index], cuts[index + 1] - minimum)
    for index in range(1, count):
        cuts[index] = max(cuts[index], cuts[index - 1] + minimum)
    return [round(value) for value in cuts]


def nearest_word_start(words: list[Word], moment: float, tolerance: float) -> float:
    starts = [word.start for word in words if abs(word.start - moment) <= tolerance]
    return min(starts, key=lambda start: abs(start - moment)) if starts else moment


def punch_frame(scene: Scene, first: int, last: int, words: list[Word]) -> int | None:
    """Frame des Punch-in innerhalb der Szene, eingerastet auf den nächsten Wortanfang."""
    if "punch_in" not in scene.effects:
        return None
    length = last - first
    moment = (first + scene.punch_at * length) / FPS
    snapped = round(nearest_word_start(words, moment, 0.35) * FPS) - first
    return max(0, min(snapped, max(length - 8, 0)))


def jump_cuts(first: int, last: int, punch: int | None, words: list[Word]) -> list[int]:
    """Zusätzliche Ausschnittwechsel in langen Szenen, immer auf einem Wortanfang."""
    length, step = last - first, JUMP_CUT_EVERY * FPS
    guard = round(0.7 * FPS)
    result: list[int] = []
    position = step
    while position < length - guard:
        frame = round(nearest_word_start(words, (first + position) / FPS, 0.5) * FPS) - first
        clear_of_punch = punch is None or frame <= punch - guard
        if guard <= frame <= length - guard and clear_of_punch and (not result or frame - result[-1] >= guard):
            result.append(frame)
        position = max(position, frame) + step
    return result


# ---------------------------------------------------------------------------
# Szenen rendern: Punch-in, Kamerawackeln, Zoomfahrt
# ---------------------------------------------------------------------------


def camera_filter(scene: Scene, frames: int, punch: int | None, jumps: list[int]) -> str:
    """Virtuelle Kamera über den perspective-Filter (subpixelgenau, ohne Zittern)."""
    n = "(in-1)"
    shaking = "shake" in scene.effects
    base = 1.07 if shaking else 1.0

    zoom = f"{base:.4f}"
    for number, frame in enumerate(jumps):
        level = base * (1.16 if number % 2 == 0 else 1.0)
        zoom = f"if(lt({n},{frame}),{zoom},{level:.4f})"

    if "slow_zoom" in scene.effects or (scene.type == "image" and punch is None):
        zoom = f"({zoom})*(1+0.09*{n}/{max(frames - 1, 1)})"
    elif scene.type == "image":
        zoom = f"({zoom})*(1+0.03*{n}/{max(frames - 1, 1)})"

    if punch is not None:
        # Federnder Zoom: in ~3 Frames drin, leichtes Überschwingen, dann Stillstand.
        t = f"(({n}-{punch})/{FPS})"
        zoom = f"({zoom})*(1+if(lt({n},{punch}),0,0.34*(1-exp(-20*{t})*cos(24*{t}))))"

    shake_x = shake_y = "0"
    if shaking:
        start = punch or 0
        t = f"(({n}-{start})/{FPS})"
        strength = f"if(lt({n},{start}),0,0.18+0.82*exp(-3.2*{t}))"
        shake_x = f"{strength}*(17*sin(61*{t})+9*sin(97*{t}+1.3))"
        shake_y = f"{strength}*(20*sin(73*{t}+0.7)+10*sin(113*{t}+2.1))"

    # Fokus leicht über der Mitte, dort sitzen in 9:16-Bildern die Gesichter.
    focus_x, focus_y = 0.5, 0.42
    left = f"clip({focus_x}*W*(1-1/({zoom}))+{shake_x},0,W-W/({zoom}))"
    top = f"clip({focus_y}*H*(1-1/({zoom}))+{shake_y},0,H-H/({zoom}))"
    right, bottom = f"{left}+W/({zoom})", f"{top}+H/({zoom})"
    return (
        f"perspective=x0='{left}':y0='{top}':x1='{right}':y1='{top}'"
        f":x2='{left}':y2='{bottom}':x3='{right}':y3='{bottom}'"
        ":interpolation=cubic:sense=source:eval=frame"
    )


def render_scene(
    scene: Scene, source: Path, target: Path, frames: int, punch: int | None, jumps: list[int]
) -> None:
    seconds = frames / FPS
    cover = (
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos"
        f":out_color_matrix=bt709:out_range=tv,crop={WIDTH}:{HEIGHT},setsar=1,format=yuv420p"
    )
    camera = camera_filter(scene, frames, punch, jumps)

    if scene.type == "image":
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", str(source)]
        chain = f"{cover},{camera}"
    else:
        clip = media_duration(source)
        if clip <= 0:
            raise RenderError("Ein Video-Clip hat keine gültige Dauer")
        # KI-Clips wirken oft träge: bis 1,25x schneller, höchstens 1,3x langsamer.
        speed = min(max(clip / seconds, 1 / 1.3), 1.25)
        inputs = ["-i", str(source)]
        chain = (
            f"setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},"
            f"tpad=stop_mode=clone:stop_duration={seconds:.3f},{cover},{camera}"
        )

    ffmpeg(
        *inputs,
        "-an",
        "-vf",
        chain,
        "-frames:v",
        str(frames),
        "-r",
        str(FPS),
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-crf",
        "12",
        str(target),
    )


# ---------------------------------------------------------------------------
# Untertitel und Hook (ASS)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def font_info() -> tuple[ImageFont.FreeTypeFont, float, frozenset[int]]:
    """Messfont, Umrechnung Geviert -> ASS-Fontsize, vorhandene Zeichen."""
    with TTFont(FONT_FILE) as font:
        os2, units = font["OS/2"], font["head"].unitsPerEm
        ratio = (os2.usWinAscent + os2.usWinDescent) / units
        glyphs = frozenset(font.getBestCmap())
    return ImageFont.truetype(str(FONT_FILE), 200), ratio, glyphs


def text_width(text: str, em: float) -> float:
    return font_info()[0].getlength(text) * em / 200


def ass_size(em: float) -> int:
    return round(em * font_info()[1])


def fit_em(text: str, em: float, max_width: float) -> float:
    return min(em, em * max_width / max(text_width(text, em), 1))


def clean(text: str) -> str:
    """Entfernt Zeichen ohne Glyphe (Emojis) und ASS-Steuerzeichen."""
    text = text.replace("{", "(").replace("}", ")").replace("\\", "/")
    glyphs = font_info()[2]
    return " ".join("".join(char if ord(char) in glyphs else " " for char in text).split())


def ass_time(seconds: float) -> str:
    centis = max(round(seconds * 100), 0)
    return f"{centis // 360000}:{centis // 6000 % 60:02d}:{centis // 100 % 60:02d}.{centis % 100:02d}"


def ass_color(rgb: str) -> str:
    return f"&H00{rgb[4:6]}{rgb[2:4]}{rgb[0:2]}&"


def hyphenate(word: str, lines: int) -> list[str]:
    """Trennt ein langes Kompositum an deutschen Silbengrenzen in möglichst gleich lange Zeilen."""
    positions = [p for p in pyphen.Pyphen(lang="de_DE").positions(word) if 3 <= p <= len(word) - 3]
    breaks: list[int] = []
    for number in range(1, lines):
        ahead = [p for p in positions if not breaks or p >= breaks[-1] + 3]
        if ahead:
            breaks.append(min(ahead, key=lambda p: abs(p - len(word) * number / lines)))
    edges = [0, *breaks, len(word)]
    return [
        word[left:right] + ("-" if right < len(word) and word[right - 1] != "-" else "")
        for left, right in zip(edges, edges[1:])
    ]


def make_blocks(words: list[Word]) -> list[list[Word]]:
    """Höchstens 3 Wörter und 18 Zeichen pro Einblendung, Satzenden und Pausen trennen."""
    blocks: list[list[Word]] = []
    for word in words:
        if blocks:
            current = blocks[-1]
            chars = sum(len(item.text) + 1 for item in current) + len(word.text)
            fits = len(current) < SUB_MAX_WORDS and chars <= SUB_MAX_CHARS
            pause = word.start - current[-1].end > 0.45
            sentence_end = current[-1].text.rstrip("\"'“”»«)")[-1:] in {".", "!", "?", ":", "…"}
            if fits and not pause and not sentence_end:
                current.append(word)
                continue
        blocks.append([word])
    return blocks


def subtitle_events(words: list[Word], total: float, highlight: str) -> list[str]:
    cleaned = []
    for word in words:
        text = clean(word.text)
        if text:
            cleaned.append(Word(text=text, start=word.start, end=word.end))

    blocks = make_blocks(cleaned)
    usable = SUB_MAX_WIDTH - 2 * SUB_OUTLINE
    events: list[str] = []
    for number, block in enumerate(blocks):
        color = {"yellow": NEON_YELLOW, "green": NEON_GREEN}.get(
            highlight, NEON_YELLOW if number % 2 == 0 else NEON_GREEN
        )
        next_start = blocks[number + 1][0].start if number + 1 < len(blocks) else total
        block_end = next_start if next_start - block[-1].end < 0.6 else block[-1].end + 0.3

        pieces = [item.text for item in block]
        em = fit_em(" ".join(pieces), SUB_EM, usable)
        if len(block) == 1:
            word_text = pieces[0]
            for lines in (2, 3, 4):
                if em >= SUB_MIN_ONE_LINE_EM:
                    break
                parts = hyphenate(word_text, lines)
                em = fit_em(max(parts, key=lambda part: text_width(part, 100)), SUB_EM, usable)
                pieces = [r"\N".join(parts)]

        for active, word in enumerate(block):
            start = word.start if active else block[0].start
            end = block[active + 1].start if active + 1 < len(block) else block_end
            if ass_time(start) == ass_time(end):
                continue
            pop = r"\fscx84\fscy84\t(0,90,\fscx100\fscy100)" if active == 0 else ""
            line = " ".join(
                f"{{\\1c{ass_color(color if index == active else 'FFFFFF')}}}{piece}"
                for index, piece in enumerate(pieces)
            )
            events.append(
                f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Sub,,0,0,0,,"
                f"{{\\an5\\pos({WIDTH // 2},{SUB_CENTER_Y})\\fs{ass_size(em)}{pop}}}{line}"
            )
    return events


def wrap_text(text: str, em: float, max_width: float) -> list[str]:
    lines: list[str] = []
    for word in text.split():
        if lines and text_width(f"{lines[-1]} {word}", em) <= max_width:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def rounded_box(width: int, height: int, radius: int) -> str:
    k = round(radius * 0.45)  # Bézier-Näherung für Viertelkreise
    w, h, r = width, height, radius
    return (
        f"m {r} 0 l {w - r} 0 b {w - k} 0 {w} {k} {w} {r} l {w} {h - r} b {w} {h - k} {w - k} {h} {w - r} {h} "
        f"l {r} {h} b {k} {h} 0 {h - k} 0 {h - r} l 0 {r} b 0 {k} {k} 0 {r} 0"
    )


def hook_events(text: str, total: float) -> list[str]:
    text = clean(text)
    if not text:
        return []
    em = float(HOOK_EM)
    lines = wrap_text(text, em, HOOK_MAX_WIDTH)
    while em > HOOK_MIN_EM and (
        len(lines) > HOOK_MAX_LINES or max(text_width(line, em) for line in lines) > HOOK_MAX_WIDTH
    ):
        em -= 2
        lines = wrap_text(text, em, HOOK_MAX_WIDTH)
    widest = max(text_width(line, em) for line in lines)
    if widest > HOOK_MAX_WIDTH:
        em *= HOOK_MAX_WIDTH / widest
        widest = HOOK_MAX_WIDTH

    line_height = ass_size(em)
    box_width = round(widest + 84)
    box_height = round(line_height * len(lines) + 44)
    center_y = HOOK_TOP_Y + box_height // 2
    times = f"{ass_time(0)},{ass_time(min(HOOK_SECONDS, total))}"
    # Ab Frame 0 sichtbar: das erste Bild ist zugleich Vorschaubild und Scroll-Stopper.
    motion = rf"\an5\pos({WIDTH // 2},{center_y})\fad(0,140)\fscx92\fscy92\t(0,130,\fscx100\fscy100)"
    return [
        f"Dialogue: 5,{times},Box,,0,0,0,,{{{motion}\\p1}}{rounded_box(box_width, box_height, 34)}",
        f"Dialogue: 6,{times},Hook,,0,0,0,,{{{motion}\\fs{line_height}}}" + r"\N".join(lines),
    ]


def build_ass(words: list[Word], hook: str, total: float, highlight: str) -> str:
    white, black = "&H00FFFFFF", "&H00000000"
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT_NAME},{ass_size(SUB_EM)},{white},{white},{black},&H64000000,0,0,0,0,100,100,0,0,1,{SUB_OUTLINE},{SUB_SHADOW},5,0,0,0,1
Style: Hook,{FONT_NAME},{ass_size(HOOK_EM)},&H00141414,{white},{black},{black},0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Box,{FONT_NAME},20,{white},{white},{black},&H78000000,0,0,0,0,100,100,0,0,1,0,8,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = subtitle_events(words, total, highlight) + hook_events(hook, total)
    return header + "\n".join(events) + "\n"


# ---------------------------------------------------------------------------
# Ton
# ---------------------------------------------------------------------------


def prepare_voice(source: Path, target: Path) -> float:
    """Stille am Anfang und Ende entfernen, Lautheit angleichen, 48 kHz Stereo."""
    if not has_stream(source, "audio"):
        raise RenderError("Die Sprachdatei enthält keinen Ton")
    trim = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.03"
    trimmed = target.with_name("voice_trimmed.wav")
    ffmpeg(
        "-i",
        str(source),
        "-vn",
        "-af",
        f"aresample=48000,{trim},areverse,{trim},areverse",
        "-ac",
        "2",
        str(trimmed),
    )
    level = measure_lufs(trimmed) if media_duration(trimmed) > 0 else None
    if level is None:
        raise RenderError("Die Sprachdatei ist stumm")
    ffmpeg(
        "-i",
        str(trimmed),
        "-af",
        f"volume={VOICE_LUFS - level:.2f}dB,alimiter=limit=0.9:level=false",
        "-ar",
        "48000",
        str(target),
    )
    return media_duration(target)


def sfx_moment(
    effect: SoundEffect,
    scenes: list[Scene],
    cuts: list[int],
    punches: list[int | None],
    words: list[Word],
    warnings: list[str],
) -> float | None:
    if effect.at_word:
        cue = normalize(effect.at_word)
        for word in words:
            if cue and cue in normalize(word.text):
                return word.start
        warnings.append(f"Soundeffekt: Wort „{effect.at_word}“ nicht im Skript gefunden")
    if effect.at_scene is not None:
        index = min(effect.at_scene, len(scenes)) - 1
        return (cuts[index] + (punches[index] or 0)) / FPS
    return effect.at


def find_music(name: str, warnings: list[str]) -> Path | None:
    if name == "none":
        return None
    path = MUSIC_DIR / f"{name}.mp3"
    if path.is_file() and has_stream(path, "audio"):
        return path
    warnings.append(f"Musik {name}.mp3 fehlt im Ordner ./music, Video ohne Musik gerendert")
    return None


def mix_audio(
    voice: Path,
    music: Path | None,
    effects: list[tuple[Path, float, float]],
    total: float,
    target: Path,
) -> None:
    """Stimme + Effekte + Musik mit Sidechain-Ducking, danach -14 LUFS."""
    inputs = ["-i", str(voice)]
    stereo = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    graph: list[str] = []
    mix = ["[voice]"]

    if music is None:
        graph.append(f"[0:a]{stereo},apad,atrim=0:{total:.3f}[voice]")
    else:
        graph.append(f"[0:a]{stereo},apad,atrim=0:{total:.3f},asplit=2[voice][key]")
        level = measure_lufs(music)
        gain = MUSIC_LUFS - level if level is not None else 0.0
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        graph.append(
            f"[1:a]{stereo},atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={gain:.2f}dB,"
            f"afade=t=out:st={max(total - 0.2, 0):.3f}:d=0.2[bed]"
        )
        graph.append("[bed][key]sidechaincompress=threshold=0.02:ratio=4:attack=12:release=300:knee=4[ducked]")
        mix.append("[ducked]")

    for number, (path, moment, volume) in enumerate(effects):
        peak = measure_peak_db(path)
        gain = SFX_PEAK_DB - peak if peak is not None else 0.0
        index = inputs.count("-i")
        inputs += ["-i", str(path)]
        delay = round(moment * 1000)
        graph.append(
            f"[{index}:a]silenceremove=start_periods=1:start_threshold=-50dB,{stereo},"
            f"volume={gain:.2f}dB,volume={volume:.2f},adelay={delay}:all=1,"
            f"apad,atrim=0:{total:.3f}[fx{number}]"
        )
        mix.append(f"[fx{number}]")

    graph.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0[out]")
    raw = target.with_name("mix_raw.wav")
    ffmpeg(
        *inputs, "-filter_complex", ";".join(graph), "-map", "[out]", "-c:a", "pcm_f32le", "-ar", "48000", str(raw)
    )

    level = measure_lufs(raw)
    gain = FINAL_LUFS - level if level is not None else 0.0
    # Der Limiter rechnet 4-fach überabgetastet: so bleiben auch True Peaks unter -1 dB.
    ffmpeg(
        "-i",
        str(raw),
        "-af",
        f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=60,aresample=48000",
        "-c:a",
        "pcm_s16le",
        str(target),
    )


# ---------------------------------------------------------------------------
# Gesamter Render-Auftrag
# ---------------------------------------------------------------------------


def render(job_id: str, request: RenderRequest, progress) -> dict[str, Any]:
    work = WORK_DIR / job_id
    work.mkdir(parents=True, exist_ok=True)
    warnings: list[str] = []
    began = time.monotonic()

    try:
        progress("Dateien laden")
        voice = work / "voice.wav"
        voice_seconds = prepare_voice(fetch(request.voice, work / "voice_source"), voice)
        total_frames = math.ceil(max(voice_seconds + TAIL_SECONDS, MIN_SECONDS) * FPS)
        total = total_frames / FPS
        if total > MAX_SECONDS:
            raise RenderError(f"Die Stimme ist {voice_seconds:.0f} s lang, erlaubt sind {MAX_SECONDS:.0f} s")

        sources = []
        for number, scene in enumerate(request.scenes, start=1):
            path = fetch(scene.url, work / f"scene_{number}_source")
            if not has_stream(path, "video"):
                raise RenderError(f"Szene {number}: Datei ist kein lesbares Bild oder Video")
            scene.type = "image" if is_still(path) else "video"
            sources.append(path)

        effect_files: list[tuple[SoundEffect, Path]] = []
        for number, effect in enumerate(request.sfx, start=1):
            try:
                path = fetch(effect.url, work / f"sfx_{number}_source")
                if not has_stream(path, "audio"):
                    raise RenderError("keine Tonspur")
                effect_files.append((effect, path))
            except RenderError as exc:
                warnings.append(f"Soundeffekt {number} übersprungen: {exc}")

        progress("Untertitel berechnen")
        script_text = " ".join(scene.text for scene in request.scenes if scene.text.strip())
        script = split_words(script_text or request.script)
        words, timing = time_words(script, voice, voice_seconds, warnings)

        cuts = plan_scenes(request.scenes, words, total_frames)
        punches: list[int | None] = []
        parts: list[Path] = []
        for index, (scene, source) in enumerate(zip(request.scenes, sources)):
            progress(f"Szene {index + 1} von {len(sources)} rendern")
            first, last = cuts[index], cuts[index + 1]
            punch = punch_frame(scene, first, last, words)
            punches.append(punch)
            part = work / f"part_{index + 1}.mkv"
            render_scene(scene, source, part, last - first, punch, jump_cuts(first, last, punch, words))
            parts.append(part)

        progress("Ton mischen")
        placed: list[tuple[Path, float, float]] = []
        for effect, path in effect_files:
            moment = sfx_moment(effect, request.scenes, cuts, punches, words, warnings)
            if moment is None:
                warnings.append("Soundeffekt ohne gültigen Zeitpunkt weggelassen")
            else:
                placed.append((path, min(moment, total - 0.2), effect.volume))
        mixed = work / "mix.wav"
        mix_audio(voice, find_music(request.music, warnings), placed, total, mixed)

        progress("Endfassung schreiben")
        (work / "captions.ass").write_text(
            build_ass(words, request.hook_text, total, request.highlight), encoding="utf-8"
        )
        inputs: list[str] = []
        for part in parts:
            inputs += ["-i", part.name]
        streams = "".join(f"[{index}:v]" for index in range(len(parts)))
        graph = (
            f"{streams}concat=n={len(parts)}:v=1:a=0,"
            f"ass=captions.ass:fontsdir={FONT_FILE.parent},format=yuv420p[video]"
        )
        name = f"{datetime.now(timezone.utc):%Y-%m-%d}-{job_id}.mp4"
        draft = work / "final.mp4"
        ffmpeg(
            *inputs,
            "-i",
            mixed.name,
            "-filter_complex",
            graph,
            "-map",
            "[video]",
            "-map",
            f"{len(parts)}:a",
            "-frames:v",
            str(total_frames),
            "-t",
            f"{total:.3f}",
            # Vorgaben der Instagram Graph API: H.264 4:2:0, geschlossene GOP,
            # AAC 48 kHz, moov-Atom vorn, keine Edit-Listen.
            *("-c:v", "libx264", "-preset", X264_PRESET, "-crf", str(X264_CRF)),
            *("-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p"),
            *("-maxrate", "12M", "-bufsize", "24M", "-r", str(FPS), "-g", str(FPS * 2), "-bf", "0"),
            *("-flags", "+cgop", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"),
            *("-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"),
            *("-movflags", "+faststart", "-use_editlist", "0", draft.name),
            cwd=work,
        )
        shutil.move(draft, OUTPUT_DIR / name)
        size = (OUTPUT_DIR / name).stat().st_size
        return {
            "video_file": name,
            "video_url": f"{INTERNAL_BASE_URL}/videos/{name}",
            "public_url": f"{PUBLIC_BASE_URL}/videos/{name}" if PUBLIC_BASE_URL else "",
            "duration": round(total, 2),
            "size_mb": round(size / 1_000_000, 2),
            "word_count": len(words),
            "timing_source": timing,
            "scene_starts": [round(cut / FPS, 2) for cut in cuts[:-1]],
            "sfx_times": [round(moment, 2) for _, moment, _ in placed],
            "render_seconds": round(time.monotonic() - began, 1),
            "warnings": warnings,
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ---------------------------------------------------------------------------
# Auftragsverwaltung
# ---------------------------------------------------------------------------

executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="render")
file_lock = threading.Lock()


def write_json(path: Path, data: Any) -> None:
    """Atomar schreiben, damit nach einem Absturz nie eine halbe Datei übrig bleibt."""
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def save_job(job: dict[str, Any]) -> None:
    job["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(JOBS_DIR / f"{job['job_id']}.json", job)


def run_job(job: dict[str, Any], request: RenderRequest) -> None:
    def progress(step: str) -> None:
        log.info("[%s] %s", job["job_id"], step)
        job["step"] = step
        save_job(job)

    job["status"] = "processing"
    try:
        job["result"] = render(job["job_id"], request, progress)
        job["status"], job["step"] = "done", "fertig"
    except RenderError as exc:
        job["status"], job["error"] = "failed", str(exc)
    except Exception as exc:
        log.exception("[%s] Unerwarteter Fehler", job["job_id"])
        job["status"], job["error"] = "failed", f"{type(exc).__name__}: {exc}"
    save_job(job)
    log.info("[%s] %s", job["job_id"], job["status"])
    cleanup()


def cleanup() -> None:
    """Löscht Uploads, Aufträge und Videos, die älter als KEEP_DAYS sind."""
    limit = time.time() - KEEP_DAYS * 86400
    for directory in (UPLOAD_DIR, JOBS_DIR, OUTPUT_DIR):
        for path in directory.iterdir():
            if path.is_file() and path.stat().st_mtime < limit:
                path.unlink(missing_ok=True)


def recover() -> None:
    """Nach einem Neustart: abgebrochene Aufträge ehrlich als fehlgeschlagen melden."""
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    for path in JOBS_DIR.glob("*.json"):
        try:
            job = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            path.unlink(missing_ok=True)
            continue
        if job.get("status") in {"queued", "processing"}:
            job.update(status="failed", error="Dienst wurde während des Renderns neu gestartet")
            save_job(job)


def preload_whisper() -> None:
    """Lädt das Modell einmalig herunter, damit das erste Video nicht darauf wartet."""
    try:
        from faster_whisper import download_model

        download_model(WHISPER_MODEL, cache_dir=str(MODEL_DIR))
        log.info("Whisper-Modell '%s' ist bereit", WHISPER_MODEL)
    except Exception as exc:
        log.warning("Whisper-Modell noch nicht geladen, neuer Versuch beim ersten Video: %s", exc)


# ---------------------------------------------------------------------------
# HTTP-API
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(_: FastAPI):
    font_info()  # fehlt die Schrift, soll der Container sofort und klar scheitern
    recover()
    cleanup()
    threading.Thread(target=preload_whisper, daemon=True).start()
    yield
    executor.shutdown(wait=False, cancel_futures=True)


app = FastAPI(title="video-renderer", version="1.0.0", lifespan=lifespan)
app.mount("/videos", StaticFiles(directory=OUTPUT_DIR), name="videos")


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "whisper_model": WHISPER_MODEL,
        "whisper_ready": any(MODEL_DIR.rglob("model.bin")),
        "music": sorted(path.stem for path in MUSIC_DIR.glob("*.mp3")),
        "public_base_url": PUBLIC_BASE_URL,
    }


@app.post("/upload")
def upload(file: UploadFile = File(...)) -> dict[str, Any]:
    suffix = re.sub(r"[^a-z0-9.]", "", Path(file.filename or "").suffix.lower())[:6]
    name = f"{uuid.uuid4().hex}{suffix}"
    with (UPLOAD_DIR / name).open("wb") as handle:
        shutil.copyfileobj(file.file, handle)
    size = (UPLOAD_DIR / name).stat().st_size
    if size == 0:
        (UPLOAD_DIR / name).unlink()
        raise HTTPException(400, "Leere Datei")
    return {"file": f"upload://{name}", "size": size}


@app.post("/render", status_code=202)
def create_render(request: RenderRequest) -> dict[str, Any]:
    job = {
        "job_id": uuid.uuid4().hex[:16],
        "status": "queued",
        "step": "wartet",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    save_job(job)
    executor.submit(run_job, job, request)
    return {**job, "status_url": f"{INTERNAL_BASE_URL}/jobs/{job['job_id']}"}


@app.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, Any]:
    path = JOBS_DIR / f"{job_id}.json"
    if not re.fullmatch(r"[0-9a-f]{16}", job_id) or not path.is_file():
        raise HTTPException(404, "Auftrag nicht gefunden")
    return json.loads(path.read_text(encoding="utf-8"))


def read_history() -> list[dict[str, Any]]:
    if not HISTORY_FILE.is_file():
        return []
    try:
        entries = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return entries if isinstance(entries, list) else []
    except ValueError:
        backup = HISTORY_FILE.with_suffix(f".defekt-{int(time.time())}")
        HISTORY_FILE.replace(backup)
        log.error("history.json war beschädigt und liegt jetzt unter %s", backup.name)
        return []


@app.get("/history")
def get_history(limit: int = 20) -> dict[str, Any]:
    """Neueste Themen zuerst, dazu das Format des letzten Videos."""
    with file_lock:
        entries = read_history()
    newest = list(reversed(entries))[: max(1, min(limit, 200))]
    return {"last_format": newest[0]["format"] if newest else "", "count": len(newest), "entries": newest}


@app.post("/history")
def add_history(entry: HistoryEntry) -> dict[str, Any]:
    """Neues Thema anhängen. Gleiche job_id aktualisiert den vorhandenen Eintrag."""
    record = {"date": datetime.now(timezone.utc).date().isoformat(), **entry.model_dump()}
    with file_lock:
        entries = read_history()
        match = next((item for item in entries if entry.job_id and item.get("job_id") == entry.job_id), None)
        if match:
            match.update(entry.model_dump())
            record = match
        else:
            entries.append(record)
        write_json(HISTORY_FILE, entries[-500:])
    return record
