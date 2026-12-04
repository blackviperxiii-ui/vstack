#!/usr/bin/env python3
"""Guards for bag-and-tag skill (SKILL + GUIDE)."""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / "skills" / "bag-and-tag" / "SKILL.md"
GUIDE = REPO_ROOT / "skills" / "bag-and-tag" / "GUIDE.md"


class BagAndTagSkillTest(unittest.TestCase):
    def test_guide_exists(self) -> None:
        self.assertTrue(GUIDE.is_file(), "GUIDE.md required (stageshow pattern)")

    def test_skill_points_at_guide_and_ritual(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("GUIDE.md", text)
        self.assertIn("/bag-and-tag", text)
        self.assertIn("beta", text)
        self.assertIn("main", text)
        self.assertIn("VERSION", text)
        self.assertIn("CONSUMING.md", text)
        # Must not use banned generic names as the skill identity
        self.assertNotRegex(text, r"(?i)\b/ship\b|\b/deploy\b|\bfull-ship\b")
        # Cursor often fails to attach a raw /bag-and-tag; plain-language phrases must also load it.
        desc = text.split("---", 2)[1]
        for needle in (
            "bag and tag",
            "use the bag and tag skill",
            "promote beta to main",
            "tag a release",
            "clearly asked in this turn",
        ):
            self.assertIn(needle, desc)
        self.assertNotIn("disable-model-invocation", desc)
        self.assertNotIn("aliases:", desc)
        self.assertIn("/bag-and-tag", desc)
        self.assertNotIn("do not start", desc.lower())

    def test_frontmatter_is_flat_and_portable(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        frontmatter = text.split("---", 2)[1].strip("\n")
        for line in frontmatter.splitlines():
            self.assertFalse(
                line[0].isspace() or line.lstrip().startswith("- "),
                f"non-flat YAML line breaks Cursor/Agent Skills parsers: {line!r}",
            )
            self.assertIn(":", line)

    def test_viper_mode_and_rules_provide_slash_fallback(self) -> None:
        viper = (REPO_ROOT / "skills" / "viper-mode" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        for needle in ("bag and tag", "/bag-and-tag", "promote beta to main", "../<name>/SKILL.md"):
            self.assertIn(needle, viper)
        plugin_rule = (REPO_ROOT / "rules" / "vstack.mdc").read_text(encoding="utf-8")
        cursor_rule = (REPO_ROOT / ".cursor" / "rules" / "vstack.mdc").read_text(
            encoding="utf-8"
        )
        self.assertEqual(plugin_rule, cursor_rule)
        self.assertIn("skills/<skill>/SKILL.md", plugin_rule)
        self.assertIn("/bag-and-tag", plugin_rule)

    def test_guide_covers_promote_tag_verify(self) -> None:
        text = GUIDE.read_text(encoding="utf-8")
        for needle in (
            "explicit",
            "force-push",
            "plugin.json",
            "Agent Plugins",
            "vX.Y.Z",
            "release.yml",
            "install.sh",
            "CONSUMING.md",
        ):
            self.assertIn(needle, text, f"GUIDE missing {needle!r}")
        self.assertNotRegex(text, r"(?i)\bfull-ship\b")


if __name__ == "__main__":
    unittest.main()
