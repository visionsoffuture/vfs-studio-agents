"""Translate an AI brief into the existing VFS edit decision format."""

import json
import runpy
from pathlib import Path

import production
import studio
from production import check

ROOT = Path(__file__).resolve().parent
VISUAL = ("subject", "action", "environment", "camera", "lighting", "style")
VIEWS = ("front", "three_quarter", "profile", "back")


def read(path):
    return json.loads(Path(path).read_text("utf-8-sig"))


def routes(domain=None):
    rows = read(ROOT / "routes.json")
    if domain is None:
        return rows
    for row in rows:
        if domain in (row["id"], row["skill"], "$" + row["skill"], *row.get("aliases", [])):
            return row
    raise ValueError("Unknown AI video capability")


def team(folder):
    # Keep the original module and CLI untouched. Bind its absent helper only here.
    isolated = runpy.run_path(studio.__file__, init_globals={"require": studio.need})
    return isolated["team"](folder)


def tag(scene, shot, version):
    check(all(type(n) is int and 1 <= n <= 99 for n in (scene, shot)), "scene/shot must be 01..99")
    check(type(version) is int and version >= 1, "invalid version")
    return f"scene_{scene:02}_shot_{shot:02}_v{version}"


def inputs(brief, shot):
    refs = {"first": shot["first"], "last": shot["last"]}
    if brief["locks"]["style_ref"]:
        refs["style"] = brief["locks"]["style_ref"]
    for actor in shot["traits"]:
        for view in VIEWS:
            refs[f"{actor}.{view}"] = brief["cast"][actor]["views"][view]
    return refs


def text(value):
    return isinstance(value, str) and bool(value.strip())


def suggest(frames, fps):
    """Fewest 5s drafts with 5–10s units when shot boundaries can move."""
    unit = 5 * fps
    check(type(frames) is int and frames >= unit, "shorter than one draft")
    parts = []
    while frames > 2 * unit:
        # Keep a partial final draft adjacent to a full one.
        length = 2 * unit if frames >= 3 * unit else unit
        parts.append(length)
        frames -= length
    return parts + [frames]


def compile_plan(brief):
    fps, locks = brief["fps"], brief["locks"]
    check(type(fps) is int and fps in (24, 25, 30, 60), "expected integer fps")
    check(text(brief["project"]) and text(locks["model"]), "missing project or model")
    check(locks["seed"] is None or type(locks["seed"]) is int, "seed must be explicit")
    check(locks["style_ref"] is None or text(locks["style_ref"]), "style reference")
    if locks["lora"] is not None:
        check(
            text(locks["lora"]["id"]) and type(locks["lora"]["weight"]) in (int, float), "LoRA lock"
        )
    check(brief["shots"], "no shots")
    plan = {key: brief[key] for key in ("size", "cast", "fps", "frames")}
    plan.update(shots=[], audio=[], cues=[])
    cursor = 0
    for i, s in enumerate(brief["shots"], 1):
        stem = tag(brief["scene"], i, 1)
        n = s["length"]
        check(type(n) is int and 5 * fps <= n <= 10 * fps, stem + " requires 5–10 seconds")
        check(
            all(text(v) for v in inputs(brief, s).values()),
            stem + " missing I2V anchor or actor view",
        )
        v = s["visual"]
        check(all(text(v[k]) for k in VISUAL), stem + " six visual fields required")
        check(isinstance(s["negative"], list) and all(map(text, s["negative"])), "negative prompt")
        m = s["motion"]
        a, b, c = (m[k] for k in ("anticipation", "contact", "settle"))
        check(all(type(t) is int for t in (a, b, c)) and 0 <= a < b < c < n, stem + " motion order")
        check(text(m["protect"]) and text(m["brush"]), "mask instructions")
        clip = {
            k: s[k]
            for k in ("start", "end", "traits", "objects", "plate", "refs", "forbid", "length")
        }
        clip.update(
            {
                "in": 0,
                "file": stem + ".mp4",
                "camera": v["camera"],
                "prompt": " | ".join(v[k].strip() for k in VISUAL),
            }
        )
        for k in ("bridge", "local_light"):
            if k in s:
                clip[k] = s[k]
        plan["shots"].append(clip)
        line = s.get("line")
        if line is not None:
            who = line["actor"]
            check(text(line["text"]) and type(line["visible"]) is bool, "dialogue text/visibility")
            check(line["mode"] in ("tts", "clone"), "unknown voice mode")
            if line["mode"] == "clone":
                check(text(line.get("consent_id")), "explicit voice consent required")
            check(text(brief["cast"][who]["voice"]), "voice lock required")
            start, end = line["at"], line["until"]
            check(
                type(start) is int and type(end) is int and 0 <= start < end <= n,
                "speech outside shot",
            )
            track = {
                "actor": who,
                "voice": brief["cast"][who]["voice"],
                "file": stem + ".wav",
                "at": cursor + start,
                "until": cursor + end,
                "gain": line["gain"],
            }
            if line["visible"]:
                check(who in s["traits"], "speaker missing from frame")
                left, right = line["mouth"]
                check(
                    type(left) is int and type(right) is int and 0 <= left < right <= n,
                    "mouth range",
                )
                track["mouth"] = [cursor + left, cursor + right]
            plan["audio"].append(track)
            plan["cues"].append([cursor + start, cursor + end, line["text"]])
        check(text(s["foley"]["text"]), "Foley description")
        plan["audio"].append(
            {"file": stem + "_fx.wav", "at": cursor + b, "gain": s["foley"]["gain"]}
        )
        cursor += n
    production.lint(plan)
    return plan
