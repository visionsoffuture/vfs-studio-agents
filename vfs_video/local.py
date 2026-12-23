"""Local media operations. Optional models are caller-installed and never downloaded."""

import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlencode

import production as media
from production import check

from . import delivery


def fresh(out):
    out = Path(out).resolve()
    check(not out.exists(), "new output path required")
    return out


def copy_new(source, target):
    with open(source, "rb") as inp, open(target, "xb") as out:
        shutil.copyfileobj(inp, out)


def last(source, out):
    """Fast seek, then decode through EOF. -update 1 retains the last decoded image."""
    out = fresh(out)
    check(out.suffix.lower() == ".png", "use a PNG for the next shot")
    with tempfile.TemporaryDirectory() as d:
        frame = Path(d) / "last.png"
        for seek in (["-sseof", "-0.1"], []):
            try:
                media.ff(
                    *seek,
                    "-i",
                    source,
                    "-map",
                    "0:v:0",
                    "-fps_mode",
                    "passthrough",
                    "-update",
                    1,
                    frame,
                )
                if frame.is_file() and frame.stat().st_size:
                    copy_new(frame, out)
                    return str(out)
            except ValueError:
                if not seek:
                    raise
    raise ValueError("no last frame")


def edit(source, out, start, seconds, speeds, rotation, crop):
    """Piecewise speed ramp, optional crop and rotation. Times are seconds."""
    check(
        0 <= start < 86400 and 0 < seconds <= 86400 and 1 <= len(speeds) <= 32,
        "invalid trim or ramp",
    )
    check(all(0.5 <= v <= 2 for v in speeds), "speed must be 0.5..2")
    filters = []
    if crop:
        check(
            len(crop) == 4 and all(type(x) is int and x >= 0 for x in crop) and min(crop[:2]) > 0,
            "crop w h x y",
        )
        filters.append("crop=" + ":".join(map(str, crop)))
    filters.extend(
        {0: [], 90: ["transpose=clock"], 180: ["hflip", "vflip"], 270: ["transpose=cclock"]}[
            rotation
        ]
    )
    info = media.ff("-i", source, "-t", "0.05", "-f", "null", "-", log=True)
    audio = "Audio:" in info
    graph, segments = [], []
    for j, v in enumerate(speeds):
        a = start + j * seconds / len(speeds)
        b = start + (j + 1) * seconds / len(speeds)
        graph.append(f"[0:v]trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{v}[v{j}]")
        segments.append(f"[v{j}]")
        if audio:
            graph.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,atempo={v}[a{j}]")
            segments.append(f"[a{j}]")
    graph.append(
        "".join(segments)
        + f"concat=n={len(speeds)}:v=1:a={int(audio)}[vid]"
        + ("[aud]" if audio else "")
    )
    graph.append("[vid]" + ",".join(filters + ["format=yuv420p"]) + "[out]")
    media.ff(
        "-i",
        source,
        "-filter_complex",
        ";".join(graph),
        "-map",
        "[out]",
        *(["-map", "[aud]", "-c:a", "aac"] if audio else []),
        "-c:v",
        "libx264",
        "-crf",
        17,
        fresh(out),
    )
    check(media.frames(out, 24) > 0, "empty edit")


def duck(dialogue, music, out):
    graph = (
        "[0:a]asplit[voice][key];[1:a]volume=0.45[bed];"
        "[bed][key]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=250[low];"
        "[voice][low]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:latency=1[mix]"
    )
    media.ff(
        "-i",
        dialogue,
        "-stream_loop",
        -1,
        "-i",
        music,
        "-filter_complex",
        graph,
        "-map",
        "[mix]",
        "-ar",
        48000,
        "-c:a",
        "pcm_s16le",
        fresh(out),
    )


def request(port, path, payload=None, binary=False):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=180)
    try:
        conn.request(
            "GET" if payload is None else "POST",
            path,
            None if payload is None else json.dumps(payload).encode(),
            {"Content-Type": "application/json"},
        )
        r = conn.getresponse()
        check(r.status == 200, f"local {path.split('?')[0]} returned {r.status}")
        data = r.read()
        return data if binary else json.loads(data)
    finally:
        conn.close()


def comfy(graph, node, out, port=8188, timeout=300):
    """Only reviewed local ComfyUI API graphs are accepted by the operator."""
    allowed = {
        "SaveImage",
        "LoadImage",
        "LoadImageMask",
        "ImageScale",
        "ImageScaleBy",
        "ImagePadForOutpaint",
        "CheckpointLoaderSimple",
        "UNETLoader",
        "DualCLIPLoader",
        "CLIPLoader",
        "VAELoader",
        "LoraLoader",
        "CLIPTextEncode",
        "CLIPTextEncodeSDXL",
        "CLIPSetLastLayer",
        "FluxGuidance",
        "ModelSamplingFlux",
        "EmptyLatentImage",
        "EmptySD3LatentImage",
        "KSampler",
        "KSamplerAdvanced",
        "VAEDecode",
        "VAEEncode",
        "VAEEncodeForInpaint",
        "InpaintModelConditioning",
        "SetLatentNoiseMask",
        "ControlNetLoader",
        "ControlNetApply",
        "ControlNetApplyAdvanced",
        "ConditioningZeroOut",
        "ImageCompositeMasked",
        "GrowMask",
        "InvertMask",
        "KSamplerSelect",
        "SamplerCustomAdvanced",
        "RandomNoise",
        "BasicScheduler",
        "BasicGuider",
        "VAEDecodeTiled",
    }
    check(
        graph and all(v["class_type"] in allowed for v in graph.values()),
        "only reviewed local core nodes",
    )
    check(
        node in graph and graph[node]["class_type"] == "SaveImage",
        "select an explicit SaveImage node",
    )
    out = fresh(out)
    check(out.suffix.lower() == ".png", "PNG output required")
    ticket = request(port, "/prompt", {"prompt": graph})["prompt_id"]
    check(re.fullmatch(r"[a-zA-Z0-9_-]+", ticket), "invalid job id")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        entry = request(port, "/history/" + ticket).get(ticket)
        if entry:
            check(entry.get("status", {}).get("status_str") == "success", "ComfyUI job incomplete")
            img = entry["outputs"][node]["images"][0]
            raw = request(
                port,
                "/view?" + urlencode({k: img[k] for k in ("filename", "subfolder", "type")}),
                binary=True,
            )
            check(raw.startswith(bytes.fromhex("89504e470d0a1a0a")), "invalid ComfyUI PNG")
            with out.open("xb") as f:
                f.write(raw)
            return ticket
        time.sleep(1)
    raise TimeoutError("Check existing ComfyUI job before retry: " + ticket)


def kokoro(script, voice, out, python=sys.executable):
    """Use the selected interpreter and its local cache. No model download."""
    check(re.fullmatch("[ab][fm]_[a-z0-9_]+", voice), "expected installed US/UK English voice")
    code = """
import sys, wave
from pathlib import Path
import torch
from kokoro import KPipeline
name,script,out=sys.argv[1:]
pipe=KPipeline(lang_code=name[0])
samples=torch.cat([a.cpu().flatten() for _,_,a in pipe(Path(script).read_text('utf-8-sig'),voice=name)])
with open(out,'xb') as f, wave.open(f,'wb') as w:
    w.setparams((1,2,24000,0,'NONE','uncompressed'))
    w.writeframes((samples.clamp(-1,1)*32767).short().numpy().tobytes())
"""
    subprocess.run(
        [python, "-c", code, voice, script, fresh(out)],
        check=True,
        timeout=300,
        env=dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1"),
    )


def musetalk(repo, python, source, audio, out):
    """Run installed MuseTalk 1.5 in its own environment. Copy only its result."""
    repo = Path(repo).resolve()
    check(
        (repo / "scripts/inference.py").is_file() and shutil.which("ffmpeg"),
        "MuseTalk and ffmpeg CLI required",
    )
    target = fresh(out)
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp).resolve()
        # Upstream utilities require simple, space-free paths.
        check(re.fullmatch(r"[A-Za-z0-9_./:\\-]+", str(d)), "choose a simple local temp folder")
        copy_new(source, d / "shot.mp4")
        copy_new(audio, d / "line.wav")
        task = {
            "task_0": {
                "video_path": (d / "shot.mp4").as_posix(),
                "audio_path": (d / "line.wav").as_posix(),
            }
        }
        config = d / "job.yaml"
        config.write_text(json.dumps(task), encoding="utf8")
        subprocess.run(
            [
                str(Path(python).resolve()),
                "-m",
                "scripts.inference",
                "--inference_config",
                str(config),
                "--result_dir",
                str(d / "result"),
                "--version",
                "v15",
                "--unet_model_path",
                "models/musetalkV15/unet.pth",
                "--unet_config",
                "models/musetalkV15/musetalk.json",
            ],
            cwd=repo,
            check=True,
            timeout=1800,
            env=dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1"),
        )
        matches = list((d / "result").rglob("*.mp4"))
        check(len(matches) == 1, "expected one MuseTalk result")
        copy_new(matches[0], target)


NCNN = {
    "esrgan": "realesrgan-ncnn-vulkan",
    "waifu2x": "waifu2x-ncnn-vulkan",
    "rife": "rife-ncnn-vulkan",
}


def ncnn(source, out, engine, source_fps, target_fps, short_edge=1080):
    check(
        source_fps in (16, 20, 24, 25, 30, 60) and target_fps in (16, 20, 24, 25, 30, 60),
        "unsupported frame rate",
    )
    check(short_edge in (1080, 2160), "choose 1080 or 2160 short edge")
    exe = shutil.which(NCNN[engine])
    if not exe:
        if engine == "rife":
            print("WARNING: no RIFE; using local FFmpeg motion interpolation", file=sys.stderr)
            return delivery.interpolate(source, out, target_fps)
        raise ValueError("GPU upscaler missing; use local encode for standard resampling")
    out = fresh(out)
    check(out.suffix.lower() == ".mp4", "expected MP4")
    source = Path(source).resolve()
    target_count = media.frames(source, target_fps)
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp).resolve()
        src, dst = d / "src", d / "dst"
        src.mkdir()
        dst.mkdir()
        media.ff("-i", source, "-vf", f"fps={source_fps}", "-start_number", 1, src / "%08d.png")
        if engine == "rife":
            check(target_fps in (30, 60) and target_fps > source_fps, "RIFE needs a higher target")
            args = ["-m", "rife-v4.6", "-n", str(target_count), "-f", "%08d.png"]
            vf = "format=yuv420p"
        else:
            check(target_fps == source_fps, "do not mix interpolation with upscale")
            args = ["-s", "2" if short_edge == 1080 else "4", "-t", "64", "-f", "png"]
            args += ["-n", "realesr-animevideov3"] if engine == "esrgan" else ["-m", "models-cunet"]
            vf = f"scale='if(gt(iw,ih),-2,{short_edge})':'if(gt(iw,ih),{short_edge},-2)',format=yuv420p"
        subprocess.run(
            [exe, "-i", str(src), "-o", str(dst), *args],
            cwd=Path(exe).parent,
            timeout=3600,
            check=True,
        )
        files = sorted(dst.glob("*.png"))
        check(len(files) == target_count, "missing output frames")
        sequence = d / "seq"
        sequence.mkdir()
        for i, file in enumerate(files, 1):
            file.rename(sequence / f"{i:08}.png")
        media.ff(
            "-framerate",
            target_fps,
            "-i",
            sequence / "%08d.png",
            "-i",
            source,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0?",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-c:a",
            "aac",
            out,
        )
        check(media.frames(out, target_fps) == target_count, "NCNN duration mismatch")
        return {"frames": target_count, "engine": engine, "fps": target_fps}


def doctor():
    from importlib.util import find_spec

    info = {
        "python": sys.version.split()[0],
        "ffmpeg": bool(shutil.which("ffmpeg") or find_spec("imageio_ffmpeg")),
    }
    for tool in [*NCNN.values(), "ollama", "f5-tts_infer-cli"]:
        info[tool] = bool(shutil.which(tool))
    for module in ("kokoro", "torch", "pydub", "espeakng_loader"):
        info[module] = bool(find_spec(module))
    for name, port, path in [
        ("ollama_api", 11434, "/api/tags"),
        ("comfy_api", 8188, "/system_stats"),
    ]:
        try:
            data = request(port, path)
            info[name] = (
                [x["name"] for x in data["models"]] if name == "ollama_api" else "reachable"
            )
        except (OSError, ValueError, KeyError, http.client.HTTPException):
            info[name] = "unavailable"
    info["policy"] = "No paid fallback. Missing local vision blocks generation."
    return info
