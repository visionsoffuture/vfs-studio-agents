"""Run local tools independently. No vendor credentials, paid jobs or model downloads."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from vfs_video import local, planning, policy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="task", required=True)
    sub.add_parser("doctor")
    for mode in ("last", "edit", "duck", "rife", "comfy", "enhance", "review", "tts", "lips"):
        p = sub.add_parser(mode)
        if mode == "review":
            p.add_argument("brief", type=Path)
        if mode == "comfy":
            p.add_argument("graph", type=Path)
            p.add_argument("node")
            p.add_argument("--port", type=int, default=8188)
        else:
            p.add_argument("source", type=Path)
        if mode in ("duck", "lips"):
            p.add_argument("audio", type=Path)
        if mode != "review":
            p.add_argument("out", type=Path)
        if mode == "enhance":
            p.add_argument("--brief", type=Path, required=True)
            p.add_argument("--engine", choices=("esrgan", "waifu2x"), required=True)
            p.add_argument("--short-edge", type=int, choices=(1080, 2160), default=1080)
        if mode in ("enhance", "review"):
            p.add_argument("--shot", type=int, required=True)
            p.add_argument("--vision-model", required=True)
        if mode in ("rife", "enhance"):
            p.add_argument("--source-fps", type=int, required=True)
        if mode == "rife":
            p.add_argument("--fps", type=int, choices=(30, 60), required=True)
        if mode == "edit":
            p.add_argument("--start", type=float, default=0)
            p.add_argument("--seconds", type=float, required=True)
            p.add_argument("--speeds", default="1")
            p.add_argument("--rotate", type=int, choices=(0, 90, 180, 270), default=0)
            p.add_argument("--crop", type=int, nargs=4, metavar=("W", "H", "X", "Y"))
        if mode == "lips":
            p.add_argument("--repo", type=Path, required=True)
            p.add_argument("--interpreter", type=Path, required=True)
        if mode == "tts":
            p.add_argument("--voice", required=True)
            p.add_argument("--interpreter", type=Path, default=Path(sys.executable))
    a = parser.parse_args()
    if a.task == "doctor":
        return local.doctor()
    if a.task == "comfy":
        return local.comfy(planning.read(a.graph), a.node, a.out, a.port)
    if a.task == "last":
        return local.last(a.source, a.out)
    if a.task == "edit":
        return local.edit(
            a.source,
            a.out,
            a.start,
            a.seconds,
            [float(v) for v in a.speeds.split(",")],
            a.rotate,
            a.crop,
        )
    if a.task == "duck":
        return local.duck(a.source, a.audio, a.out)
    if a.task == "tts":
        return local.kokoro(a.source, a.voice, a.out, a.interpreter)
    if a.task == "lips":
        return local.musetalk(a.repo, a.interpreter, a.source, a.audio, a.out)
    if a.task == "rife":
        return local.ncnn(a.source, a.out, "rife", a.source_fps, a.fps)
    verdict = policy.inspect(a.brief, a.shot, a.source, a.vision_model)
    if a.task == "review":
        return verdict
    policy.approve(verdict)
    result = local.ncnn(a.source, a.out, a.engine, a.source_fps, a.source_fps, a.short_edge)
    policy.approve(policy.inspect(a.brief, a.shot, a.out, a.vision_model))
    return result


if __name__ == "__main__":
    try:
        result = main()
        if result is not None:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            if isinstance(result, dict) and result.get("status") == "FAIL":
                sys.exit(2)
    except (
        OSError,
        KeyError,
        ValueError,
        TypeError,
        IndexError,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit("Blocked locally. No paid fallback. " + str(exc))
