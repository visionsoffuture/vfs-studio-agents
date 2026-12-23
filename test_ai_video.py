"""Public synthetic fixtures only. No API keys, external requests or client assets."""

import json
import shutil
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import production
import studio
from vfs_video import delivery, pipeline, planning

ROOT = Path(__file__).resolve().parent


class VideoContract(unittest.TestCase):
    def setUp(self):
        self.brief = planning.read(ROOT / "examples/ai-video.json")
        self.first = self.brief["shots"][0]

    def test_registry(self):
        expected = {
            "video_preproduction",
            "visual_prompt_craft",
            "visual_consistency",
            "motion_physics_control",
            "audio_lipsync_pipeline",
            "video_postproduction",
            "video_pipeline_qa",
        }
        expected.update(
            [
                "local_ffmpeg_engine",
                "local_comfyui_bridge",
                "local_video_upscaler",
                "local_frame_interpolator",
                "local_audio_toolkit",
                "local_lipsync_runner",
                "local_vision_qa",
            ]
        )
        self.assertEqual(len(planning.routes()), 14)
        self.assertEqual(
            planning.routes("local_tts_and_audio"), planning.routes("local_audio_toolkit")
        )
        self.assertEqual({r["id"] for r in planning.routes()}, expected)
        for key in expected:
            row = planning.routes(key)
            self.assertEqual(row, planning.routes("$" + row["skill"]))
            for skill in [row["skill"], *row["reuse"]]:
                path = ROOT / ".agents/skills" / skill / "SKILL.md"
                self.assertIn("name: " + skill + "\n", path.read_text("utf-8-sig"))
            for role in row["roles"]:
                path = ROOT / ".codex/agents" / f"vfs_{role}.toml"
                self.assertEqual(tomllib.loads(path.read_text("utf8"))["name"], "vfs_" + role)

    def test_team_compatibility_is_isolated(self):
        before = vars(studio).copy()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "team"
            shutil.copytree(ROOT / "examples/demo", folder)
            for role in studio.post:
                item = {
                    "version": 1,
                    "project": "demo",
                    "role": role,
                    "status": "ready",
                    "data": {"verdict": "pass"},
                }
                (folder / f"{role}.json").write_text(json.dumps(item))
            self.assertIn("post structure OK", planning.team(folder))
            item["data"]["verdict"] = "blocked"
            (folder / "qc.json").write_text(json.dumps(item))
            with self.assertRaisesRegex(ValueError, "QC blocked"):
                planning.team(folder)
        self.assertEqual(vars(studio), before)

    def test_timeline_and_negative_separation(self):
        p = planning.compile_plan(self.brief)
        self.assertEqual(p["frames"], 288)
        self.assertEqual(p["audio"][-1]["at"], 194)
        self.assertEqual(p["shots"][1]["file"], "scene_01_shot_02_v1.mp4")
        self.assertNotIn("extra fingers", p["shots"][0]["prompt"])
        self.assertEqual(p["shots"][0]["prompt"].split(" | "), list(self.first["visual"].values()))

    def test_no_short_unit(self):
        self.first["length"] = 119
        with self.assertRaisesRegex(ValueError, "5–10"):
            planning.compile_plan(self.brief)

    def test_no_unlocked_anchor(self):
        self.first["last"] = ""
        with self.assertRaisesRegex(ValueError, "anchor"):
            planning.compile_plan(self.brief)

    def test_no_contact_before_anticipation(self):
        self.first["motion"]["contact"] = 1
        with self.assertRaisesRegex(ValueError, "motion order"):
            planning.compile_plan(self.brief)

    def test_existing_inventory_gate(self):
        self.first["refs"].append("table")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            planning.compile_plan(self.brief)

    def test_clone_gate(self):
        self.first["line"]["mode"] = "clone"
        with self.assertRaisesRegex(ValueError, "consent"):
            planning.compile_plan(self.brief)

    def test_no_calls_for_missing_references(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            self.assertRaisesRegex(ValueError, "local image"),
        ):
            pipeline.execute(self.brief, Path(tmp), Path(tmp) / "out", self.fail, 20)

    def test_profiles(self):
        self.assertEqual(delivery.settings("master-wide", 60, 26), (1920, 1080, 60, 26))
        self.assertEqual(delivery.settings("meta-web"), (1080, 1920, 30, 9))
        self.assertEqual(delivery.settings("master-vertical", 24), (1080, 1920, 24, 25))
        for fps, mbps in [(60, 9), (30, 11), (30, 7)]:
            with self.assertRaises(ValueError):
                delivery.settings("meta-web", fps, mbps)


class MediaChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.storage = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.storage.cleanup)
        cls.root = Path(cls.storage.name)
        cls.png, cls.wav, cls.mp4 = [cls.root / ("fixture." + ext) for ext in ["png", "wav", "mp4"]]
        production.ff("-f", "lavfi", "-i", "testsrc2=s=96x160:r=24:d=6", "-c:v", "libx264", cls.mp4)
        production.ff("-i", cls.mp4, "-frames:v", 1, cls.png)
        production.ff("-f", "lavfi", "-i", "sine=frequency=440:duration=0.5", cls.wav)
        cls.images = pipeline.encode_file(cls.png)
        cls.sound = pipeline.encode_file(cls.wav)
        cls.video = pipeline.encode_file(cls.mp4)
        b = planning.read(ROOT / "examples/ai-video.json")
        for shot in b["shots"]:
            for relative in planning.inputs(b, shot).values():
                dst = cls.root / relative
                dst.parent.mkdir(exist_ok=True)
                shutil.copyfile(cls.png, dst)

    def setUp(self):
        self.brief = planning.read(ROOT / "examples/ai-video.json")
        self.brief["size"] = [96, 160]
        self.dest = self.root / self._testMethodName
        self.calls = []
        self.feedback = []

    def backend(self, stage, request):
        self.calls.append(stage)
        if stage == "vision":
            self.assertTrue(request["frames"])
            if self.feedback:
                return self.feedback.pop(0)
            return {"verdict": "pass", "issues": []}
        if stage == "keyframe":
            return {"media": self.images}
        if stage in ("i2v", "lipsync"):
            if stage == "i2v":
                self.assertEqual(request["first_frame"], self.images)
                self.assertEqual(request["last_frame"], self.images)
            return {"media": self.video}
        self.assertIn(stage, ("tts", "sfx"))
        return {"media": self.sound}

    def chain(self, limit=20):
        with redirect_stdout(StringIO()):
            return pipeline.execute(self.brief, self.root, self.dest, self.backend, limit)

    def test_repair_then_mux(self):
        self.feedback = [
            {"verdict": "pass", "issues": []},
            {"verdict": "revise", "issues": ["anatomy"]},
        ]
        out = self.chain()
        self.assertEqual(
            self.calls[:10],
            [
                "keyframe",
                "vision",
                "i2v",
                "vision",
                "i2v",
                "vision",
                "tts",
                "lipsync",
                "vision",
                "sfx",
            ],
        )
        self.assertEqual(self.calls.count("lipsync"), 1)
        logs = (self.dest / "events.jsonl").read_text("utf8").splitlines()
        inspected = [json.loads(line) for line in logs if "lipsync/" in line.replace("\\\\", "/")]
        self.assertEqual(inspected[0]["frames"], ["0", "36", "48", "72", "82", "115", "143"])
        self.assertTrue((self.dest / "i2v/scene_01_shot_01_v1.mp4").is_file())
        self.assertTrue((self.dest / "i2v/scene_01_shot_01_v2.mp4").is_file())
        self.assertTrue(out.with_suffix(".srt").is_file())
        self.assertEqual(production.frames(out, 24), 288)
        self.assertAlmostEqual(production.duration(out), 12, delta=0.05)
        with self.assertRaises(FileExistsError):
            self.chain()

    def test_unresolved_blocks_render(self):
        self.feedback = [{"verdict": "revise", "issues": ["style"]}] * 3
        with self.assertRaisesRegex(ValueError, "exhausted"):
            self.chain()
        self.assertEqual(self.calls, ["keyframe", "vision"] * 3)
        self.assertFalse(list(self.dest.glob("*.mp4")))

    def test_no_approval_by_default(self):
        self.feedback = [{}]
        with self.assertRaisesRegex(ValueError, "vision"):
            self.chain()
        self.assertEqual(len(self.calls), 2)

    def test_budget_before_jobs(self):
        with self.assertRaisesRegex(ValueError, "at least"):
            self.chain(12)
        self.assertFalse(self.calls)

    def test_clone_requires_separate_opt_in(self):
        self.brief["shots"][0]["line"].update(mode="clone", consent_id="demo")
        with self.assertRaisesRegex(ValueError, "not authorized"):
            self.chain()
        self.assertFalse(self.calls)

    def test_interpolation_and_encode(self):
        self.dest.mkdir()
        short = self.dest / "short.mp4"
        production.ff(
            "-i",
            self.mp4,
            "-f",
            "lavfi",
            "-i",
            "sine=duration=0.5",
            "-t",
            "0.5",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            short,
        )
        report = delivery.interpolate(short, self.dest / "motion.mp4", 60)
        self.assertEqual(report["frames"], 30)
        for profile in delivery.PROFILES:
            out = self.dest / (profile + ".mp4")
            result = delivery.encode(short, out, profile)
            self.assertEqual(result["frames"], 15)
            log = production.ff("-i", out, "-t", "0.01", "-f", "null", "-", log=True)
            self.assertIn("Video: h264", log)
            self.assertIn("Audio: aac", log)
            self.assertIn(f"{result['width']}x{result['height']}", log)
            with self.assertRaisesRegex(ValueError, "fresh"):
                delivery.encode(short, out, profile)
