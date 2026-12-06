#!/usr/bin/env python3
"""Lint SKILL.md frontmatter, quality gates, and UPSTREAM.json."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
UPSTREAM_PATH = REPO_ROOT / "UPSTREAM.json"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
BANNED_FRONTMATTER_KEYS = frozenset({"mode", "reminder", "aliases"})
ALLOWED_FRONTMATTER_KEYS = frozenset(
    {
        "name",
        "description",
        "license",
        "compatibility",
        "metadata",
        "allowed-tools",
        "disable-model-invocation",
        "user-invocable",
        "argument-hint",
        "paths",
        "icon",
        "color",
    }
)
MAX_DESCRIPTION_CHARS = 1024
MAX_SKILL_LINES = 500
SHORT_PRINCIPLE_LINES = 80
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.M)
PROCEDURE_TITLES = frozenset({"steps", "workflow", "procedure", "playbook"})
NUMBERED_TITLE_RE = re.compile(r"^(\d+)[.)]\s+(\S.*?)\s*$")
STEP_TITLE_RE = re.compile(r"(?i)^step\s+\d+\b\s*[:.)-]?\s*(.*?)\s*$")
RECOVERY_TITLE_RE = re.compile(
    r"(?i)^(error[- ]recovery|failure[- ]handling|troubleshooting|when (this|it) fails)\b"
)
FILLER_RE = re.compile(r"(?i)\b(?:try again|retry again|just retry)\b")
FENCE_RE = re.compile(r"(?im)^```(?:bash|sh|shell|console|zsh|powershell)\b")
TICK_RE = re.compile(
    r"`(?:python3?|pytest|npm|npx|node|git|grep|rg|sqlite3|curl|make|cargo|go|pip3?|gh|test)\b[^`]*`"
)
VERIFY_LINE_RE = re.compile(r"(?im)^(?:verify|check|expected)\s*:.+\S")
LIST_ITEM_RE = re.compile(r"(?m)^\d+[.)]\s+(.+?)\s*$")

# Shrink only. Do not add names. New skills are checked. A name that passes is an error.
LEGACY_EXEMPT = frozenset(
    {
        "automate-me",
        "av-qa-walkthrough",
        "bag-and-tag",
        "blast-radius",
        "create-verification-skill",
        "elevate",
        "follow-through",
        "how",
        "land-it",
        "lean-ci",
        "lean-tests",
        "no-comments",
        "optimize",
        "qa-walkthrough",
        "tdd",
        "updater",
        "why",
    }
)


def parse_simple_yaml_frontmatter(block: str) -> dict[str, str]:
    """Parse minimal YAML key: value lines (no nested structures)."""
    result: dict[str, str] = {}
    for line in block.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            result[key] = value
    return result


def lint_skill(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        errors.append(f"{path}: missing YAML frontmatter delimited by ---")
        return errors
    block = match.group(1)
    for raw_line in block.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw_line[0].isspace() or stripped.startswith("- "):
            errors.append(
                f"{path}: frontmatter must use flat single-line 'key: value' pairs (got {raw_line!r})"
            )
            continue
        if ":" not in raw_line:
            errors.append(f"{path}: invalid frontmatter line without ':' ({raw_line!r})")
    meta = parse_simple_yaml_frontmatter(block)
    if not meta.get("name"):
        errors.append(f"{path}: frontmatter missing 'name'")
    desc = meta.get("description", "")
    if not desc:
        errors.append(f"{path}: frontmatter missing 'description'")
    elif len(desc) > MAX_DESCRIPTION_CHARS:
        errors.append(
            f"{path}: frontmatter description is {len(desc)} chars, limit is {MAX_DESCRIPTION_CHARS}"
        )
    for key in meta:
        if key in BANNED_FRONTMATTER_KEYS:
            errors.append(
                f"{path}: remove ignored frontmatter key '{key}' (Cursor does not apply it)"
            )
        elif key not in ALLOWED_FRONTMATTER_KEYS:
            errors.append(
                f"{path}: unsupported frontmatter key '{key}' (not in Agent Skills / host spec)"
            )
    return errors


def lint_name_matches_dir(path: Path) -> list[str]:
    """Hosts key a skill by its folder; a different frontmatter name hides it."""
    match = FRONTMATTER_RE.match(path.read_text(encoding="utf-8"))
    if not match:
        return []
    name = parse_simple_yaml_frontmatter(match.group(1)).get("name")
    if name and name != path.parent.name:
        return [f"{path}: frontmatter name '{name}' must match folder '{path.parent.name}'"]
    return []


def lint_skill_length(path: Path) -> list[str]:
    count = len(path.read_text(encoding="utf-8").splitlines())
    if count >= MAX_SKILL_LINES:
        return [f"{path}: SKILL.md has {count} lines, limit is {MAX_SKILL_LINES - 1}"]
    return []


def lint_mcp_json(skill_dir: Path) -> list[str]:
    if not skill_dir.is_dir():
        return []
    return [
        f"{hit}: skill directory must not contain .mcp.json"
        for hit in sorted(skill_dir.rglob(".mcp.json"))
    ]


def _headings(text: str) -> list[tuple[int, str, int, int]]:
    found: list[tuple[int, str, int, int]] = []
    for match in HEADING_RE.finditer(text):
        found.append(
            (len(match.group(1)), match.group(2).strip(), match.end(), match.start())
        )
    return found


def _section_end(
    heads: list[tuple[int, str, int, int]], index: int, level: int, text_len: int
) -> int:
    for level2, _, _, start2 in heads[index + 1 :]:
        if level2 <= level:
            return start2
    return text_len


def _normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip().lower())


def _is_procedure_heading(title: str) -> bool:
    if _normalize_title(title) in PROCEDURE_TITLES:
        return True
    if STEP_TITLE_RE.match(title) or NUMBERED_TITLE_RE.match(title):
        return True
    return False


def _recovery_bodies(text: str) -> list[str]:
    heads = _headings(text)
    bodies: list[str] = []
    for index, (level, title, body_start, _) in enumerate(heads):
        if not RECOVERY_TITLE_RE.match(_normalize_title(title)):
            continue
        end = _section_end(heads, index, level, len(text))
        bodies.append(text[body_start:end])
    return bodies


def lint_retry_filler(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for body in _recovery_bodies(text):
        match = FILLER_RE.search(body)
        if match:
            errors.append(
                f"{path}: low-signal retry filler {match.group(0)!r} in an error-recovery section"
            )
    return errors


def _collect_steps(text: str) -> list[str]:
    heads = _headings(text)
    steps: list[str] = []
    for index, (level, title, body_start, _) in enumerate(heads):
        numbered = NUMBERED_TITLE_RE.match(title)
        if numbered:
            steps.append(numbered.group(2).strip())
            continue
        step_heading = STEP_TITLE_RE.match(title)
        if step_heading:
            steps.append(step_heading.group(1).strip())
            continue
        if _normalize_title(title) not in PROCEDURE_TITLES:
            continue
        end = _section_end(heads, index, level, len(text))
        for item in LIST_ITEM_RE.finditer(text[body_start:end]):
            steps.append(item.group(1).strip())
    return steps


def _single_goal(goal: str) -> bool:
    if not goal.strip():
        return False
    plain = re.sub(r"`[^`]*`", "", goal).replace("**", "")
    parts = [part for part in re.split(r"[.!?;]", plain) if part.strip()]
    return len(parts) <= 1


def _has_verifiable_check(text: str) -> bool:
    return bool(FENCE_RE.search(text) or TICK_RE.search(text) or VERIFY_LINE_RE.search(text))


def _has_recovery_section(text: str) -> bool:
    return any(
        RECOVERY_TITLE_RE.match(_normalize_title(title)) for _, title, _, _ in _headings(text)
    )


def _is_procedural(text: str) -> bool:
    return any(_is_procedure_heading(title) for _, title, _, _ in _headings(text))


def _procedural_failures(path: Path, text: str) -> list[str]:
    if not _is_procedural(text):
        return []
    errors: list[str] = []
    steps = _collect_steps(text)
    if len(steps) < 2 or any(not _single_goal(step) for step in steps):
        errors.append(f"{path}: procedural skill needs numbered single-goal steps")
    if not _has_verifiable_check(text):
        errors.append(
            f"{path}: procedural skill needs a concrete command or verifiable check"
        )
    if not _has_recovery_section(text):
        errors.append(f"{path}: procedural skill needs an error-recovery section")
    return errors


def lint_procedural(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    name = path.parent.name
    failures = _procedural_failures(path, text)
    if name in LEGACY_EXEMPT:
        if not failures:
            return [
                f"{path}: remove '{name}' from LEGACY_EXEMPT (procedural checks pass)"
            ]
        return []
    if (path.parent / "VENDORED.json").is_file():
        return []
    if name.startswith("principle-") and len(text.splitlines()) < SHORT_PRINCIPLE_LINES:
        return []
    return failures


def lint_upstream() -> list[str]:
    errors: list[str] = []
    if not UPSTREAM_PATH.is_file():
        errors.append(f"{UPSTREAM_PATH}: file not found")
        return errors
    try:
        data = json.loads(UPSTREAM_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{UPSTREAM_PATH}: invalid JSON: {exc}")
        return errors
    for field in ("repo", "path", "branch", "last_synced_sha", "mapping", "unported"):
        if field not in data:
            errors.append(f"{UPSTREAM_PATH}: missing field '{field}'")
    if "mapping" in data and not isinstance(data["mapping"], dict):
        errors.append(f"{UPSTREAM_PATH}: 'mapping' must be an object")
    if "unported" in data and not isinstance(data["unported"], list):
        errors.append(f"{UPSTREAM_PATH}: 'unported' must be a list")
    return errors


VENDORED_SKILLS = frozenset(
    {
        "stageshow",
        "modern-web-guidance",
        "chrome-extensions",
        "database-architect",
        "extract-taste",
    }
)
# Words that tie a skill or doc to one maintainer's tools. The pack is used by
# people who have none of them. The single-skill install is listed because it
# leaves viper-mode without the sibling skills it opens by relative path.
MAINTAINER_ONLY_RE = re.compile(
    r"\bNotion\b|\bGrokHub\b|Command Cent(?:er|re)|--skill viper-mode"
)
BOLD_RE = re.compile(r"\*\*([^*\n]+?)\.?\*\*")


def _kebab(title: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "", title.lower().replace(" ", "-"))


def lint_routing(skills_dir: Path) -> list[str]:
    """Every skill is reachable from the router and listed in the help map."""
    router_dir = skills_dir / "viper-mode"
    help_md = skills_dir / "vstack-help" / "SKILL.md"
    if not (router_dir / "SKILL.md").is_file() or not help_md.is_file():
        return []
    router = (router_dir / "SKILL.md").read_text(encoding="utf-8")
    playbooks = "".join(
        f.read_text(encoding="utf-8") for f in sorted(router_dir.glob("playbooks/*.md"))
    )
    routed = {m.strip() for m in BOLD_RE.findall(router + playbooks)}
    principles = {"principle-" + _kebab(t) for t in routed}
    help_text = help_md.read_text(encoding="utf-8")
    errors: list[str] = []
    for skill_dir in sorted(skills_dir.iterdir()):
        name = skill_dir.name
        if not (skill_dir / "SKILL.md").is_file() or name == "viper-mode":
            continue
        if name.startswith("principle-"):
            if name not in routed and name not in principles:
                errors.append(f"{skill_dir}: no viper-mode principle entry names it")
            continue
        if name not in routed:
            errors.append(
                f"{skill_dir}: viper-mode never routes to it (add a **{name}** trigger)"
            )
        if name != "vstack-help" and f"/{name}`" not in help_text:
            errors.append(f"{skill_dir}: missing from the vstack-help skill table")
    return errors


FENCED_CODE_RE = re.compile(r"```[\s\S]*?```")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")


def lint_rules_parity(root: Path) -> list[str]:
    """Plugin rule and workspace rule must stay identical."""
    plugin_rule = root / "rules" / "vstack.mdc"
    cursor_rule = root / ".cursor" / "rules" / "vstack.mdc"
    if not plugin_rule.is_file() and not cursor_rule.is_file():
        return []
    if not plugin_rule.is_file():
        return [f"{plugin_rule}: missing plugin rule (expected to match {cursor_rule})"]
    if not cursor_rule.is_file():
        return [f"{cursor_rule}: missing workspace rule (expected to match {plugin_rule})"]
    if plugin_rule.read_text(encoding="utf-8") != cursor_rule.read_text(encoding="utf-8"):
        return [f"{cursor_rule}: must match {plugin_rule} verbatim"]
    return []


def lint_skill_links(skills_dir: Path) -> list[str]:
    """Verify relative markdown links inside non-vendored skills resolve on disk."""
    if not skills_dir.is_dir():
        return []
    errors: list[str] = []
    for skill_dir in sorted(skills_dir.iterdir()):
        if not skill_dir.is_dir() or skill_dir.name in VENDORED_SKILLS:
            continue
        for md_file in sorted(skill_dir.rglob("*.md")):
            text = FENCED_CODE_RE.sub("", md_file.read_text(encoding="utf-8"))
            text = INLINE_CODE_RE.sub("", text)
            for match in MD_LINK_RE.finditer(text):
                target = match.group(1).strip()
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                rel_path = target.split("#", 1)[0].split("?", 1)[0]
                if not rel_path:
                    continue
                if not (md_file.parent / rel_path).exists():
                    errors.append(
                        f"{md_file}: broken relative link target {target!r}"
                    )
    return errors


def lint_maintainer_only(root: Path) -> list[str]:
    """Skills, rules, and user/host docs name no maintainer-only tool."""
    files = [
        root / "README.md",
        *sorted((root / "docs").glob("*.md")),
        *sorted((root / ".github").glob("*.md")),
        *sorted((root / "rules").glob("*.mdc")),
        *sorted((root / ".cursor" / "rules").glob("*.mdc")),
    ]
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for skill_dir in sorted(skills_dir.iterdir()):
            if skill_dir.name not in VENDORED_SKILLS:
                files.extend(sorted(skill_dir.rglob("*.md")))
    errors: list[str] = []
    for path in files:
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            hit = MAINTAINER_ONLY_RE.search(line)
            if hit:
                errors.append(
                    f"{path}:{number}: {hit.group(0)!r} assumes a tool or install "
                    "other users do not have"
                )
    return errors


def main() -> int:
    errors: list[str] = []
    errors.extend(lint_upstream())
    errors.extend(lint_routing(SKILLS_DIR))
    errors.extend(lint_maintainer_only(REPO_ROOT))
    errors.extend(lint_rules_parity(REPO_ROOT))
    errors.extend(lint_skill_links(SKILLS_DIR))
    if SKILLS_DIR.is_dir():
        for skill_dir in sorted(SKILLS_DIR.iterdir()):
            if not skill_dir.is_dir():
                continue
            errors.extend(lint_mcp_json(skill_dir))
            skill_md = skill_dir / "SKILL.md"
            if skill_md.is_file():
                errors.extend(lint_skill(skill_md))
                errors.extend(lint_name_matches_dir(skill_md))
                errors.extend(lint_skill_length(skill_md))
                errors.extend(lint_retry_filler(skill_md))
                errors.extend(lint_procedural(skill_md))
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print("lint OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
