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
        self.assertEqual(len(items), 65)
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
            self.assertIn("'would install': 130", self.run_install(home, "both", "--preview"))
            self.assertFalse(list(home.iterdir()))
            self.assertIn("'installed': 130", self.run_install(home, "both"))
            self.assertIn("'current': 130", self.run_install(home, "both"))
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
