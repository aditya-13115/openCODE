# Agent Error Log

No errors recorded yet. The first task (2026-10-26, Claude Code config mirror) encountered none. Next ID: ERR-001.

## [2026-11-13] ERR-001: Could not run the skills CLI to install humanizer

- **Context:** Installing `blader/humanizer` into `.agents/skills/`. Command: `npx --yes skills --help` and `npx --yes skills add blader/humanizer --list`.
- **Expected:** The CLI lists the skill, so it can be installed and recorded in `skills-lock.json`, as the README documents.
- **Observed:** The agent's permission classifier denied the command before it ran, because it would download and execute an npm package.
- **Classification:** ENVIRONMENT
- **Root cause:** Agent permission policy. The repository and the CLI were not at fault.
- **Resolution:** Copied `SKILL.md`, `LICENSE` and `agents/openai.yaml` by hand from a clone at commit `b48c832`. `skills-lock.json` was not edited, because its `computedHash` is a folder hash from the CLI and cannot be reproduced by hand. Next action for the user: run `npx skills add blader/humanizer` from the workspace root to register it.
- **Verification:** The copied `SKILL.md` matches the clone (SHA256 equal). The lock entry is still missing.
- **Status:** MITIGATED
- **Update [2026-11-13]:** The user ran `npx skills add blader/humanizer` (skills@1.8.1). `skills-lock.json` now has a `humanizer` entry. Side effects: the lock moved from version 1 to 2 and every `computedHash` was recalculated, with no tracked `.agents` file changing; `agent-browser` now has an empty `computedHash` (cause not confirmed); the CLI copied the full upstream repo into `.agents/skills/humanizer`; and it created a project symlink, `.claude/skills/humanizer`. Status: RESOLVED for the lock entry. The empty `agent-browser` hash is OPEN.
- **Update [2026-11-13]:** After the user asked for it directly, the agent ran `npx skills@1.8.1` without being blocked, and used it to register the caveman skills. The agent-run block is RESOLVED. The empty `agent-browser` hash is still OPEN.

## [2026-11-15] ERR-002: generate-skills-doc.py syntax error after adding a source note

- **Context:** Adding the elayadesign note to `generate-skills-doc.py`, then `py -3 -I generate-skills-doc.py .`
- **Expected:** Script regenerates `docs/SKILLS.md`.
- **Observed:** `SyntaxError: unterminated string literal` (line 85).
- **Classification:** INTRODUCED
- **Root cause:** The note was inserted as a single-quoted Python string and its apostrophes were not escaped.
- **Resolution:** Rewrote that entry as a double-quoted string.
- **Verification:** Rerun — PASS, 211 skills.
- **Status:** RESOLVED

## [2026-11-15] ERR-003: Junction command targeted ~/.claude/skills itself

- **Context:** Creating Figma skill junctions via `powershell -Command` from Git Bash.
- **Expected:** Three junctions under `~/.claude/skills/`.
- **Observed:** `Directory C:\Users\adity\.claude\skills\ cannot be removed because it is not empty`; `Test-Path` False.
- **Classification:** INTRODUCED
- **Root cause:** Bash-to-PowerShell escaping dropped `$n`, so the path resolved to the skills folder. New-Item refused; nothing was changed (205 entries before the retry).
- **Resolution:** Reran with the PowerShell tool, with a Test-Path guard.
- **Verification:** 3 junctions resolve to SKILL.md; folder count 205 → 208.
- **Status:** RESOLVED

## [2026-11-26] ERR-004: Full clone of viettranx/3dviz-pro-max failed to check out on Windows

- **Context:** Inspecting the repo before install: `git clone --depth 1 https://github.com/viettranx/3dviz-pro-max` in the session scratchpad.
- **Expected:** A working tree containing `skills/3dviz-pro-max/`.
- **Observed:** The clone left most files staged as deleted and no `skills/` folder; the error was hidden by `| tail -1`. Removing the folder then failed with "Device or resource busy" because the shell's working directory was inside it.
- **Classification:** ENVIRONMENT
- **Root cause:** Not confirmed. Most likely Windows path-length limits in the repo's large `evidence/` and `examples/` trees (98 MB); the `skills/` paths themselves are at most 106 characters.
- **Resolution:** Re-cloned into a new folder with `core.longpaths=true`, `--filter=blob:none --sparse` and `sparse-checkout set skills`. The install itself used `npx skills add`, which succeeded.
- **Verification:** Sparse clone has `skills/3dviz-pro-max/SKILL.md`; `diff -rq` against the installed copy shows no differences.
- **Status:** RESOLVED

## [2026-11-28] ERR-005: Openverse `category=sound_effect` returns no results

- **Context:** Probing `https://api.openverse.org/v1/audio/?q=whoosh&license=cc0,by&category=sound_effect` before writing `video-sound-design/scripts/openverse_fetch.py`.
- **Expected:** Sound-effect results.
- **Observed:** HTTP 200, `result_count: 0`. Without `category`, the same query returns 240 (all Freesound, `category: null`). `category=music` is empty too.
- **Classification:** EXTERNAL-SERVICE
- **Root cause:** The `category` field is null on the indexed audio records, so filtering on it matches nothing (from the responses; not confirmed upstream).
- **Resolution:** The fetcher searches by words only; the skill documents the quirk.
- **Verification:** The dry run and 2 download rounds found 166 candidates across 34 queries.
- **Status:** MITIGATED

## [2026-11-28] ERR-006: `claude mcp add` rejected the server name after `-e`

- **Context:** `claude mcp add --scope user -e EARSHOT_THREADS=3 earshot -- earshot mcp`.
- **Expected:** The server is added.
- **Observed:** `Invalid environment variable format: earshot` (the variadic `-e` consumed the name).
- **Classification:** INTRODUCED (wrong argument order in my command)
- **Root cause:** `-e` takes several values, so the name must come before it.
- **Resolution:** `claude mcp add --scope user earshot -e EARSHOT_THREADS=3 -- earshot mcp`; `setup-claude-code.ps1` uses the same order.
- **Verification:** `claude mcp get earshot` shows Connected, stdio, `EARSHOT_THREADS=3`.
- **Status:** RESOLVED

## [2026-11-28] ERR-007: `opencode mcp list` says "No MCP servers configured"

- **Context:** Verifying the new `earshot` entry in `~/.config/opencode/opencode.jsonc` with OpenCode v2.2.6.
- **Expected:** The configured servers listed.
- **Observed:** "No MCP servers configured", for all seven servers, including the six that were there before this task. `opencode debug config` resolves all seven from `opencode.jsonc` (`skill-issue, context7, figma, chrome-devtools, earshot, huggingface, stitch`). A separate `C:\Users\adity\opencode.json` defines `skill-issue` as well.
- **Classification:** PRE-EXISTING
- **Root cause:** Not confirmed. Possibly `mcp list` in v2 reports only a running server's connections, or reads a different scope.
- **Resolution:** None applied (outside this task). Check in an OpenCode session that the `earshot` tools appear.
- **Verification:** Only the config resolution was observed; an OpenCode session using the earshot tools was not.
- **Status:** OPEN

## [2026-12-02] ERR-008: OpenCode 2.x silently dropped 3 primary agents and 7 subagents

- **Context:** `opencode debug agents` (v2.2.6) while making OpenCode ask before changes like Claude Code.
- **Expected:** every agent in `~/.config/opencode/agents` loads (openagent, opencoder, codebase-agent, `subagents/code/*`, `subagents/core/*`).
- **Observed:** 15 agents listed; those 10 missing. The log only warned "ignored unsupported agent fields ... temperature, tools" for the three primaries.
- **Classification:** PRE-EXISTING
- **Root cause:** a file with a `permissions:` key is read as V2, which needs a list of action/resource/effect rules; the OpenAgents files use the V1 map style under that key, so they fail to decode and are skipped. Separately, a V1 `tools: edit: true` (system-builder) is translated into an agent-level `edit * allow`, which beats a global ask.
- **Resolution:** `convert-agents-v2.ps1` (new) writes a V2 list: false tools -> deny, old shell/edit maps -> rules (catch-all first), agent "allow" for shell/edit -> "ask"; `tools:`/`temperature:` kept for setup-claude-code.ps1. Applied to the installed copies (backup `~/.config/opencode/backups/agents-v2-20261202-144411`) and called by `setup-opencode.ps1` after copying.
- **Verification:** `opencode debug agents` lists 25 agents; a second converter run changes 0 files; agent bodies byte-identical, CRLF kept.
- **Status:** RESOLVED

## [2026-12-02] ERR-009: Global ask rules loosened built-in agents' own limits (caught before use)

- **Context:** first version of the global `permissions` policy in `opencode.jsonc`, checked with `opencode debug agents` and a port of OpenCode's `match()` with last-match-wins.
- **Expected:** built-in limits unchanged (plan edits only its plan files; explore never edits or uses acting MCP tools; title/summary use no tools).
- **Observed:** plan `edit src/app.py` = ask (was deny); explore edit = ask and Figma = ask (were deny). My first override then set `compaction` to deny-all, which it never was.
- **Classification:** INTRODUCED
- **Root cause:** OpenCode orders rules base -> built-in agent defaults -> global config -> agent config (seen in the debug output), so a global rule overrides a built-in agent's default.
- **Resolution:** `agents.explore/plan/title/summary.permissions` restate their limits; compaction left on the global policy.
- **Verification:** matrix of 16 cases x 10 agents: built-in agents only got stricter (allow -> ask); title/summary unchanged; plan dir edit still allowed.
- **Status:** RESOLVED
