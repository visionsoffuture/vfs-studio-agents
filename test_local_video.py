import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import production as media
from vfs_video import local, pipeline, planning, policy

PASS = {
    "verdict": "pass",
    "issues": [],
    "description": "clear",
    "face_ok": True,
    "fingers_ok": True,
    "composition_ok": True,
    "style_ok": True,
}
FAIL = dict(
    PASS, verdict="revise", issues=["fingers"], description="extra finger", fingers_ok=False
)


class Vision(unittest.TestCase):
    def test_cheaper_blocking_is_advisory(self):
        self.assertEqual(planning.suggest(288, 24), [120, 168])
        for n in range(120, 1201):
            parts = planning.suggest(n, 24)
            self.assertEqual(sum(parts), n)
            self.assertTrue(all(120 <= p <= 240 for p in parts))
            self.assertEqual(sum((p + 119) // 120 for p in parts), (n + 119) // 120)

    def test_vision(self):
        reply = {"done": True, "message": {"content": json.dumps(FAIL)}}
        with (
            patch.object(local, "request", return_value={"capabilities": ["vision"]}),
            patch.object(pipeline, "post_json", return_value=reply) as post,
        ):
            result = policy.review("test", "keyframe", {}, {"first": "img1"}, {"0": "img2"})
            self.assertEqual(result["corrections"], [pipeline.ISSUES["fingers"]])
            self.assertEqual(post.call_args.args[:2], (11434, "/api/chat"))
            self.assertEqual(post.call_args.args[2]["messages"][1]["images"], ["img1", "img2"])
            with self.assertRaises(ValueError):
                policy.approve(result)
            reply["message"]["content"] = json.dumps(dict(PASS, face_ok=False))
            with self.assertRaises(ValueError):
                policy.review("test", "keyframe", {}, {}, {})

    def test_missing_or_cloud_model(self):
        for response in [
            OSError(),
            {"capabilities": ["vision"], "remote_host": "remote"},
            {"capabilities": ["tools"]},
        ]:
            with (
                patch.object(local, "request", side_effect=[response]),
                patch.object(pipeline, "post_json") as vendor,
            ):
                with self.assertRaises(ValueError):
                    policy.review("test", "keyframe", {}, {}, {})
                vendor.assert_not_called()

    def test_no_paid_comfy_nodes(self):
        with patch.object(local, "request") as send:
            with self.assertRaisesRegex(ValueError, "local core"):
                local.comfy(
                    {"0": {"class_type": "VendorImageAPI"}, "1": {"class_type": "SaveImage"}},
                    "1",
                    "x.png",
                )
            send.assert_not_called()

    def test_comfy(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "out.png"
            graph = policy.substitute(
                {"1": {"class_type": "SaveImage", "inputs": {"name": "VFS_SEED"}}}, {"VFS_SEED": 3}
            )
            self.assertEqual(graph["1"]["inputs"]["name"], 3)
            entry = {
                "status": {"status_str": "success"},
                "outputs": {
                    "1": {"images": [{"filename": "x.png", "subfolder": "", "type": "output"}]}
                },
            }
            with patch.object(
                local,
                "request",
                side_effect=[
                    {"prompt_id": "job"},
                    {"job": entry},
                    bytes.fromhex("89504e470d0a1a0a"),
                ],
            ) as call:
                self.assertEqual(local.comfy(graph, "1", dest), "job")
                self.assertEqual(call.call_args_list[1].args[1], "/history/job")
                self.assertTrue(dest.is_file())


class LocalMedia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.storage = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.storage.cleanup)
        cls.root = Path(cls.storage.name)
        cls.source = cls.root / "clip.mp4"
        cls.sound = cls.root / "line.wav"
        media.ff(
            "-f",
            "lavfi",
            "-i",
            "testsrc2=s=96x160:d=1:r=24",
            "-f",
            "lavfi",
            "-i",
            "sine=duration=1",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            cls.source,
        )
        media.ff("-f", "lavfi", "-i", "sine=duration=0.5", cls.sound)
        cls.draft = cls.root / "draft.mp4"
        media.ff(
            "-f",
            "lavfi",
            "-i",
            "color=blue:s=720x1280:d=5:r=24",
            "-c:v",
            "libx264",
            "-threads",
            2,
            "-preset",
            "ultrafast",
            cls.draft,
        )

    def setUp(self):
        self.dest = self.root / self._testMethodName
        self.dest.mkdir()

    def test_last(self):
        actual = self.dest / "last.png"
        expected = self.dest / "ref.png"
        local.last(self.source, actual)
        media.ff("-i", self.source, "-vf", "select=eq(n\\,23)", "-frames:v", 1, expected)
        self.assertEqual(actual.read_bytes(), expected.read_bytes())
        with self.assertRaises(ValueError):
            local.last(self.source, actual)

    def test_edit_and_duck(self):
        clip = self.dest / "edit.mp4"
        local.edit(self.source, clip, 0.1, 0.8, [1.0, 0.8], 90, [80, 128, 0, 0])
        self.assertAlmostEqual(media.duration(clip), 0.9, delta=0.10)
        self.assertAlmostEqual(media.frames(clip, 24) / 24, 0.9, delta=0.10)
        wav = self.dest / "duck.wav"
        local.duck(self.sound, self.sound, wav)
        self.assertAlmostEqual(media.duration(wav), 0.5, delta=0.03)

    def backend(self):
        b = planning.read("examples/ai-video.json")
        b["shots"] = b["shots"][:1]
        b["frames"] = 144
        s = b["shots"][0]
        s.pop("line")
        s["foley"]["local_file"] = "line.wav"
        with patch.object(policy, "require_vision"):
            return policy.Backend(b, self.root, self.dest, 8192, "demo", 2)

    def draft_request(self):
        return {
            "id": "scene_01_shot_01_v1",
            "first_frame": "static",
            "last_frame": "end",
            "corrections": [],
            "refs": {},
            "spec": {
                "size": [1080, 1920],
                "length": 144,
                "fps": 24,
                "motion": {"contact": 24},
                "prompt": "lift",
                "negative": [],
                "locks": {"seed": 4},
                "mode": "pro",
                "extend": True,
            },
        }

    def test_paid_block(self):
        backend = self.backend()
        with (
            patch.object(policy, "review", return_value=FAIL),
            patch.object(pipeline, "post_json") as vendor,
        ):
            for stage in ["extend", "upscale", "text-to-video", "i2v"]:
                with self.assertRaises(ValueError):
                    backend(stage, self.draft_request())
            vendor.assert_not_called()

    def test_no_paid_retry(self):
        backend = self.backend()
        with (
            patch.object(policy, "review", side_effect=[PASS, FAIL]),
            patch.object(
                pipeline, "post_json", return_value={"media": pipeline.encode_file(self.draft)}
            ) as vendor,
        ):
            with self.assertRaisesRegex(ValueError, "blocked"):
                backend("i2v", self.draft_request())
            self.assertEqual(vendor.call_count, 1)

    def test_two_segments(self):
        backend = self.backend()
        with (
            patch.object(policy, "review", return_value=PASS) as review,
            patch.object(
                pipeline, "post_json", return_value={"media": pipeline.encode_file(self.draft)}
            ) as vendor,
        ):
            out = backend("i2v", self.draft_request())
            self.assertEqual(vendor.call_count, 2)
            self.assertEqual(review.call_count, 4)
            for call in vendor.call_args_list:
                port, path, job = call.args
                self.assertEqual((port, path), (8192, "/v1/i2v"))
                self.assertEqual(
                    (job["mode"], job["resolution"], job["seconds"]), ("standard", "720p", 5)
                )
                self.assertNotIn("extend", job)
            expected = self.dest / "drafts/scene_01_shot_01_v1/join1.png"
            self.assertEqual(
                vendor.call_args.args[2]["first_frame"], pipeline.encode_file(expected)
            )
            pipeline.save(self.dest / "joined.mp4", out)
            self.assertEqual(media.frames(self.dest / "joined.mp4", 24), 144)

    def test_end_to_end_policy(self):
        import io
        from contextlib import redirect_stdout

        b = planning.read("examples/ai-video.json")
        b["shots"] = b["shots"][:1]
        s = b["shots"][0]
        s.pop("line")
        s["length"] = b["frames"] = 120
        s["foley"]["local_file"] = "line.wav"
        b["size"] = [180, 320]
        img = self.root / "static.png"
        local.last(self.source, img)
        s["first"] = s["last"] = b["locks"]["style_ref"] = img.name
        b["cast"]["maker"]["views"] = {key: img.name for key in planning.VIEWS}

        def reply(port, path, req):
            if path == "/api/chat":
                return {"done": True, "message": {"content": json.dumps(PASS)}}
            self.assertEqual((port, path), (8192, "/v1/i2v"))
            return {"media": pipeline.encode_file(self.draft)}

        dest = self.dest / "run"
        with (
            patch.object(policy, "require_vision"),
            patch.object(pipeline, "post_json", side_effect=reply),
            redirect_stdout(io.StringIO()),
        ):
            backend = policy.Backend(b, self.root, dest, 8192, "demo", 1)
            result = pipeline.execute(b, self.root, dest, backend, 5)
            self.assertEqual(backend.calls, 1)
            self.assertEqual(media.frames(result, 24), 120)

    def test_wrong_resolution(self):
        with self.assertRaises(ValueError):
            policy.verify_draft(self.draft, 24, {"width": 1920, "height": 1080})

    def test_rife_fallback(self):
        with (
            patch.object(local.shutil, "which", return_value=None),
            patch.object(local.delivery, "interpolate") as fallback,
        ):
            local.ncnn(self.source, self.dest / "inter.mp4", "rife", 24, 60)
            fallback.assert_called_once()
            with self.assertRaises(ValueError):
                local.ncnn(self.source, self.dest / "up.mp4", "esrgan", 24, 24)
