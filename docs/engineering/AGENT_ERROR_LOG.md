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
