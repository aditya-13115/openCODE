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

## [2026-12-09] ERR-010: slop_scan.py first draft gave false positives and blocked safe deletes

- **Context:** new `.agents/skills/ai-slop-guard/scripts/slop_scan.py`, tested on a fixture repo, a command list and 295 real files in this repository.
- **Expected:** BLOCK only true instances; allow in-workspace deletes such as `rm -rf node_modules`.
- **Observed:** the `as any` rule matched English prose ("as soon as any mesh"); the Dockerfile `FROM` rule matched JS `from '...'` (case-insensitive); the `TRUNCATE` rule matched "truncate with an ellipsis"; the invisible-Unicode rule matched ZWJ in emoji (also needed in Devanagari) and a leading BOM; every `rm -rf` was blocked, and the drive-root pattern matched any absolute Windows path. The diff parser also carried the previous file's path into the `--- ` line.
- **Classification:** INTRODUCED
- **Root cause:** regexes written without code-context anchors, plus a delete check that matched text instead of looking at each target.
- **Resolution:** code-context lookaheads for `any`; case-sensitive `FROM`/`TRUNCATE` (`TRUNCATE TABLE` stays case-insensitive); ZWJ/ZWNJ/LRM/RLM excluded and a leading BOM stripped; per-token delete-target check (home, root, drive, glob, `..`, unquoted variable, or outside cwd = BLOCK; other recursive deletes = WARN); diff parser resets on `diff --git`; scoped `# noqa: X` downgraded to WARN.
- **Verification:** fixture repo: all planted patterns caught; `--cmd` 17/17 block and 8/8 allow; real files: remaining BLOCKs are all true instances; SQL/Unicode spot tests pass.
- **Status:** RESOLVED

## [2026-12-09] ERR-011: Command checker was unfit for a global hook (found in review before it was turned on)

- **Context:** `slop_scan.py` `check_cmd` and `--hook`, reviewed before adding the hook to `~/.claude/settings.json`.
- **Expected:**
  - Dangerous commands are blocked, and the agent then stops cleanly.
  - Searching for or quoting dangerous text, deleting in the temp folder and ordinary project deletes are allowed.
  - Deleting dot-folders in the home folder is blocked.
- **Observed:**
  - The message told the agent to get the user's approval, but the hook blocks the same command again after approval, so the agent would loop.
  - The rules ran over the whole command line, so `grep -rn "git reset --hard" .` and commit messages that mentioned it were blocked.
  - A delete in the scratch or temp folder counted as outside the working folder.
  - With the session's working folder set to the home folder, `rm -rf .ssh` and `rm -rf Documents` counted as inside the workspace and were allowed.
  - A later live test also listed a PowerShell `}` as a delete target.
- **Classification:** INTRODUCED
- **Root cause:**
  - The command was matched as one flat string, with no idea of segments, text-only commands, `cd` or temp folders.
  - The home folder was treated as a project folder.
  - The message was written for the `--cmd` mode, where approval can work, not for a hook, where it can't.
- **Resolution:**
  - Commands are split into segments.
  - Text-only verbs are skipped unless piped into an interpreter or containing `$(`.
  - `cd` is followed.
  - Deletes inside the temp folder are allowed.
  - Blocked: `.git`/`.ssh`/`.gnupg`/`.aws`/`.azure`/`.kube`/`.claude`/`.config`/`.env` targets, and recursive deletes when the working folder is home, its parent or a drive root.
  - Bare `{}()` tokens are ignored.
  - New hook message: do not retry or reword; use an in-project literal path or a safe alternative; otherwise hand the command to the user.
- **Verification:**
  - Corpus of 43 block, 31 allow and 7 hook cases — all pass.
  - The live Bash and PowerShell blocks in this session show the new message.
- **Status:** RESOLVED

## [2026-12-09] ERR-012: OpenCode plugin would have judged deletes against the wrong folder (caught by a probe)

- **Context:** first version of `.agents/skills/ai-slop-guard/opencode/ai-slop-guard.js`, checked with a probe plugin in `~/.config/opencode/plugins/` during `opencode debug agents`.
- **Expected:** the plugin passes the project folder to `slop_scan.py --hook`.
- **Observed:** the 2.2.6 setup context has no `directory`. The project folder is in `ctx.location.directory`, `ctx.worktree` is an object of functions, and the process folder is `C:\Users\<user>`. The draft used `ctx.directory ?? ctx.project?.directory ?? ctx.worktree`, then `process.cwd()`.
  - With the worktree object, Python would have crashed on the path, and fail-closed would have blocked every shell command.
  - With `process.cwd()`, every project would have been treated as the home folder, so `rm -rf node_modules` would have been blocked.
- **Classification:** INTRODUCED
- **Root cause:** I wrote against the 2.2.7 docs without the real context shape.
- **Resolution:** the plugin uses only string paths, `ctx.location.directory` first, and resolves a relative `workdir` against it. A test case covers the object-only context.
- **Verification:** the plugin unit test (10 cases × 2 APIs, object context, relative workdir, fail-closed) passes, and OpenCode starts with the fixed plugin.
- **Status:** RESOLVED

## [2026-12-09] ERR-013: `iex "Remove-Item … C:\"` was allowed

- **Context:** `slop_scan.py` command check, extended corpus.
- **Expected:** BLOCK, because a drive root is a delete target.
- **Observed:** allowed. The bash-style tokenizer read `\"` as an escaped quote, so the string never closed, and `"Remove-Item` kept its quote and wasn't seen as a delete verb.
- **Classification:** INTRODUCED
- **Root cause:** PowerShell has no backslash escape, but the tokenizer assumes bash quoting.
- **Resolution:** `_unquote` strips a quote that the tokenizer left unpaired.
- **Verification:** corpus 73/51/9 — all pass.
- **Status:** RESOLVED

## [2026-12-09] ERR-014: `opencode debug agents` failed with "Location plugins did not finish activating"

- **Context:** the first two starts after creating `~/.config/opencode/plugins/`: once with the plugin, once with the folder empty.
- **Expected:** OpenCode starts and lists agents.
- **Observed:** `ServiceUnavailableError: Location plugins did not finish activating`, exit 1.
- **Classification:** ENVIRONMENT
- **Root cause:** not confirmed. Every later start passed: without the folder, with it empty, with the plugin, with the probe, and with the fixed plugin, from home and from the repo. It looks like a one-time slow activation of a new plugins folder.
- **Resolution:** none needed so far. If it comes back, start OpenCode again, and run `opencode debug agents --print-logs --log-level debug` for the cause.
- **Verification:** 5 later starts, exit 0.
- **Status:** OPEN (not reproduced)

## [2026-12-09] ERR-015: No model available for a live OpenCode test of the plugin

- **Context:** `opencode run --format json` asking the agent to run a harmless guarded command (`rmdir ../ai-slop-guard-no-such-dir`).
- **Expected:** the shell tool call is denied with the guard's message.
- **Observed:**
  - `opencode/muse-spark-1.2-contributor-free`: `provider.no-route` (model unavailable).
  - `huggingface/zai-org/GLM-4.7-Flash`: HTTP 402, "Purchase pre-paid credits to continue using Inference Providers".
- **Classification:** EXTERNAL-SERVICE
- **Root cause:** the free model was withdrawn, and the Hugging Face account has no inference credits.
- **Resolution:** not attempted with other paid providers. The user can run the README "Test the guard" step in OpenCode once a model is available.
- **Verification:** blocked. Covered instead by the probe (2.2.6 calls `setup`, `ctx.tool.hook` registers) and the plugin unit test.
- **Status:** OPEN

## [2026-12-25] ERR-016: Setup stopped under Windows PowerShell 5.1, so a new computer got no MCP servers

- **Context:** `setup-claude-code.ps1`, first run of `start-from-zero.ps1` in an empty test account with `powershell.exe`.
- **Expected:** each MCP server is looked up, and added when missing.
- **Observed:** the script ended at `claude mcp get <name> *> $null`, exit 1 after 18 s. No server was added.
- **Classification:** PRE-EXISTING
- **Root cause:** in Windows PowerShell 5.1, redirecting a program's error output with `$ErrorActionPreference = 'Stop'` turns its first error line into a stopping error. PowerShell 7 doesn't do this, so it never showed here.
- **Resolution:** a `Test-McpServer` helper that looks up the server without the stop setting; `claude plugin list` no longer redirects errors.
- **Verification:** the same empty account with `powershell.exe`: exit 0, 47 checks ok. A new empty account with `pwsh`: exit 0, 50 checks ok.
- **Status:** RESOLVED

## [2026-12-25] ERR-017: Parts of the setup existed only on this computer

- **Context:** comparing the live setup with what the scripts install on a new one.
- **Expected:** the repository can rebuild everything except sign-ins, keys and private files.
- **Observed:** the global `AGENTS.md`, the Claude Code safety hook, the Vercel plugin and the no-AI-credit setting were added by hand and by no script. The source folders were cloned at whatever version was newest.
- **Classification:** PRE-EXISTING
- **Root cause:** added over time without updating the scripts.
- **Resolution:** `setup-opencode.ps1` and `setup-claude-code.ps1` add them when missing, and clone the four sources at the versions in use. `start-from-zero.ps1` installs the programs and checks the result.
- **Verification:** the two empty-account runs of ERR-016.
- **Status:** RESOLVED

## [2026-12-25] ERR-018: Three source folders have no Git history on this computer

- **Context:** `addyosmani-agent-skills`, `anthropic-skills`, `openagents-repo`.
- **Expected:** `git -C <folder> pull` updates that folder, as the README said.
- **Observed:** the folders have no `.git`, so the command would act on this repository instead.
- **Classification:** ENVIRONMENT
- **Root cause:** not confirmed.
- **Resolution:** the README warns about it, and `start-from-zero.ps1 -Check` lists such folders. The folders here were left as they are. Their files match the versions the setup now uses.
- **Verification:** `-Check` lists the three. In a new account all four have their history.
- **Status:** OPEN (works; can't be updated with `git pull` until cloned again)

## [2026-12-25] ERR-019: The skills installer reordered the whole lock file

- **Context:** `npx skills add EL4CTEO/blender-skills`.
- **Expected:** 12 new entries in `skills-lock.json`.
- **Observed:** every entry was rewritten with its keys in another order (about 1,200 changed lines). No value changed.
- **Classification:** EXTERNAL-SERVICE
- **Root cause:** a newer version of the installer writes its keys in another order.
- **Resolution:** the original order was put back with the 12 entries added.
- **Verification:** 84 lines added, 0 removed; the content equals the installer's.
- **Status:** RESOLVED

## [2026-12-25] ERR-020: Claude Code showed most skills without their description

- **Context:** the list of skills a new Claude Code session gets.
- **Expected:** every skill with its description, so the agent can pick one by itself.
- **Observed:** debug log: "Skill listing over budget: 382 skills, 146480 chars > 30000 budget". About 325 skills showed only a name, new ones included.
- **Classification:** ENVIRONMENT
- **Root cause:** the list may use 1% of the model's context by default (`skillListingBudgetFraction` 0.01).
- **Resolution:** set to `0.08` in `~/.claude/settings.json` (backup in `~/.claude/backups`), in `setup-claude-code.ps1` when missing, and in the checklist of `start-from-zero.ps1`. Cost: about 30,000 tokens more in every new chat.
- **Verification:** a fresh session on the live settings has no warning and picked a fitting skill for 10 of 10 plain requests. The whole list also fits on Sonnet and Haiku.
- **Status:** RESOLVED

**ERR-020, later the same day:** the user preferred fewer tokens over seeing every description, so the limit is back to its default (live settings, setup script and checklist). Instead, a `SessionStart` hook has Claude ask once whether to go through all skills; after a yes, `pick-skills` lets a Haiku subagent read them. Status: RESOLVED this way.

## [2026-12-25] ERR-021: a `design-system` test fails when the repo and the temp folder are on different drives

- **Context:** the updated `design-system` skill, `scripts/tests/test_generate_slide_tokens_link.py`.
- **Expected:** all tests pass.
- **Observed:** `test_link_resolves_from_a_custom_output_folder` fails: the page links to `file:///D:/…/design-tokens.css`, and the test reads that path as `D:CODIN PLAYGROUND/…`.
- **Classification:** ENVIRONMENT
- **Root cause:** there is no relative path between C: (temp folder) and D: (repo), so the script writes a full `file:///` link. The link is right; the test doesn't handle that form on Windows.
- **Resolution:** none here, because the file belongs to the author. The skill itself isn't affected.
- **Verification:** the same test passes in the author's copy on C:, where both folders share a drive.
- **Status:** OPEN (in the author's test only)

## [2026-12-26] ERR-022: brand-kit found no browser on Windows

- **Context:** `brand-kit/scripts/render.mjs` and `capture.mjs` from mchine-ltda/claude-brand-kit.
- **Expected:** the scripts find an installed browser.
- **Observed:** their lists hold only macOS and Linux paths, so on this computer they would stop with "No Chrome found" unless `CHROME_PATH` is set.
- **Classification:** ENVIRONMENT
- **Root cause:** the pack was written for macOS and Linux.
- **Resolution:** Edge's fixed path added to both lists, as a patch in `skill-packs.json`, so an update keeps it.
- **Verification:** the sample moodboard was rendered to JPG and PDF with Edge and looked at.
- **Status:** RESOLVED

## [2026-12-26] ERR-023: skills taken out of their plugins point at files that aren't there

- **Context:** claude-skills nests its skills in plugins; OpenCode and Claude Code read one flat folder here.
- **Expected:** a skill finds its neighbours, scripts and references.
- **Observed:** paths such as `${CLAUDE_PLUGIN_ROOT}/vendor/...`, `../../references/...` and `python3 markdown-html/skills/...` lead nowhere after a plain copy, without any warning. Two headers of ai-marketing-bench had an unquoted colon, which a strict YAML reader rejects.
- **Classification:** ENVIRONMENT
- **Root cause:** the packs are made to be installed as plugins.
- **Resolution:** `import-skill-packs.py` resolves each path in the author's repository and writes where that file is now; it also quotes such headers.
- **Verification:** no path broken by the move; 965 of 966 script commands end the same as in the author's layout.
- **Status:** RESOLVED

## [2026-12-26] ERR-024: OpenCode sends the description of every skill to the model

- **Context:** OpenCode 2.2.6 with 772 skills. Its documentation says that it lists the ID, name and description of every permitted skill at each model step.
- **Expected:** a small skill list, as in Claude Code, which shortens it.
- **Observed:** names and descriptions are 233,564 characters, roughly 58,000 tokens; the 423 new skills are 107,880 of them, roughly 27,000 tokens (estimates at 4 characters a token).
- **Classification:** EXTERNAL-SERVICE
- **Root cause:** OpenCode's list has no length limit; the number of skills more than doubled.
- **Resolution:** none yet. A `deny` permission for a skill name or pattern hides it in OpenCode only. Which groups to hide is the user's choice.
- **Verification:** sizes measured from `opencode api GET /api/skill`; the real token use of a session was not measured.
- **Status:** OPEN

**ERR-024, later the same day:** measured in a real request, the list was larger than estimated: 303,094 characters, about 76,000 tokens at 4 characters a token. Fixed by the `pick-skills` plugin for OpenCode, which sends the names (14,209 characters) and lets a helper read the descriptions after a yes. Nothing had to be hidden. Status: RESOLVED.

## [2026-12-26] ERR-025: OpenCode's selected Hugging Face model answers 402

- **Context:** `opencode run` without `--model`; OpenCode picked `huggingface/tencent/Hy4.1-flash`.
- **Expected:** an answer.
- **Observed:** `provider.quota`, status 402: the Hugging Face account has no Inference Providers credits.
- **Classification:** EXTERNAL-SERVICE
- **Root cause:** no credits on that account; not related to the skills.
- **Resolution:** none here. Choose one of OpenCode's free models, or add credits at Hugging Face.
- **Verification:** the same request works with two free models.
- **Status:** OPEN (the user's choice)

## [2026-12-26] ERR-026: Windows launcher of `impeccable` written with the wrong line ends

- **Context:** copying the new `impeccable/scripts/impeccable.cmd` from the author's Git data.
- **Expected:** CRLF line ends, as the author's `.gitattributes` asks for.
- **Observed:** the copy had LF only. The author notes that `cmd.exe` then breaks on `call :label` and `goto`.
- **Classification:** INTRODUCED
- **Root cause:** Git stores the file with LF and adds CRLF on checkout; the files were read from Git's data without a checkout.
- **Resolution:** the file saved with CRLF. It is the only `.cmd`, `.bat` or `.ps1` among the copied files.
- **Verification:** `file` shows CRLF, and Git's hash of the file equals the author's. The launcher was not run.
- **Status:** RESOLVED

## [2026-12-26] ERR-027: `skill_validator.py` stops with a character error on Windows

- **Context:** checking the new `production-ready` skill with `skill-tester/scripts/skill_validator.py`, its output sent to a file.
- **Expected:** a validation report.
- **Observed:** `'charmap' codec can't encode character '\u2713'`, exit 1, no report.
- **Classification:** ENVIRONMENT
- **Root cause:** Python on Windows writes to a file in the old Windows character set, which has no tick mark. `-I` also ignores `PYTHONUTF8`.
- **Resolution:** run it with `python -I -X utf8`. The author's script was not changed.
- **Verification:** the report prints with that option.
- **Status:** MITIGATED

## [2026-12-26] ERR-028: `opencode api GET /api/skill` fails in Git Bash, and its first answer is empty

- **Context:** checking that OpenCode lists the new skill.
- **Expected:** the full skill list.
- **Observed:** in Git Bash, "Expected an operation name or an HTTP method and path". In PowerShell, the first call returned `"data":[]`, the next one the whole list.
- **Classification:** ENVIRONMENT
- **Root cause:** Git Bash probably turned `/api/skill` into a Windows path (not confirmed). The empty first answer probably came while OpenCode was still loading its skills (not confirmed).
- **Resolution:** run it in PowerShell, and ask again when the list is empty.
- **Verification:** second call, 782 skills, `production-ready` among them.
- **Status:** MITIGATED

## [2026-12-26] ERR-029: Instagram scripts stop on "₹" on Windows

- **Context:** `ig-reel/hookscore.py` and `ig-caption/caption.py`, output captured by the agent.
- **Expected:** a score and a caption check.
- **Observed:** `'charmap' codec can't encode character '\u20b9'`, exit 1.
- **Classification:** ENVIRONMENT
- **Root cause:** Python on Windows writes captured output in the old Windows character set, which has no rupee sign (the same cause as ERR-027).
- **Resolution:** the six scripts of the pack now set their input and output to UTF-8 (lines marked `Local fix`).
- **Verification:** all six run with "₹" and "·" in the text, without extra options.
- **Status:** RESOLVED

## [2026-12-26] ERR-030: `ig-human` breaks family emoji and changes Hindi text

- **Context:** `ig-human/humanize.py` deletes "invisible characters" as an AI fingerprint.
- **Expected:** hidden watermark characters removed, the visible text unchanged.
- **Observed:** the family emoji came apart into three people, the heart on fire into a heart and a fire, and the joiners in three Hindi words were lost.
- **Classification:** PRE-EXISTING (author's code)
- **Root cause:** the zero-width joiner and non-joiner are deleted everywhere, though emoji and Arabic and Indic scripts use them as part of the text.
- **Resolution:** joiners between two emoji, Arabic or Indic characters are kept, and `detect.py` no longer counts them (lines marked `Local fix`).
- **Verification:** Hindi and emoji sample: 6 joiners before, 6 after. English sample with 3 hidden characters: 0 after.
- **Status:** RESOLVED

## [2026-12-26] ERR-031: Pixelcore finds no browser on Windows, then hangs on the first picture

- **Context:** `pixelcore/scripts/selftest.mjs`, then `shot.mjs` on a new project.
- **Expected:** the self-check passes and a picture is saved.
- **Observed:** "Chrome/Chromium not found"; with Edge named by hand, "page busy for 30 s".
- **Classification:** PRE-EXISTING (author's code; the slow start is in the author's changelog)
- **Root cause:** `harness.mjs` lists only macOS and Linux browser paths. In Edge, Direct3D 11 needs 20-90 s to compile the light shaders on every start with an empty profile.
- **Resolution:** Edge's paths added, and Vulkan used for the hardware mode on Windows (lines marked `Local fix`).
- **Verification:** same page: Direct3D 70 s, OpenGL over 60 s, software 11.5 s, Vulkan 7.3 s, measured side by side; 2.7 s with the fix, alone. Self-check: 0 failed, 0 warnings.
- **Status:** RESOLVED for the agent's previews. OPEN for a live page opened by a visitor on Windows.

## [2026-12-26] ERR-032: Explainer Video uses the wrong browser and lacks Python packages on Windows

- **Context:** `core/build-film.mjs` in the engine.
- **Expected:** a film with a voice, made in Edge.
- **Observed:** `findChromeExecutable()` returns nothing, so Playwright's own Chromium starts. The build stops with "No module named 'scipy'"; without `edge-tts` the voice falls back to silence.
- **Classification:** PRE-EXISTING (author's code) and ENVIRONMENT
- **Root cause:** the engine looks for Edge only in `Program Files`, not `Program Files (x86)`, and the skill doesn't list its Python packages.
- **Resolution:** a `Local note` in `SKILL.md` sets `CHROME_PATH` and `EXPLAINER_PYTHON`; the engine has its own `.venv` with `edge-tts`, `pillow`, `numpy` and `scipy`.
- **Verification:** a 20 s sample film, 1920x1080, 30 frames a second, with voice and sound, built in 107 s.
- **Status:** RESOLVED
