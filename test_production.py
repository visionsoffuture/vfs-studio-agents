import unittest, json, tempfile
from pathlib import Path
from production import lint, srt, render, ff, scan


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.p=json.loads(Path("examples/plan.json").read_text("utf-8-sig"))
        self.a,self.b=self.p["shots"]

    def reject(self,key):
        with self.assertRaisesRegex(ValueError,key):
            lint(self.p)

    def test_inventory(self):
        self.a["refs"].append("radio")
        self.reject("duplicate")

    def test_mixed_sheet(self):
        self.a["refs"].append("cake")
        self.reject("mixed")

    def test_weather(self):
        self.a["prompt"]+=" Snow."
        self.reject("stale")

    def test_identity(self):
        self.a["traits"]["A"]=["green hat"]
        self.reject("identity")

    def test_pose(self):
        self.b["start"]="seated"
        self.reject("pose")
        self.b["bridge"]="time jump"
        lint(self.p)

    def test_sky(self):
        self.b["camera"]="zoom"
        self.reject("locked")

    def test_voice(self):
        self.p["audio"][0]["voice"]="take2"
        self.reject("voice drift")

    def test_lips(self):
        self.p["audio"][0]["mouth"]=[20,104]
        self.reject("lip window")

    def test_subtitle(self):
        self.p["cues"].append([60,90,"გამარჯობა"])
        self.reject("overlap")

    def test_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for color,file in [("red","a.mp4"),("blue","b.mp4")]:
                ff("-f","lavfi","-i",f"color=c={color}:size=90x160:r=25:d=3",root/file)
            ff("-f","lavfi","-i","sine=frequency=440:duration=1",root/"voice.wav")
            lint(self.p)
            srt(self.p,root/"data.srt")
            self.assertIn("00:00:00,200",(root/"data.srt").read_text("utf-8-sig"))
            self.assertIn("125 frames",render(self.p,root,root/"check.mp4"))
            self.p["audio"][0]["until"]=10
            with self.assertRaisesRegex(ValueError,"exceeds"):
                render(self.p,root,root/"bad.mp4")

class Scratch(unittest.TestCase):
    def test_offline_voice(self):
        import importlib.util, subprocess, sys, wave
        if not importlib.util.find_spec("espeakng_loader"):
            self.skipTest("optional voice package")
        with tempfile.TemporaryDirectory() as tmp:
            for lang,line in [("ka","როგორ ხარ?"),("en-us","How are you?")]:
                src=Path(tmp,lang+".txt")
                dst=src.with_suffix(".wav")
                src.write_text(line,encoding="utf8")
                subprocess.run([sys.executable,"scratch_voice.py",lang,src,dst],check=True,timeout=20)
                with wave.open(str(dst)) as audio:
                    self.assertGreater(audio.getnframes(),audio.getframerate()/5)
