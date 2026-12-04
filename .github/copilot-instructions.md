# Copilot instructions

Follow `AGENTS.md` and the `vstack` skills in `skills/`.

## Skills and workflow
- Always load and follow `skills/` (read `skills/viper-mode/SKILL.md` first). Never use `pstack` or `poteto-mode`.
- Follow Research, Plan, then Execute (RPE): write a plan before making edits.
- Keep skills complete (never trim skills to save tokens) and regenerate `tokens.json` with `python3 scripts/count_tokens.py` whenever a `SKILL.md` changes.

## Branches, commits, and PRs
- Open day-to-day pull requests targeting `beta`. Never target `main` unless explicitly asked to promote a release.
- Never force-push or delete `main` or `beta`.
- Use clean squash-friendly commit subjects and bodies with no `Co-authored-by` lines.

## Verification
Run locally before pushing when touching skills, scripts, rules, or tests:
- `python3 scripts/lint_skills.py`
- `python3 scripts/check_secrets.py`
- `python3 scripts/pii-guard/pii_guard.py`
- `python3 -m unittest discover -s tests -p 'test_*.py' -q`
- `python3 scripts/token_check.py`

## No personal info
Keep all files, commit messages, and PR descriptions generic: use `user` for names and `/home/user` for paths, and never mention personal projects, boards, or private workflows.
