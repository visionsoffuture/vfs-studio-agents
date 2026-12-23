"""Local-first routing. Only a bounded, static-frame-anchored I2V draft can leave."""

import json
import math
import re
import shutil
import tempfile
from pathlib import Path

import production as media
from production import check

from . import local, pipeline
from .planning import compile_plan, read, tag


def require_vision(model):
    check(
        model and "cloud" not in model.lower() and "/" not in model and ":" != model[0],
        "select a locally installed vision model",
    )
    try:
        info = local.request(11434, "/api/show", {"model": model})
    except (OSError, ValueError) as error:
        raise ValueError("local Ollama unavailable; drafts and upscale blocked") from error
    check(
        "vision" in info.get("capabilities", [])
        and not info.get("remote_host")
        and not info.get("remote_model"),
        "local vision capability required",
    )


def review(model, stage, spec, refs, frames, mouth=None):
    require_vision(model)
    req = {"review_stage": stage, "spec": spec, "refs": refs, "frames": frames, "mouth": mouth}
    reply = pipeline.post_json(11434, "/api/chat", pipeline.vision_request(model, req))
    check(reply.get("done") is True, "incomplete vision review")
    result = json.loads(reply["message"]["content"])
    check(
        isinstance(result, dict) and isinstance(result.get("description"), str),
        "missing defect description",
    )
    issues = result.get("issues")
    check(
        isinstance(issues, list)
        and all(isinstance(k, str) and k in pipeline.ISSUES for k in issues),
        "unrecognized local verdict",
    )
    check(result.get("verdict") in ("pass", "revise", "blocked"), "unknown verdict")
    if result["verdict"] == "pass":
        check(
            not issues
            and all(
                result.get(k) is True
                for k in ("face_ok", "fingers_ok", "composition_ok", "style_ok")
            ),
            "local PASS lacks required checks",
        )
    elif result["verdict"] == "revise":
        check(issues, "revision requires defect codes")
    result["corrections"] = [pipeline.ISSUES[k] for k in issues]
    return result


def approve(result):
    check(
        result["verdict"] == "pass" and not result["issues"],
        "Local vision blocked: " + str(result.get("corrections", [])),
    )


def inspect(brief_file, index, source, model):
    brief = read(brief_file)
    plan = compile_plan(brief)
    check(1 <= index <= len(brief["shots"]), "unknown shot")
    shot = brief["shots"][index - 1]
    refs = {
        k: pipeline.encode_file(p)
        for k, p in pipeline.references(brief, shot, brief_file.resolve().parent).items()
    }
    fps = brief["fps"]
    with tempfile.TemporaryDirectory() as temp:
        if source.suffix.lower() in (".jpg", ".png", ".jpeg"):
            frames = {"0": pipeline.encode_file(source)}
            stage = "keyframe"
        else:
            n = media.frames(source, fps)
            check(n > 0, "empty clip")
            frames = pipeline.sample(
                source, Path(temp) / "qa", fps, n, min(shot["motion"]["contact"], n - 1)
            )
            stage = "video"
        result = review(model, stage, plan["shots"][index - 1], refs, frames)
        return dict(
            result, status="PASS" if result["verdict"] == "pass" else "FAIL", samples=list(frames)
        )


def substitute(obj, tokens):
    if isinstance(obj, dict):
        return {k: substitute(v, tokens) for k, v in obj.items()}
    if isinstance(obj, list):
        return [substitute(v, tokens) for v in obj]
    return tokens.get(obj, obj) if isinstance(obj, str) else obj


def standard(spec):
    w, h = spec["size"]
    check((w * 16 == h * 9 or h * 16 == w * 9), "only 9:16 or 16:9 draft composition")
    return {
        "mode": "standard",
        "seconds": 5,
        "resolution": "720p",
        "width": 720 if w < h else 1280,
        "height": 1280 if w < h else 720,
    }


def verify_draft(path, fps, size):
    log = media.ff("-i", path, "-map", "0:v:0", "-an", "-f", "null", "-", log=True)
    match = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
    check(
        match and int(match[1]) == int(match[2]) == 0 and abs(float(match[3]) - 5) < 0.05,
        "provider returned wrong draft duration",
    )
    dims = str(size["width"]) + "x" + str(size["height"])
    check(
        any("Video:" in l and dims in l for l in log.split("Output #")[0].splitlines()),
        "provider returned wrong draft resolution",
    )
    check(media.frames(path, fps) == 5 * fps, "draft duration mismatch")


class Backend:
    """The CLI production backend. Media and consent stay local except approved I2V inputs."""

    paid_drafts = True

    def __init__(
        self,
        brief,
        root,
        dest,
        port,
        vision,
        drafts,
        graph=None,
        node=None,
        musetalk=None,
        interpreter=None,
        allow_clone=False,
    ):
        plan = compile_plan(brief)
        self.root = Path(root).resolve()
        self.dest = Path(dest)
        self.vision = vision
        self.port = port
        self.graph = read(graph) if graph else None
        self.node = node
        self.musetalk = musetalk
        self.python = interpreter
        self.remaining = drafts
        self.shots = {}
        self.files = {}
        standard(plan)
        require_vision(vision)
        if graph:
            check(
                node in self.graph and self.graph[node]["class_type"] == "SaveImage",
                "ComfyUI output required",
            )
            local.request(8188, "/system_stats")
        count = 0
        for i, s in enumerate(brief["shots"], 1):
            key = tag(brief["scene"], i, 1).rsplit("_v", 1)[0]
            self.shots[key] = s
            check(str(s["first"]).lower().endswith(".png"), "start must be a PNG")
            line = s.get("line")
            if line and line["visible"]:
                check(
                    musetalk
                    and interpreter
                    and (Path(musetalk) / "scripts/inference.py").is_file()
                    and Path(interpreter).is_file()
                    and shutil.which("ffmpeg"),
                    "local MuseTalk, its Python and FFmpeg CLI required before paid draft",
                )
            if line and line["mode"] == "clone":
                check(allow_clone and line["consent_id"], "approved local voice recording required")
            for stage, track, limit in [
                ("tts", line, (line["until"] - line["at"]) if line else 0),
                ("sfx", s["foley"], s["length"] - s["motion"]["contact"]),
            ]:
                if track is None:
                    continue
                check(track.get("local_file"), "prepare " + stage + " WAV locally before any draft")
                path = (self.root / track["local_file"]).resolve()
                check(
                    path.is_relative_to(self.root)
                    and path.is_file()
                    and path.suffix.lower() == ".wav",
                    "WAV must be inside brief directory",
                )
                check(
                    0 < media.duration(path) * brief["fps"] <= limit + 0.01,
                    "local track outside budget",
                )
                self.files[key, stage] = path
            count += math.ceil(s["length"] / (5 * brief["fps"]))
        check(
            type(drafts) is int and count == drafts, f"authorize exactly {count} standard draft(s)"
        )
        self.calls = 0
        import uuid

        self.run_id = uuid.uuid4().hex

    def __call__(self, stage, req):
        key = req["id"].rsplit("_v", 1)[0]
        check(key in self.shots, "unrecognized shot")
        if stage == "vision":
            return review(
                self.vision,
                req["review_stage"],
                req["spec"],
                req["refs"],
                req["frames"],
                req["mouth"],
            )
        if stage in ("tts", "sfx"):
            return {"media": pipeline.encode_file(self.files[key, stage])}
        if stage == "keyframe":
            if not self.graph:
                check(
                    not req["corrections"],
                    "repair the still locally with the logged correction and re-review",
                )
                return {"media": req["refs"]["first"]}
            tokens = {
                "VFS_PROMPT": " ".join([req["spec"]["prompt"], *req["corrections"]]),
                "VFS_NEGATIVE": ", ".join(req["spec"]["negative"]),
                "VFS_SEED": req["spec"]["locks"]["seed"],
                "VFS_INPUT": self.shots[key].get("comfy_input", ""),
            }
            check("VFS_PROMPT" in json.dumps(self.graph), "graph must bind VFS_PROMPT")
            path = self.dest / (req["id"] + "_local.png")
            local.comfy(substitute(self.graph, tokens), self.node, path)
            return {"media": pipeline.encode_file(path)}
        if stage == "lipsync":
            check(not req["corrections"], "local lip adjustment needed; inspect face and retime")
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                pipeline.save(d / "source.mp4", {"media": req["video"]})
                pipeline.save(d / "speech.wav", {"media": req["audio"]})
                fps = req["spec"]["fps"]
                delay = round(req["at"] * 48000 / fps)
                media.ff(
                    "-i",
                    d / "speech.wav",
                    "-af",
                    f"aresample=48000,adelay={delay}S:all=1,apad",
                    "-t",
                    req["spec"]["length"] / fps,
                    d / "padded.wav",
                )
                local.musetalk(
                    self.musetalk, self.python, d / "source.mp4", d / "padded.wav", d / "out.mp4"
                )
                return {"media": pipeline.encode_file(d / "out.mp4")}
        check(stage == "i2v", "no paid stage other than I2V")
        return self.draft(req)

    def draft(self, req):
        check(not req["corrections"], "rejected draft: repair locally and obtain fresh approval")
        spec = req["spec"]
        size = standard(spec)
        n, fps = spec["length"], spec["fps"]
        start = req["first_frame"]
        check(start and req["last_frame"], "static image pair required")
        folder = self.dest / "drafts" / req["id"]
        folder.mkdir(parents=True, exist_ok=False)
        raw = []
        for i in range(math.ceil(n / (5 * fps))):
            left = n - i * 5 * fps
            take = min(5 * fps, left)

            def record(segment=i + 1, **data):
                with (folder / "audit.jsonl").open("a", encoding="utf8") as log:
                    log.write(json.dumps(dict(segment=segment, **data)) + "\n")

            check(self.remaining > 0, "no additional paid calls authorized")
            anchors = {"0": start}
            if left <= 5 * fps:
                anchors[str(take - 1)] = req["last_frame"]
            gate = review(self.vision, "anchors", spec, req["refs"], anchors, None)
            record(before=gate)
            approve(gate)
            payload = dict(
                id=self.run_id + "_" + req["id"] + f"_part{i + 1}",
                **size,
                first_frame=start,
                prompt=spec["prompt"],
                negative=spec["negative"],
                seed=spec["locks"]["seed"],
                segment=i + 1,
                usable_seconds=take / fps,
            )
            if left <= 5 * fps:
                payload["last_frame"] = req["last_frame"]
            self.remaining -= 1
            self.calls += 1
            record(authorized=size, job=payload["id"], remaining=self.remaining)
            path = folder / f"part{i + 1}.mp4"
            pipeline.save(path, pipeline.post_json(self.port, "/v1/i2v", payload))
            verify_draft(path, fps, size)
            idx = max(0, min(5 * fps - 1, spec["motion"]["contact"] - i * 5 * fps))
            samples = pipeline.sample(path, folder / f"review{i + 1}", fps, 5 * fps, idx)
            verdict = review(self.vision, "draft", spec, req["refs"], samples, None)
            record(after=verdict, samples=list(samples))
            if verdict["verdict"] != "pass":
                record(
                    proposed_prompt=" ".join([spec["prompt"], *verdict.get("corrections", [])]),
                    action="repair_locally_then_reapprove",
                )
            approve(verdict)
            raw.append(path)
            if left > 5 * fps:
                anchor = folder / f"join{i + 1}.png"
                local.last(path, anchor)
                start = pipeline.encode_file(anchor)
        if len(raw) == 1 and n == fps * 5:
            return {"media": pipeline.encode_file(raw[0])}
        args, filters, names = [], [], []
        for j, source in enumerate(raw):
            args.extend(["-i", source])
            filters.append(f"[{j}:v]fps={fps},setsar=1,setpts=PTS-STARTPTS[v{j}]")
            names.append(f"[v{j}]")
        filters.append("".join(names) + f"concat=n={len(names)}:v=1:a=0,trim=end_frame={n}[v]")
        assembled = folder / "joined.mp4"
        media.ff(
            *args,
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[v]",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            17,
            "-pix_fmt",
            "yuv420p",
            assembled,
        )
        return {"media": pipeline.encode_file(assembled)}
