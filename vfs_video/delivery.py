"""Delivery presets, kept separate from the original loss-conscious edit settings."""

from pathlib import Path

import production as media
from production import check

PROFILES = {
    "master-vertical": (1080, 1920, 25),
    "master-wide": (1920, 1080, 25),
    "meta-web": (1080, 1920, 9),
}


def settings(profile, fps=None, mbps=None):
    w, h, default = PROFILES[profile]
    fps = 30 if fps is None else fps
    mbps = default if mbps is None else mbps
    check(type(fps) is int and fps in (24, 30, 60) and type(mbps) is int, "delivery fps or rate")
    if profile == "meta-web":
        check(fps == 30 and 8 <= mbps <= 10, "Meta web: 30 fps, 8–10 Mbps")
    else:
        check(15 <= mbps <= 100, "master: 15–100 Mbps")
    return w, h, fps, mbps


def transcode(source, out, filters, fps, quality):
    source, out = Path(source).resolve(), Path(out).resolve()
    check(
        source.is_file() and out.suffix.lower() == ".mp4" and not out.exists(),
        "supply source and fresh .mp4",
    )
    count = media.frames(source, fps)
    check(count > 0, "empty video")
    media.ff(
        "-i",
        source,
        "-map",
        "0:v:0",
        "-map",
        "0:a:0?",
        "-vf",
        filters,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        *quality,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        out,
    )
    actual = media.frames(out, fps)
    check(actual == count, "delivery duration mismatch")
    return {
        "file": out.name,
        "fps": fps,
        "frames": actual,
        "MB": round(out.stat().st_size / 1e6, 3),
    }


def encode(source, out, profile, fps=None, mbps=None):
    w, h, fps, mbps = settings(profile, fps, mbps)
    filters = (
        f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
        f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
    )
    result = transcode(
        source,
        out,
        filters,
        fps,
        ["-b:v", f"{mbps}M", "-maxrate", f"{mbps}M", "-bufsize", f"{2 * mbps}M"],
    )
    result.update(
        profile=profile,
        width=w,
        height=h,
        target_mbps=mbps,
        estimate_MB=round(result["frames"] / fps * (mbps + 0.192) / 8, 2),
    )
    return result


def interpolate(source, out, fps):
    check(fps in (24, 30, 60), "interpolation fps")
    count = media.frames(source, fps)
    # The interpolator needs lookahead at the last source frame.
    filters = f"tpad=stop_mode=clone:stop_duration=1,minterpolate=fps={fps}:mi_mode=mci,trim=end_frame={count}"
    return transcode(source, out, filters, fps, ["-crf", "17"])
