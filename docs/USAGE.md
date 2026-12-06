# How and when to use vstack

**Viper Stack (vstack)** is a small set of agent skills that make coding agents work with more rigor, and spend fewer tokens because they get the work right the first time. You keep the engineering habits (playbooks, principles, verify before claiming done) while defaulting to Auto or Composer 2.5 Standard so allowance lasts longer.

This repo is **blackviperxiii-ui/vstack**. It is actively maintained. Use **vstack**, not pstack.

For agents working *in this repo*, also read [AGENTS.md](../AGENTS.md). For installing into other agents and projects, see [CONSUMING.md](CONSUMING.md) (Works-with matrix).

## First 5 minutes

1. **Install** — Cursor / Claude Code: plugin or marketplace ([CONSUMING.md](CONSUMING.md); Cursor Projects: Import from Repo checklist there). Other hosts: `./scripts/install_for.sh --host agents --project /path/to/app`, or `npx skills add blackviperxiii-ui/vstack` with every skill selected. Then add the `AGENTS.md` pointer and run the install check ([CONSUMING.md](CONSUMING.md#four-steps-on-any-agent)).
2. **Bind the skill** — In Cursor, pick **`/viper-mode`** from the `/` menu (plain text may not attach it), then state a goal.
3. **Try one example** — e.g. `/viper-mode Fix token_check false positive when tokens.json is fresh`. Expect playbook + root-cause fix + verify before a PR to **`beta`**.

More detail: [Quick start](#quick-start) and [Concrete examples](#concrete-examples) below.

## What vstack is (plain words)

Think of vstack as a playbook pack for your agent:

1. **`viper-mode`** is the main router. It picks a playbook, builds a short todo list, applies principles (smallest fix, verify the real artifact, fix root causes), and uses subagents carefully so the parent chat stays short.
2. Supporting skills cover setup (`setup-vstack`), restating goals (`in-your-own-words`), understanding code (`how`, `why`, `teach`, `recall`), design (`architect`, `figure-it-out`), review (`blast-radius`, `interrogate`), bugs (`tdd`), product feel (`land-it`), UI craft (`elevate`), performance (`optimize`), CI speed and cost (`lean-ci`), promote/release (`bag-and-tag`), app QA (`qa-walkthrough`, `av-qa-walkthrough`), and one `principle-*` skill per principle `viper-mode` cites.
3. Repo tooling (`scripts/`, CI) keeps skills well-formed and safe (lint, secret scan) and reports their size without capping it. That tooling is for *maintaining* vstack; day-to-day *use* is loading the skills.

Credit for the method goes to Lauren Tan’s pstack. Naming and branding here are Viper Stack only.

## When to use

Use vstack when the work needs deliberate engineering, not a one-line chat answer:

| Situation | Use vstack? |
|-----------|-------------|
| Nontrivial code, architecture, data modeling, API boundaries | Yes — start with `viper-mode` |
| Bugs, refactors, perf work, shipping PRs, reviews | Yes |
| Multi-step or ambiguous work where you want a playbook + evidence | Yes |
| The app works but “doesn’t hit right” (feel, interactivity, QoL) | Yes — `/land-it` (whole-app feel dive + ranked low-effort fixes) |
| Make the UI look and feel more premium / modern / fluid | Yes — `/elevate` (craft playbook: hierarchy, motion, states, anti-slop) |
| App is slow, heavy, or burning CPU/memory/IO — measure and fix | Yes — `/optimize` (measure → root cause → remeasure) |
| Explicit ask to promote beta→main, bump VERSION, tag, and publish installers | Yes — `/bag-and-tag` (promote ritual; not day-to-day beta PRs) |
| Before promoting beta→main, after big features, or “run a QA walkthrough” | Yes — `/qa-walkthrough` (UI pass + code pass + ranked report) |
| Shipping or changing audio/video playback, sync, codecs, or devices | Yes — `/av-qa-walkthrough` (objective AV pass + ranked report) |
| Agent work in a repo that requires vstack (this one, or a consumer with the [CONSUMING](CONSUMING.md) AGENTS pointer) | **Must** — load `skills/`, start with `viper-mode` |
| Quick factual Q&A, one-liner edits, pure brainstorming | Optional; skip if a full playbook adds noise |

## When not to use

- Do **not** load or follow **pstack** / `poteto-mode` in repos that standardize on vstack.
- Do not treat vstack as a product framework or runtime library. It is agent guidance, not app code.
- Do not put human-facing how-to prose in skill files; it goes in `docs/` (this file). Agent-facing procedure belongs in the skill, at whatever length does the job.
- Skip the full orchestrator for trivial tasks where a short answer already meets the bar.

## Quick start

### In this repo (maintainers and agents)

1. Open the project with Cursor (or another agent that can load skills).
2. Load skills from `skills/`. **Always start with `skills/viper-mode/SKILL.md`.**
3. In Cursor, pick **`/viper-mode`** from the `/` menu so the skill binds, then state your goal. Plain text `/viper-mode` may not attach the skill.
4. Follow the principles and playbook; verify with the commands in [AGENTS.md](../AGENTS.md) before claiming done.
5. Open PRs to **`beta`**, squash-merge when CI is green. Do not promote `beta` → `main` unless explicitly asked.

Optional once: run **`/setup-vstack`** (or follow `skills/setup-vstack`) to install and configure vstack for the current agent (multi-host; Cursor also gets Auto / Composer model defaults). See [CONSUMING.md](CONSUMING.md).

### Install for another project or agent

Prefer plugins/marketplaces. Do **not** `cp -R` skills by hand into `.cursor/skills/`.

```bash
# From a vstack clone — portable project skills (Codex, Muse, Windsurf, OpenCode, …)
./scripts/install_for.sh --host agents --project /path/to/your-app

# Antigravity — use --host antigravity (not cursor); project → .agents/skills
./scripts/install_for.sh --host antigravity --project /path/to/your-app

# Cursor: local plugin (preferred)
./scripts/install_for.sh --host cursor --global

# Claude Code / Grok Build (user skills)
./scripts/install_for.sh --host claude --global
./scripts/install_for.sh --host grok --global
```

Add the short consumer `AGENTS.md` pointer from [CONSUMING.md](CONSUMING.md) so agents keep using vstack instead of pstack. Full matrix: [CONSUMING.md](CONSUMING.md).

**Antigravity check:** after `/setup-vstack` or `install_for.sh --host antigravity`, `viper-mode/SKILL.md` should be under `.agents/skills/`; setup must not create `~/.cursor/rules/vstack-models.mdc`. See [CONSUMING.md → Antigravity](CONSUMING.md#antigravity-google).

### Other agents (`skills` CLI helper)

```bash
npx skills add blackviperxiii-ui/vstack
```

Select every skill when it asks. `viper-mode` opens its sibling skills by relative path, so installing it alone breaks it.

### Projects that do not use GitHub, CI or a task tracker

Nothing to configure. The playbooks name GitHub, pull requests, CI and a `beta` branch as defaults. Say what the project uses in its `AGENTS.md` (forge, review step, integration branch, checks to run, where tasks live), and the agent uses that. Where the project has no such tool, the agent does the step locally or skips it with a one-line note.

## Concrete examples

### Example 1 — Bug fix in this repo

```
/viper-mode Fix token_check false positive when tokens.json is fresh
```

Expected agent behavior: load `viper-mode`, reproduce the failure, find the root cause (not a hiding guard), add or adjust a test, run lint / secret scan / unittest / `token_check.py`, open a PR to `beta`.

### Example 2 — Feature with verification units

```
/viper-mode Add a docs page that explains when to use vstack; link it from README
```

Expected: docs-only change, README link, local checks green, PR → `beta`.

### Example 3 — Consumer repo requiring vstack

Another project’s `AGENTS.md` includes the pointer from [CONSUMING.md](CONSUMING.md), and skills were installed with `install_for.sh` (or a plugin). An agent starting there must load those skills, start with `viper-mode`, and never switch to pstack.

### Example 4 — QA walkthrough before promote

```
/qa-walkthrough Walk the app's beta end-to-end before we promote to main
```

Expected: run the real app (UI pass across screens/flows/states), then code pass (deslop + root-cause debug + opts), one severity-ranked report with evidence. Clear/safe fixes as small PRs to **beta**; decisions listed under Needs decision; redesign ideas stay in the report.

### Example 4b — AV QA before ship

```
/av-qa-walkthrough Verify player beta on reference clips before we promote to main
```

Expected: exercise playback/sync/devices on hardware when available; otherwise tag **not hand-tested on device**. Objective checks with `ffprobe -show_streams`, `ffmpeg` filters such as `ebur128` and `blackdetect`, and frame counts; one severity-ranked report with command output or captures as evidence.

### Example 4c — Keep an app current

```
/updater Check what in this app needs updating and bump what's safe
```

Expected: `python3 skills/updater/scripts/updater.py run --repo .` inventories the repo's support surfaces and checks each against its upstream (crates.io sparse index, npm and PyPI registries, the RustSec advisory database or `cargo audit`, `npm audit`, the Rust and Node release feeds, action tags over `git ls-remote`, Blizzard's version service for `.toc` interface numbers, Mojang's version manifest, provider model lists). It writes `report.md`, `findings.json` and `inventory.json` to `~/.cache/vstack-updater/<repo>`, never into the repo.

Each finding has an action:

| Action | Meaning |
|--------|---------|
| `auto` | Safe and mechanical. `updater.py bump --area cargo\|npm\|pypi\|wow`, run the repo's checks, one PR per area. |
| `ticket` | Needs a person or a migration: majors, unsound or unmaintained crates, fixes that need a major. |
| `manual` | Verify first, for example model ids missing from the provider's list. |
| `watch` | Nothing to do now: API hosts, launchers, mod sources, newest models. |
| `guarded` | Anti-cheat and safety lists. Never edited by an update. |

When a source is blocked from the shell, the report's "Unchecked sources" names a file. Fetch the URL with any other tool, save the raw body under `<out>/fetched/<file>` and rerun; `--offline` uses only saved files. Model lists use the provider's own `/models` endpoint when `XAI_API_KEY`, `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set, and OpenRouter's public list otherwise. `--wow-ptr` adds test realms; `--probe-mods` pings mod source APIs.

### Example 5 — Skip the full stack

User asks: “What does `UPSTREAM.json` map?” A direct read of the file is enough. No need to force a multi-step playbook unless the user asks for a deeper audit.

## Skills at a glance

| Skill | Role |
|-------|------|
| `viper-mode` | Main router — playbooks, principles, subagents, evidence |
| `setup-vstack` | Multi-host install + always-on pointer; Cursor-only model rule |
| `in-your-own-words` | Restate goals before substantial work |
| `follow-through` | Task ledger, check-ins, stall detection; proven done |
| `principle-fix-root-causes` | Reproduce → root cause → fix at source |
| `land-it` | Whole-app product-feel dive; miss-the-mark UX/QoL/code; ranked low-effort fixes |
| `elevate` | Raise UI craft: hierarchy, type, color, space, motion, states, anti-slop |
| `optimize` | App performance: measure real artifact, fix root causes, remeasure |
| `bag-and-tag` | Promote beta→main, VERSION/CHANGELOG bump, tag, release artifacts, verify installers |
| `qa-walkthrough` | UI + code QA; ranked report; safe fixes → beta PRs |
| `av-qa-walkthrough` | AV playback/sync/quality/devices; ffprobe/ffmpeg evidence; ranked report |
| `updater` | Find what needs updating (deps, advisories, toolchains, CI, addons, models, APIs); safe bumps as PRs, the rest as tickets in the project's own tracker |
| `stageshow` | Faux product UI stills, cursor demos, bento grids (React); reads `GUIDE.md`, copies a gold example, films and fixes. Vendored, MIT |
| `extract-taste` | Study a visual reference and rebuild its design language on a canvas. Reads `GUIDE.md`, measures with `measure.mjs`, builds in `canvas/`. Vendored, MIT |
| `modern-web-guidance` | Google Chrome's modern HTML/CSS/JS guides for web frontend work; search `INDEX.md`, read the guide, apply its fallbacks. Offline, no `npx`. Vendored, Apache-2.0 |
| `chrome-extensions` | Google Chrome's Manifest V3 build and Web Store publishing guide. Vendored, Apache-2.0 |
| `database-architect` | Database schemas and migrations: constraints, tenant isolation (RLS), online migrations, tested on a scratch database. PostgreSQL default, SQLite notes. Vendored, MIT |
| `how` / `why` / `architect` | Understand and design before nontrivial edits |

## Related

- [CONSUMING.md](CONSUMING.md) — Works-with matrix and install commands
- [AGENTS.md](../AGENTS.md) — branch / PR / CI / verification rules for this repo
- [README.md](../README.md) — install overview and upstream sync policy
