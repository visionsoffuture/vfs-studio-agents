import unittest, tomllib, tempfile, shutil, json
from pathlib import Path
from studio import check, report, roles, post, team


class Studio(unittest.TestCase):
    def test_agents(self):
        for k in roles:
            agent = tomllib.loads(Path(f".codex/agents/vfs_{k}.toml").read_text("utf8"))
            self.assertEqual(agent["name"], "vfs_"+k)
            skill = agent["developer_instructions"].split("and ")[1].split("SKILL.md")[0]
            self.assertTrue(Path(skill,"SKILL.md").exists())

    def test_post(self):
        for k in post:
            agent=tomllib.loads(Path(f".codex/agents/vfs_{k}.toml").read_text("utf8"))
            self.assertEqual(agent["name"], "vfs_"+k)
        with self.assertRaises(FileNotFoundError):
            team("examples/demo")

    def test_demo(self):
        self.assertIn("awaiting_data",check("examples/demo"))
        self.assertIn("lead only C",report("examples/demo.csv"))

    def test_bad_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp,"test.csv")
            csv = Path("examples/demo.csv").read_text("utf-8-sig")
            for bad in [csv.replace("1000","0",1),csv.replace("72h","24h",1),csv.replace(",B,",",A,")]:
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    report(p)
            p.write_text(csv.replace("1200,36","1200,12").replace("2000,44","2000,40"))
            self.assertIn("Inconclusive",report(p))

    def test_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = shutil.copytree("examples/demo",Path(tmp,"run"))
            p = folder/"writer.json"
            r = json.loads(p.read_text("utf-8-sig"))
            r["data"]["body"][0][0] = 3
            p.write_text(json.dumps(r))
            with self.assertRaises(ValueError):
                check(folder)
