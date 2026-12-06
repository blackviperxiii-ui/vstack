#!/usr/bin/env python3
"""Vendored extract-taste skill: pin, license, and vstack wiring."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / "skills" / "extract-taste"
PINNED = "aa3806d9817883d1c9d7a0a31d14d22d2da06571"
PINNED_FILES = {
    "GUIDE.md": "dc71887f3c984484c58afb837cb88342955edf34ba50f198cb2c2a31b347c138",
    "LICENSE": "c615621c4cc1676ccde194e7a01b6469ba477780251bd71e007fc473a49c2c2b",
    "canvas/canvas.js": "35759c6b900507021b887378082907c8a26b688e304df74776ad770574a80278",
    "canvas/index.html": "85113ffd9e9e281ec53b96eb473244199e0762ad9c8772e2c3354a0f6d32aa89",
    "measure.mjs": "0d617d2fae0cc6b90240570309a71ad29d388aa1d21daee62b52bb908b3c8ed5",
}

lint_spec = importlib.util.spec_from_file_location(
    "lint_skills", REPO_ROOT / "scripts" / "lint_skills.py"
)
lint_skills = importlib.util.module_from_spec(lint_spec)
lint_spec.loader.exec_module(lint_skills)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ExtractTasteTest(unittest.TestCase):
    def test_ac6_literals(self) -> None:
        manifest = json.loads((SKILL / "VENDORED.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["commit"], PINNED)
        self.assertEqual(manifest["license"], "MIT")
        self.assertEqual(manifest["files"], PINNED_FILES)
        for name, digest in PINNED_FILES.items():
            self.assertEqual(sha256(SKILL / name), digest, name)
        joined = "".join(f"{digest}  {name}\n" for name, digest in sorted(PINNED_FILES.items()))
        self.assertEqual(
            manifest["digest"],
            hashlib.sha256(joined.encode()).hexdigest(),
        )

        license_text = (SKILL / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("Copyright (c) 2026 Julien Thibeaut", license_text)

        notice = (SKILL / "NOTICE.md").read_text(encoding="utf-8")
        self.assertIn("ibelick/skills", notice)
        self.assertIn("Changes made by vstack", notice)

        meta = lint_skills.parse_simple_yaml_frontmatter(
            lint_skills.FRONTMATTER_RE.match(
                (SKILL / "SKILL.md").read_text(encoding="utf-8")
            ).group(1)
        )
        self.assertEqual(meta["name"], "extract-taste")

        self.assertIn("# Extract taste", (SKILL / "GUIDE.md").read_text(encoding="utf-8"))
        self.assertIn(
            "node measure.mjs site  <url> <dir>",
            (SKILL / "measure.mjs").read_text(encoding="utf-8"),
        )
        self.assertTrue((SKILL / "canvas" / "index.html").is_file())
        self.assertTrue((SKILL / "canvas" / "canvas.js").is_file())
        self.assertIn("extract-taste", lint_skills.VENDORED_SKILLS)
        self.assertIn(
            "**extract-taste**",
            (REPO_ROOT / "skills" / "viper-mode" / "SKILL.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "/extract-taste",
            (REPO_ROOT / "skills" / "vstack-help" / "SKILL.md").read_text(encoding="utf-8"),
        )
        self.assertIn("75 focused skills", (REPO_ROOT / "README.md").read_text(encoding="utf-8"))
