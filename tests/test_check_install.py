#!/usr/bin/env python3
"""check_install.sh passes a whole pack and names what a broken install lacks."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK = REPO_ROOT / "skills" / "setup-vstack" / "scripts" / "check_install.sh"
INSTALL_FOR = REPO_ROOT / "scripts" / "install_for.sh"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", *args], capture_output=True, text=True, timeout=120)


class CheckInstallTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)

    def install(self, *extra: str) -> Path:
        done = run(str(INSTALL_FOR), "--host", "agents", "--project", str(self.project),
                   "--mode", "copy", *extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.project / ".agents" / "skills"

    def test_installed_copy_checks_itself(self) -> None:
        skills = self.install()
        done = run(str(skills / "setup-vstack" / "scripts" / "check_install.sh"))
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("OK", done.stdout)

    def test_single_skill_install_fails(self) -> None:
        skills = self.install("--skill", "viper-mode")
        done = run(str(CHECK), "--dir", str(skills))
        self.assertEqual(done.returncode, 1)
        self.assertIn("install the whole pack", done.stdout)

    def test_project_needs_pointer(self) -> None:
        skills = self.install()
        missing = run(str(CHECK), "--dir", str(skills), "--project", str(self.project))
        self.assertEqual(missing.returncode, 1)
        self.assertIn("no vstack pointer", missing.stdout)
        (self.project / "AGENTS.md").write_text("## vstack\n", encoding="utf-8")
        found = run(str(CHECK), "--dir", str(skills), "--project", str(self.project))
        self.assertEqual(found.returncode, 0, found.stdout)

    def test_dangling_link_is_reported(self) -> None:
        skills = self.install()
        (skills / "gone").symlink_to(self.project / "nowhere")
        done = run(str(CHECK), "--dir", str(skills))
        self.assertEqual(done.returncode, 1)
        self.assertIn("no longer exists", done.stdout)


if __name__ == "__main__":
    unittest.main()
