# AGENTS

## vstack skills

Always load and follow the vstack skills in `skills/` (start with `viper-mode`). Never use pstack.

### When and how coding agents must use vstack

Applies to Cursor, Claude Code, Codex, Antigravity, Muse Code, Windsurf/Cascade, OpenCode, Grok Build, Grok Bot / GrokHub (optional consume), Aider/Continue (via `AGENTS.md`), and any other agent working in this repository that reads `AGENTS.md` / `skills/`.

1. **Must use vstack** for nontrivial work here: code, scripts, CI, docs that change agent behavior, reviews, and shipping. Load `skills/` before planning or editing; read `skills/viper-mode/SKILL.md` first.
2. **How:** Follow `viper-mode` (playbook + principles + evidence). Use supporting skills as needed (`setup-vstack`, `in-your-own-words`, `how`, `why`, `architect`, `blast-radius`, `principle-*`, `qa-walkthrough`, `av-qa-walkthrough`). Prefer Auto / Composer 2.5 Standard; keep parent context short; verify before claiming done.
3. **Never use pstack** (or `poteto-mode`) in this repo. Upstream pstack is tracked only via `UPSTREAM.json` and sync tooling — not as the active skill pack.
4. **Skills carry everything the agent needs to do the job right.** Procedure, edge cases, stop conditions and examples belong in the skill (long ones in the skill's `references/` or `playbooks/`). Never trim a skill to save tokens: a skill that prevents one wrong turn saves more than its length costs. Cut only what does not change what the agent does. Human-facing how-to text still goes in `docs/USAGE.md` and `docs/CONSUMING.md`.
5. **RPE:** Always Research, Plan, then Execute; no edits before a written plan.

Human-oriented how/when/examples: [docs/USAGE.md](docs/USAGE.md). Consumer install matrix: [docs/CONSUMING.md](docs/CONSUMING.md).


## Branches

- **`beta`** is the working integration branch. Land agent and day-to-day changes here.
- **`main`** is the stable line. Do **not** open PRs from `beta` → `main` or promote `beta` to `main` unless the user explicitly asks.

## Pull requests and merge

- Open PRs targeting **`beta`** (or `main` only when the user directs a stable release).
- **Squash merge** when CI is green. No review holds are required (0 approving reviews).
- **Auto-merge** is allowed when checks pass.
- Delete the head branch after merge when GitHub offers it.
- Never force-push or delete `main` or `beta`.

## CI

- **CI** runs on push and PR to `main` and `beta` (`lint`, `token-check`). PRs must be green before merge.
- `token-check` fails only when `tokens.json` is stale; regenerate it with `python3 scripts/count_tokens.py` whenever a `SKILL.md` changes. Skill size is reported, not capped. Do not add size limits back without user approval.

## Verification

Run locally before pushing when you touch scripts, skills, or tests:

```bash
python3 scripts/lint_skills.py
python3 scripts/check_secrets.py
python3 -m unittest discover -s tests -p 'test_*.py' -q
pip install -r requirements-ci.txt && python3 scripts/token_check.py
```

## No personal info (hard rule)

This is open-source work meant for anyone to use. Keep every file, commit, PR and issue generic.

- Never include a real name, nickname used as a person, personal email, phone, address, employer, city, machine name, or real home-folder path. Where a name is needed, write "user". Paths use `/home/user`.
- Never mention the maintainer's other projects, personal bots or assistants, task boards, or personal workflow (Notion cards, Slack pings, approval habits). Examples use neutral names like `my-app`.
- Commits use the GitHub no-reply email. Squash merges use a clean subject and body with no `Co-authored-by` lines.
- `scripts/pii-guard/pii_guard.py` runs in CI as the required `pii-guard` check; run it locally before pushing.
