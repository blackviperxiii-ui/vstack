# Installing vstack for coding agents

vstack is a skill pack (`skills/`, always-apply rules, `AGENTS.md` / `CLAUDE.md`). Prefer a **plugin or marketplace** when the host has one. Otherwise install skills into the host’s **documented** skill directory (portable default: `.agents/skills/`). **Do not hand-copy playbooks into other repos** and do not invent plugin manifests. Agents can also run **`/setup-vstack`**, which detects the host and follows this matrix (Cursor-only model rule; never another host’s paths).

## Four steps on any agent

1. **Install the whole pack** with the command for your agent in [Works with](#works-with). Never install single skills: `viper-mode` opens its sibling skills by relative path.
2. **Add the pointer** from [Consumer AGENTS.md pointer](#consumer-agentsmd-pointer) to the project's `AGENTS.md`, so every agent that opens the project loads vstack.
3. **Check the install.** The check changes nothing and names each thing that is missing:

   ```bash
   bash /path/to/your-app/.agents/skills/setup-vstack/scripts/check_install.sh --project /path/to/your-app
   ```

   Use the folder your agent reads (`.claude/skills`, `.grok/skills`, `~/.agents/skills` and so on). Drop `--project` for a user-home install.
4. **Start a new session** and begin a task with `/viper-mode` (Codex: `$viper-mode`; Claude Code plugin: `/vstack:viper-mode`). On an agent with no command menu, tell it to read `viper-mode/SKILL.md` in that folder.

vstack needs no particular forge, CI service or task tracker. The playbooks name GitHub, pull requests, CI and a `beta` branch as defaults. A project on another forge, with no CI, or with no tracker keeps its own tools, and `viper-mode` tells the agent how under "The project's own tools".

From a clone of this repo, project-local install (idempotent links by default):

```bash
./scripts/install_for.sh --host agents --project /path/to/your-app
# or: --mode copy
```

From a release (user-home targets only):

```bash
curl -fsSL https://raw.githubusercontent.com/blackviperxiii-ui/vstack/main/install.sh | bash
curl -fsSL .../install.sh | bash -s -- --target claude
curl -fsSL .../install.sh | bash -s -- --target agents
curl -fsSL .../install.sh | bash -s -- --target grok
curl -fsSL .../install.sh | bash -s -- --target antigravity
```

With no clone, the same installer puts the skills in one project: `--target dir --dir /path/to/your-app/.agents/skills`.

## Works with

| Platform | Status | Install |
|----------|--------|---------|
| **Cursor** | First-class plugin | Local plugin or team/public marketplace (below). Fallback: `install_for.sh --host cursor --project …` → `.agents/skills/`. |
| **Claude Code** | First-class plugin | Marketplace (below) or `install.sh --target claude` / `install_for.sh --host claude`. |
| **Codex** | First-class (`.agents/skills`) | `install_for.sh --host codex --project …`, `install.sh --target agents`, or `npx skills add blackviperxiii-ui/vstack` with every skill selected |
| **Antigravity** | First-class (`.agents/skills`; global `~/.gemini/config/skills`) | `install_for.sh --host antigravity --project …` or `--global`; `install.sh --target antigravity` |
| **Muse Code** | First-class (`.agents/skills`) | `install_for.sh --host muse --project …` (trust the workspace so project skills load) |
| **Windsurf / Cascade** | First-class via `.agents/skills` | `install_for.sh --host windsurf --project …` |
| **OpenCode** | First-class via `.agents/skills` | `install_for.sh --host opencode --project …` |
| **Grok Build** | First-class (`.grok/skills`) | `install_for.sh --host grok --project …` or `install.sh --target grok` |
| **Aider** | Documented-generic | `aider --read AGENTS.md` (or conventions that point at it). No SKILL.md loader — deferred. |
| **Continue** | Documented-generic | Rely on consumer `AGENTS.md`. No confirmed SKILL.md host path — deferred. |
| **Any AGENTS.md reader** | First-class path | Install skills (`.agents/skills` or clone `skills/`) + consumer pointer below. |

## Cursor

### Local (one computer)

```bash
git clone https://github.com/blackviperxiii-ui/vstack ~/vstack
mkdir -p ~/.cursor/plugins/local
ln -sfn ~/vstack ~/.cursor/plugins/local/vstack
# or: ~/vstack/scripts/install_for.sh --host cursor --global
```

Reload Cursor. Update with `git -C ~/vstack pull`.

Or from a tagged release: `curl -fsSL https://raw.githubusercontent.com/blackviperxiii-ui/vstack/main/install.sh | bash`.

### Cloud Agents and Projects

Cloud Agents / Projects install team plugins at **agent start**. A personal local plugin (`~/.cursor/plugins/local`) or Sync Skills does **not** reach them. Do not confuse this with MCP server setup.

**Preferred (works for Projects): Import from Repo**

1. Cursor Dashboard → **Plugins & MCPs** → Team Marketplaces → **Add Marketplace** → **Import from Repo** → `https://github.com/blackviperxiii-ui/vstack` (not “Add plugin by URL” alone, and not MCP).
2. Set **vstack** to **Required**.
3. Turn on **Auto Refresh** (needs the Cursor GitHub App on this repo). After a release, click **Refresh** once if Auto Refresh lags.
4. Start a **new** Project / Cloud Agent (running agents keep the plugin versions they started with).

This repo ships both a Cursor Plugin (`.cursor-plugin/plugin.json`) and a root Agent Plugins `plugin.json` so Cursor-hosted packaging and GitHub import can resolve skills.

**Cursor-hosted / marketplace-listed path**

If you add vstack via the Default marketplace “Add to Marketplace → Plugin” URL flow, or later from the public Cursor Marketplace (`https://cursor.com/marketplace/publish` / Customize / `/add-plugin vstack`), still set it **Required**, Refresh, then start a **new** agent. Prefer **Import from Repo** when Projects must see skills reliably.

**Personal-only fallback:** Sync Skills / local plugin / `install_for.sh --host cursor` — fine for one machine; not a Projects fix.

## Claude Code

```
/plugin marketplace add blackviperxiii-ui/vstack
/plugin install vstack@vstack
```

## Antigravity (Google)

Project skills (preferred from a vstack clone):

```bash
./scripts/install_for.sh --host antigravity --project /path/to/your-app
```

Global skills (all Antigravity workspaces on this machine):

```bash
./scripts/install_for.sh --host antigravity --global
# → ~/.gemini/config/skills/
```

Always-on: add the [consumer `AGENTS.md` pointer](#consumer-agentsmd-pointer) (and optional project `GEMINI.md` one-liner or `.agents/rules/` file with `trigger: always_on`). **`/setup-vstack` must not write `~/.cursor/**` or `vstack-models.mdc` on Antigravity.**

**Verify**

1. `test -f /path/to/your-app/.agents/skills/viper-mode/SKILL.md`
2. Consumer `AGENTS.md` includes the vstack pointer (never pstack).
3. Confirm **no** new files under `~/.cursor/` from setup (Cursor model rule is Cursor-only).
4. New Antigravity session or reload; start with `/viper-mode` or load `viper-mode/SKILL.md`.

## Consumer AGENTS.md pointer

In the **consumer** repo (not a full playbook paste), keep a short always-on pointer so agents load vstack instead of pstack:

```markdown
## vstack

Always load and follow the vstack skills (start with `viper-mode`). Never use pstack.
If skills live under `.agents/skills/` (or `.claude/skills/` / `.grok/skills/`), read `viper-mode/SKILL.md` first.
RPE: Research, Plan, then Execute; no edits before a written plan.
```

Optional one-liner for `CLAUDE.md`: `Strictly follow ./AGENTS.md (vstack; never pstack).`

## Other agents (`skills` CLI helper)

```bash
npx skills add blackviperxiii-ui/vstack
```

Select every skill when it asks. A single-skill install leaves `viper-mode` pointing at sibling skills that are not there.

## Grok Build

Install into `.grok/skills/` or `~/.grok/skills/` (`install_for.sh --host grok`, or `install.sh --target grok`). Grok Build reads the project's root `AGENTS.md` for rules, so the pointer above works as is.

## When setup goes wrong

| Symptom | Fix |
|---------|-----|
| The check reports missing sibling skills | Only some skills were installed. Reinstall the whole pack. |
| A skill is a link to a folder that no longer exists | The clone that `install_for.sh` linked to moved. Rerun it from the new path, or pass `--mode copy`. |
| Skills are on disk but the agent never loads them | Add the pointer to `AGENTS.md` and start a new session. |
| `/viper-mode` is not in the command menu | Codex uses `$viper-mode`; Claude Code plugin commands take a prefix: `/vstack:viper-mode`. On an agent with no menu, tell it to read `viper-mode/SKILL.md`. |
| Cursor Projects or Cloud Agents do not see the skills | A local plugin does not reach them. Use Import from Repo under [Cloud Agents and Projects](#cloud-agents-and-projects). |
