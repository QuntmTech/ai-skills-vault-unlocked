"""Check the bundle and installer in isolated user directories. Never run any skill."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile


PACK = Path(__file__).resolve().parents[2] / "Quick-Install"


class QuickInstallTests(unittest.TestCase):
    def run_install(self, home, *args):
        return subprocess.check_output(
            [sys.executable, str(PACK / "install.py"), *args],
            env={**os.environ, "HOME": str(home)}, text=True)

    def test_individual_uploads(self):
        items = json.loads((PACK / "index.json").read_text())
        self.assertEqual(len(items), 80)
        self.assertEqual(len({i["name"] for i in items}), len(items))
        self.assertEqual(sum(i["folder"].startswith("01 ") for i in items), 17)
        self.assertEqual(sum(i["kind"] == "Independent guide" for i in items), 5)
        with zipfile.ZipFile(PACK / "Skill-Pack.zip") as pack:
            self.assertEqual(sum(n.endswith(".zip") for n in pack.namelist()), len(items))
            self.assertIsNone(pack.testzip())
            for item in items:
                folder, name = item["folder"], item["name"]
                with zipfile.ZipFile(io.BytesIO(pack.read(f"Upload/{folder}/{name}.zip"))) as skill:
                    self.assertEqual([p for p in skill.namelist() if p.endswith("/SKILL.md")],
                                     [name + "/SKILL.md"])
                    self.assertEqual(skill.read(name + "/SKILL.md"), pack.read(f"Text/{folder}/{name}.md"))
                    self.assertIsNone(skill.testzip())

    def test_both_editors_and_reinstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.assertIn("'would install': 160", self.run_install(home, "both", "--preview"))
            self.assertFalse(list(home.iterdir()))
            self.assertIn("'installed': 160", self.run_install(home, "both"))
            self.assertIn("'current': 160", self.run_install(home, "both"))
            self.assertIn("disable-model-invocation: true", (home / ".claude/skills/afk/SKILL.md").read_text())
            self.assertIn("allow_implicit_invocation: false",
                          (home / ".agents/skills/afk/agents/openai.yaml").read_text())
            edited = home / ".agents/skills/better-ui/SKILL.md"
            edited.write_text("keep this edit")
            self.assertIn("skip existing or edited", self.run_install(home, "codex", "--only", "better-ui"))
            self.assertEqual(edited.read_text(), "keep this edit")

    def test_group_and_unmanaged_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            link = home / ".claude/skills/better-ui"
            link.parent.mkdir(parents=True)
            link.symlink_to(home)
            other = link.parent / "better-motion"
            other.mkdir()
            result = self.run_install(home, "claude", "--group", "01")
            self.assertIn("'installed': 15", result)
            self.assertIn("skip link", result)
            self.assertEqual(list(other.iterdir()), [])
            self.assertFalse((home / ".agents").exists())

    def test_copywriting_standalone_matches_group_13(self):
        expected = set(("direct-response-copy angle-finder copychief landing-page-copy "
                        "handle-objection customer-research marketing-psychology ab-testing "
                        "value-prop-statements copy-editing competitors emails signup "
                        "form-cro lead-magnets").split())
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            release = home / "Copywriting-CRO"
            with zipfile.ZipFile(PACK / "Copywriting-CRO.zip") as archive:
                self.assertIsNone(archive.testzip())
                archive.extractall(home)
            self.assertEqual({p.name for p in (release / "Upload").iterdir()},
                             {name + ".zip" for name in expected})
            self.assertEqual({p.stem for p in (release / "Text").glob("*.md")}, expected)
            self.assertIn("'would install': 30", self.run_install(home, "both", "--group", "13", "--preview"))
            result = subprocess.check_output(
                [sys.executable, str(release / "Install/install.py"), "both", "--group", "13"],
                env={**os.environ, "HOME": tmp}, text=True)
            self.assertIn("'installed': 30", result)
            self.assertIn("'current': 30", self.run_install(home, "both", "--group", "13"))
            for host in (".claude", ".agents"):
                directory = home / host / "skills"
                self.assertEqual({p.name for p in directory.iterdir()}, expected)
                for name in expected:
                    for rel in ("SKILL.md", "SOURCE.md", "UPSTREAM.json", "LICENSE", "agents/openai.yaml"):
                        self.assertTrue((directory / name / rel).is_file())
