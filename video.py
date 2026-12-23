"""Additional commands for AI video. Legacy studio.py and production.py stay independent."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from vfs_video import delivery, pipeline, planning, policy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest="task", required=True)
    tasks.add_parser("routes").add_argument("domain", nargs="?")
    tasks.add_parser("team").add_argument("folder", type=Path)
    tasks.add_parser("plan").add_argument("brief", type=Path)
    run = tasks.add_parser("run", help="Opt in to a trusted local generation gateway")
    run.add_argument("brief", type=Path)
    run.add_argument("revision", help="new folder under runs/")
    run.add_argument("--port", type=int, required=True)
    run.add_argument("--approve-calls", type=int, required=True)
    run.add_argument("--allow-clone", action="store_true")
    run.add_argument("--vision-model", required=True, help="installed local Ollama vision model")
    run.add_argument(
        "--approve-drafts",
        type=int,
        required=True,
        help="exact number of authorized standard I2V jobs",
    )
    run.add_argument("--graph", type=Path, help="reviewed local ComfyUI API graph")
    run.add_argument("--node", help="ComfyUI SaveImage node ID")
    run.add_argument("--musetalk", type=Path)
    run.add_argument("--interpreter", type=Path, help="MuseTalk Python executable")
    for mode in ("encode", "interpolate"):
        export = tasks.add_parser(mode)
        export.add_argument("source", type=Path)
        export.add_argument("out", type=Path)
        export.add_argument("--fps", type=int, choices=(24, 30, 60), required=mode == "interpolate")
        if mode == "encode":
            export.add_argument("--profile", choices=delivery.PROFILES, required=True)
            export.add_argument("--mbps", type=int)
    args = parser.parse_args()
    if args.task == "routes":
        return planning.routes(args.domain)
    if args.task == "team":
        return planning.team(args.folder)
    if args.task == "plan":
        plan = planning.compile_plan(planning.read(args.brief))
        five = 5 * plan["fps"]
        parts = [(s["length"] + five - 1) // five for s in plan["shots"]]
        suggestion = planning.suggest(plan["frames"], plan["fps"])
        plan["estimate"] = {
            "drafts_per_shot": parts,
            "drafts": sum(parts),
            "optional_if_reblocking_allowed": {
                "shot_frames": suggestion,
                "drafts": sum((n + five - 1) // five for n in suggestion),
            },
            "seconds_requested": 5 * sum(parts),
            "seconds_used": plan["frames"] / plan["fps"],
            "service_calls_made": 0,
        }
        return plan
    if args.task == "run":
        root = planning.ROOT.parent / "runs"
        dest = (root / args.revision).resolve()
        if not dest.is_relative_to(root.resolve()) or dest == root.resolve():
            parser.error("use a fresh revision inside runs")
        if not 1 <= args.port <= 65535:
            parser.error("invalid port")
        brief = planning.read(args.brief)
        backend = policy.Backend(
            brief,
            args.brief.parent,
            dest,
            args.port,
            args.vision_model,
            args.approve_drafts,
            args.graph,
            args.node,
            args.musetalk,
            args.interpreter,
            args.allow_clone,
        )
        return str(
            pipeline.execute(
                brief, args.brief.parent, dest, backend, args.approve_calls, args.allow_clone
            )
        )
    if args.task == "encode":
        return delivery.encode(args.source, args.out, args.profile, args.fps, args.mbps)
    return delivery.interpolate(args.source, args.out, args.fps)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2, ensure_ascii=False, allow_nan=False))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        IndexError,
        AttributeError,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit(f"Blocked: {exc}")
