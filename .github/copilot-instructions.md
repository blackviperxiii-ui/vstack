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

## PR quality gate (2026-12-09)

- **One Ready card per PR.** Cards start Draft; only Ready cards (with clear done-criteria) get built. Fuzzy or large work gets a scout pass first. Keep PRs small; no grab-bag PRs.
- **Current code.** Before starting, and again before merge, pull the latest and confirm you're on current code. Each PR states the `beta` (or default-branch) SHA it started from and exactly what it was tested on.
- **Real tests.** Tests must exercise real behavior (run the script or code against temp dirs or fixtures). Tests that only assert some text exists in a file don't count as proof.
- **Independent review.** A different agent than the builder reviews every PR (Grok Bot or a second agent), plus the Cursor PR Router. `merge-ok` is added only after that review passes.
- **No self-merging.** Builders never merge or approve their own PRs.
- **WIP cap.** At most 3 open PRs per repo. Finish and fix existing PRs before opening new ones.
- **Releases.** Merged work soaks on `beta`, with one manual beta release a week. Never promote `beta` to `main` without the maintainer's explicit say-so.
- **Hold.** Never merge or approve PRs labeled `hold`.
- **Precedence.** Where an earlier line in this file says an agent may squash-merge its own PR once CI is green, or that auto-merge or no review hold is fine, this section takes precedence.
