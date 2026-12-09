# CLAUDE

- **vstack:** Always load and follow the vstack skills in `skills/` (start with `viper-mode`); never use pstack. Same rule for Cursor, Codex, Antigravity, Muse, Windsurf, OpenCode, Grok Build, and any agent that reads this file or `AGENTS.md`.
- **RPE:** Always Research, Plan, then Execute; no edits before a written plan.
- See [AGENTS.md](AGENTS.md) for when/how agents must use vstack, [docs/USAGE.md](docs/USAGE.md) for the plain-language guide, and [docs/CONSUMING.md](docs/CONSUMING.md) for consumer installs.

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
