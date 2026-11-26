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
