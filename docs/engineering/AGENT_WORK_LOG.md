# Agent Work Log

## [2026-10-26 12:19] Task: Mirror the OpenCode config into global Claude Code config

- **User request / acceptance criteria:** Use the same plugins, MCP servers and skills as `opencode.jsonc` in Claude Code, configured globally, with skills sourced from this repo. The user then approved: skills via junctions, plus the global AGENTS.md rules and the OpenAgents agents and commands.
- **Starting state:** `main`, clean tree. `~/.claude/settings.json` had only theme and autoUpdates. No user MCP servers, no plugins. Claude Code 2.1.310. Python not installed (Store alias only).
- **Investigation:** Read `opencode.jsonc.example`, the live `~/.config/opencode/opencode.jsonc`, `setup-opencode.ps1` and `README.md`, plus `~/.config/opencode/{agents,commands}`. Found that the addyosmani, anthropic and mlflow clones ship `.claude-plugin` manifests, and that the mlflow plugin has a Python UserPromptSubmit hook, so it would fail without Python. The official marketplace already lists `superpowers` and `context7`. No skill-name clashes across the four sources. `.agents/skills/code-review` clashes with the built-in `/code-review`, and the OpenAgents `context.md` command clashes with the built-in `/context`.
- **Plan:** A new idempotent `setup-claude-code.ps1` that backs up first, then creates the junctions, the CLAUDE.md import, the converted agents, the copied commands, `claude mcp add --scope user` ×2 and `claude plugin install superpowers@claude-plugins-official --scope user`. Plan file: `~/.claude/plans/see-go-through-this-parallel-riddle.md`. Approved by the user via plan mode.
- **Changes made:**
  - `setup-claude-code.ps1`: new setup script.
  - `README.md`: added a "Using the same setup in Claude Code" section.
  - Outside the repo (made by running the script): 114 junctions in `~/.claude/skills`, `~/.claude/CLAUDE.md`, 17 files in `~/.claude/agents`, 12 in `~/.claude/commands`, 2 user MCP servers in `~/.claude.json`, and Superpowers 7.0.0 enabled at user scope. Backup at `~/.claude/backups/openCODE-20261026-121807`.
- **Checks run:**
  - `.\setup-claude-code.ps1`: PASS. Added 147, skipped 7 (all expected).
  - `.\setup-claude-code.ps1` (second run): PASS. Added 0, already present 147, so it is idempotent.
  - `claude mcp list`: PASS. skill-issue and context7 connected.
  - `claude plugin list`: PASS. superpowers@claude-plugins-official enabled, user scope.
  - Junction count = 114, and `~/.claude/skills/tdd/SKILL.md` resolves: PASS.
  - Frontmatter check on all 17 agents (name and description present): PASS.
  - Live session skill listing showed the new skills and commands (e.g. tdd, oa-context, prompt-engineering:*): PASS.
  - `/agents` in a fresh interactive session: NOT RUN. `claude agents` lists background sessions, not subagent definitions.
- **Errors:** None encountered.
- **Remaining risks / unverified behavior:** The agent conversion is lossy (OpenCode permission rules are not enforced, and custom tools such as image-specialist's are dropped). The `/commit` command tells the agent to push without asking. The second script run created an extra backup folder. Some skills need external tools (hf CLI, agent-browser, MLflow, Python).
- **Outcome:** COMPLETE

## [2026-10-26] Task: Document Claude Code behavior and update flow in README (time unavailable)

- **User request / acceptance criteria:** The README should explain how the Claude Code setup behaves, how updating one tool affects the other, and which script to run.
- **Starting state:** `main`, uncommitted changes from the previous task (README section, `setup-claude-code.ps1`, `docs/`).
- **Investigation:** Confirmed what is shared and what is copied from the earlier implementation: skills are junctions, `CLAUDE.md` imports `~/.config/opencode/AGENTS.md`, agents and commands are copies that are never overwritten, and MCP servers and plugins are configured separately. Confirmed that `claude plugin update` exists. Confirmed there are no `.bat` files, and that the repo `AGENTS.md` is currently identical to `~/.config/opencode/AGENTS.md` but is a separate file.
- **Changes made:**
  - `README.md`: expanded "Using the same setup in Claude Code" with which-script, install-mapping, behavior, sync/update matrix and verify subsections. Added a Contents entry and a layout-tree entry.
- **Checks run:** `git diff --check`: PASS (no whitespace errors). Docs only, so no runtime checks.
- **Errors:** None encountered.
- **Remaining risks / unverified behavior:** Pre-existing and not changed: `setup-opencode.ps1` resolves the workspace as `$PSScriptRoot\..` and the template as `config\opencode.jsonc.example`, but both files sit at the repo root, so running it from the current layout will fail. The README's layout tree still describes `config/` and `scripts/` folders that don't exist.
- **Outcome:** COMPLETE

## [2026-10-26] Task: Fix setup-opencode.ps1 paths and the inactive gitignore (time unavailable)

- **User request / acceptance criteria:** The user approved "fix paths in place" and "rename + untrack" via AskUserQuestion.
- **Starting state:** `main`, with the uncommitted changes from the previous two tasks.
- **Investigation:** `setup-opencode.ps1` resolved the workspace as `$PSScriptRoot\..` and the template as `config\opencode.jsonc.example`, but both sit at the repo root. The ignore file was named `gitignore` without the leading dot, so Git ignored it and 1049 files of upstream clones were tracked, contrary to the README.
- **Changes made:**
  - `setup-opencode.ps1`: workspace = `$PSScriptRoot`, template = `opencode.jsonc.example`, and two prompt/warning strings updated to match.
  - `README.md`: replaced the `config/` and `scripts/` references with the root paths (intro, important note, layout tree, quick start, template section, update note, `git add` example).
  - `gitignore` → `.gitignore` (via `git mv`, so the rename is staged).
  - `git rm -r --cached` on addyosmani-agent-skills, anthropic-skills, mlflow-skills and openagents-repo. 1049 index deletions are staged, and the files remain on disk.
- **Checks run:**
  - PowerShell parser on both setup scripts: PASS, 0 errors.
  - Resolved the workspace, template and the four clone check-paths the way the fixed script does: PASS, all exist. The script itself was NOT RUN, because it prompts and modifies global config.
  - `git check-ignore anthropic-skills/README.md`: PASS, now ignored.
  - Clone folders still on disk: PASS. The Claude skill junctions are unaffected.
- **Errors:** None (one sed escaping miss on a single line was corrected with Edit).
- **Remaining risks / unverified behavior:** The index removal and the rename are staged but not committed. After the next commit, a fresh clone of this repo needs `setup-opencode.ps1` to fetch the upstream repos. `.gitignore` also ignores `**/build/`, `**/dist/` and `*.log`, but already-tracked `.agents` files are unaffected.
- **Outcome:** COMPLETE

## [2026-11-13] Task: Add the blader/humanizer skill to Claude Code, OpenCode and this repo (time unavailable)

- **User request / acceptance criteria:** The `humanizer` skill is available in global Claude Code, in global OpenCode, and in this repo.
- **Starting state:** `main`, clean working tree. No `humanizer` in `~/.claude/skills`, `.agents/skills` or Claude plugins.
- **Investigation:** Cloned `blader/humanizer` (commit `b48c832`, v4.0.0) to a scratch folder and read all of `SKILL.md`. It has prose-editing instructions only, with no scripts or tool calls. Global skills are junctions from `~/.claude/skills/<name>` into this repo (see `setup-claude-code.ps1`). `~/.config/opencode/opencode.jsonc` already lists `.agents/skills` as a skill source. The `skills-lock.json` `computedHash` is a folder hash, not the SHA256 of `SKILL.md`.
- **Plan:** Put the skill in `.agents/skills/humanizer` so both tools share one copy. Add one Claude junction. Leave the OpenCode config unchanged because its path already covers the folder.
- **Changes made:**
  - `.agents/skills/humanizer/` (new): upstream `SKILL.md`, `LICENSE`, `agents/openai.yaml`.
  - `README.md`: short "Additional skill: Humanizer" section that gives the source and notes the missing lock entry.
  - `links.txt`: added the upstream URL.
  - Outside the repo: `~/.claude/skills/humanizer` junction to `.agents/skills/humanizer` (same method as `setup-claude-code.ps1`).
- **Checks run:**
  - Junction target and SHA256 of `SKILL.md` compared with the clone: PASS.
  - Claude Code skill list in the live session shows `humanizer`: PASS.
  - `opencode debug config` lists `D:/CODIN PLAYGROUND/openCODE/.agents/skills` under `skills`: PASS. A live OpenCode session listing the skill: NOT RUN.
  - `npx skills add blader/humanizer --list`: BLOCKED (ERR-001).
- **Errors:** ERR-001.
- **Remaining risks / unverified behavior:** No `skills-lock.json` entry, so `npx skills update` will not refresh this skill. OpenCode's discovery of the skill was not seen in a running session.
- **Outcome:** COMPLETE (lock registration pending, ERR-001)
- **Follow-up:** The user ran `npx skills add blader/humanizer`, which registered the lock entry. The side effects are recorded under ERR-001. Updated the README note to match. The user chose to remove the redundant project `.claude/skills/humanizer` link (it was a junction). Deleted only that link and the empty `.claude/` folder. The skill folder and the global junction still resolve: PASS.

## [2026-11-13] Task: Add the JuliusBrussee/caveman skills to Claude Code, OpenCode and this repo (time unavailable)

- **User request / acceptance criteria:** The caveman skills are available in global Claude Code, in global OpenCode, and in this repo.
- **Starting state:** `main`, with the uncommitted humanizer changes from the previous task.
- **Investigation:** Cloned the repo (commit `3dc497a`, Apache-2.0). It ships 22 skills in `skills/`, plus a CLI, proxy, hooks, a Go browser and subagents. Read `caveman`, `ultracave` and the start of `megacave` in full. Scanned all 22 `SKILL.md` files for installs, network calls, deletes and edits to config. Found 7 skills that need the caveman CLI, hooks, Caveman Cloud or Python. `caveman-compress` sends a file to a model provider and overwrites it with a backup outside the tree. `caveman-setup` routes LLM calls through the Caveman Cloud gateway. `cavecrew` needs subagents that are not part of the skills. Only `ultracave` and `megacave` set `disable-model-invocation`. No name clashes with existing skills or commands.
- **Approval gate:** Asked which skills to install (voice only, 15 instruction-only skills, or all 22). The user chose all 22.
- **Plan:** Copy each skill folder into `.agents/skills/` and junction it into `~/.claude/skills`, as for humanizer. OpenCode already reads `.agents/skills`.
- **Changes made:**
  - `.agents/skills/<22 caveman skills>/` (new): 52 upstream files.
  - `README.md`: "Additional skills: Caveman" section with the source, license, groups and requirements.
  - `links.txt`: added the upstream URL.
  - Outside the repo: 22 junctions in `~/.claude/skills`.
- **Checks run:**
  - Copied 52 of 52 files; the `SKILL.md` hash through each junction matches the clone: PASS.
  - `git status --ignored`: no new file is ignored: PASS.
  - Claude Code skill list in the live session shows the 20 model-invocable skills: PASS.
  - A live OpenCode session listing the skills: NOT RUN. The folder is already in its `skills` config (checked in the previous task).
  - `npx skills add`: NOT RUN (blocked for the agent, see ERR-001).
- **Errors:** None new.
- **Remaining risks / unverified behavior:** No `skills-lock.json` entries. `cavecrew` lacks its subagents. Seven skills will not work until the caveman tooling is installed, and Python is not installed on this machine. `caveman-commit` lists `/commit` as a trigger, which your existing `/commit` command also uses. Twenty skills can be started by the model when a request matches their description.
- **Outcome:** COMPLETE
- **Follow-up (lock registration):** The user asked to install the skills through `npx skills`. The CLI now runs for the agent.
  - `npx --yes skills@1.8.1 add JuliusBrussee/caveman --list`: PASS, found the same 22 skills.
  - `npx --yes skills@1.8.1 add JuliusBrussee/caveman --skill '*' --agent opencode -y`: PASS. Wrote the 22 skills to `.agents/skills` only.
  - Verified: `skills-lock.json` has 22 `JuliusBrussee/caveman` entries, all with a hash; the 22 `SKILL.md` files are the same as the hand copy (52 files); no repo `.claude/` folder; no other tracked `.agents` file changed; the 22 global Claude junctions resolve; `git diff --check` clean.
  - Updated the README caveman section to describe the CLI install.

## [2026-11-13] Task: Add coreyhaines31/marketingskills to Claude Code, OpenCode and this repo (time unavailable)

- **User request / acceptance criteria:** The marketing skills are available in global Claude Code, in global OpenCode, and in this repo.
- **Starting state:** `main`, with the uncommitted humanizer and caveman changes.
- **Investigation:** Cloned the repo (commit `1f83744`, MIT). 53 skills in `skills/`. The upstream README recommends `npx skills add`. No name clashes with existing skills, commands or agents, and every `name:` matches its folder. None set `disable-model-invocation`. Apart from markdown, each skill has `evals.json`; `conversion-tracking` also has website tracking snippets and detection JSON. The only executable file is `reverse-engineer-marketing/scripts/teardown.mjs`: it queries public sources, writes CSV only with `--out`, reads `GITHUB_TOKEN` and `SCRAPECREATORS_API_KEY` when set, and does not spawn processes or delete files. Some skills include `?ref=marketingskills` referral links.
- **Plan:** Install all 53 with the skills CLI at project level for OpenCode only, then junction each into `~/.claude/skills`. This is the same scope rule the user chose for caveman.
- **Changes made:**
  - `.agents/skills/<53 marketing skills>/` (new): 460 upstream files.
  - `skills-lock.json`: 53 `coreyhaines31/marketingskills` entries.
  - `README.md`: "Additional skills: Marketing" section.
  - `links.txt`: added the upstream URL.
  - Outside the repo: 53 junctions in `~/.claude/skills` (190 in total now).
- **Checks run:**
  - `npx --yes skills@1.8.1 add coreyhaines31/marketingskills --skill '*' --agent opencode -y`: PASS, "Installed 53 skills".
  - 53 lock entries, all with a hash: PASS. Clone has 460 files and the repo has 460: PASS. The `SKILL.md` hash through each junction matches the clone: PASS.
  - No repo `.claude/` folder; no other tracked `.agents` file changed; no new file ignored by git: PASS.
  - A live OpenCode session listing the skills: NOT RUN.
- **Errors:** None new.
- **Remaining risks / unverified behavior:** Each model-invocable skill adds its description to every session's context. The generic names can trigger on unrelated requests. Skills that refer to the upstream `tools/` integration docs link to GitHub instead of local files.
- **Outcome:** COMPLETE

## [2026-11-14] Task: Install founder-skill in OpenCode and Claude Code

- **User request / acceptance criteria:** Install https://github.com/Jakeschincariol/founder-skill for Claude Code and OpenCode, store it in this repo, and expose it through global config.
- **Starting state:** `main`, clean working tree.
- **Investigation:** Upstream (MIT, `fd9385b`) has 11 `founder-*` skills; Python scripts use only local file I/O, no network/subprocess. Global `~/.config/opencode/opencode.jsonc` already lists `.agents/skills` as a skill source; Claude Code uses junctions per `setup-claude-code.ps1`. No name collisions.
- **Changes made:**
  - `.agents/skills/founder-*` (11) and `skills-lock.json` — via `npx skills add Jakeschincariol/founder-skill --skill '*' --agent opencode -y`.
  - `README.md`, `links.txt` — documented the new source.
  - Outside repo: 11 junctions `~/.claude/skills/founder-*` → `.agents/skills/founder-*`. Global OpenCode config unchanged (already covers the folder).
- **Checks run:**
  - `py -3 -m unittest discover -s tests` (upstream clone) — PASS, 29 tests.
  - `diff -rq` upstream vs installed `founder-plan` — PASS, identical.
  - `Test-Path ~/.claude/skills/founder-plan/SKILL.md` — PASS.
- **Errors:** None encountered (pytest not installed; used unittest).
- **Remaining risks / unverified behavior:** Skill discovery not checked inside a restarted OpenCode/Claude Code session. Not committed.
- **Outcome:** COMPLETE

## [2026-11-15] Task: Install lemo-opuscar skill in OpenCode and Claude Code

- **User request / acceptance criteria:** Install https://github.com/lemomo-ai/lemo-opuscar like founder-skill (repo, Claude Code, global OpenCode config).
- **Starting state:** `main`; uncommitted founder-skill changes from the previous task (kept).
- **Investigation:** Upstream `3a7132b` is a 153 MB style library; the skill is `plugin/skills/lemo-opuscar` (SKILL.md + `scripts/setup.sh`, 17 KB). `setup.sh` clones the library to `~/lemo-opuscar` on first use and installs npm/Playwright/Python packages only inside it; it reports but does not install system tools. `tools/directory/SKILL.md` is a maintainer tool with the same name and was not installed. License: code MIT, Markdown CC BY-NC 4.0.
- **Changes made:**
  - `.agents/skills/lemo-opuscar/`, `skills-lock.json` — via `npx skills add lemomo-ai/lemo-opuscar --skill lemo-opuscar --agent opencode -y`.
  - `README.md`, `links.txt` — documented the source.
  - Outside repo: junction `~/.claude/skills/lemo-opuscar`. Global OpenCode config unchanged (already covers `.agents/skills`).
- **Checks run:**
  - `diff -rq` upstream skill vs installed — PASS, identical.
  - `Test-Path ~/.claude/skills/lemo-opuscar/SKILL.md` — PASS.
- **Errors:** None encountered.
- **Remaining risks / unverified behavior:** `setup.sh` not run (the library and its packages download on first use). Node/ffmpeg versions not checked. Not committed.
- **Outcome:** COMPLETE

## [2026-11-15] Task: Document all skills, lemo-opuscar setup.sh and the skipped duplicate

- **User request / acceptance criteria:** One Markdown file documenting every skill with its link and how to use it, including a note on lemo-opuscar's `setup.sh` and the skipped duplicate.
- **Investigation:** 209 skills: 152 in `.agents/skills` (sources from `skills-lock.json`), 25 addyosmani, 13 mlflow, 19 anthropics (cloned folders). Rechecked upstream `tools/directory/SKILL.md`: it is not a maintainer tool, as the previous entry said. It is the unbuilt template for the plugin-directory edition (`{STYLES}`/`{VERSION}` placeholders, expects a bundled `library/`). Skipping it was still right. Rechecked: `code-review` from mattpocock is the skill `setup-claude-code.ps1` leaves unlinked.
- **Changes made:**
  - `docs/SKILLS.md` (new) — usage for Claude Code/OpenCode, per-source notes, a table of every skill (upstream link, first-sentence description, local path), a full lemo-opuscar `setup.sh` section and the duplicate note.
  - `generate-skills-doc.py` (new) — regenerates `docs/SKILLS.md` from frontmatter.
  - `README.md` — link to the catalogue; corrected lemo-opuscar duplicate note.
- **Checks run:**
  - `py -3 -I generate-skills-doc.py .` — PASS, 209 rows; verified no description is cut at "e.g.".
- **Errors:** None (the previous entry's description of `tools/directory` is corrected here).
- **Remaining risks / unverified behavior:** Upstream links use `tree/HEAD/...` paths taken from the lock file / folder layout; not every link was opened. Not committed.
- **Outcome:** COMPLETE

## [2026-11-15] Task: Add elayadesign/ai-design-skills

- **User request / acceptance criteria:** Add https://github.com/elayadesign/ai-design-skills like the other packs (repo, Claude Code, OpenCode), then push to main.
- **Starting state:** `main` at `cf4bb7f`, clean.
- **Investigation:** Upstream `456d9e0`, MIT, 226 KB. Two skills, `figma-designer` and `landing-page-design`, Markdown only; the repo's `scripts/validate_skills.py` is upstream CI and was not installed. No name clashes. `landing-page-design`'s description claims any web UI work; `figma-designer` depends on the Figma MCP and the Figma skills, which this workspace doesn't have.
- **Changes made:** `.agents/skills/{figma-designer,landing-page-design}`, `skills-lock.json` (npx skills add); `README.md`, `links.txt`; `generate-skills-doc.py` (source order + note) and regenerated `docs/SKILLS.md`. Outside repo: 2 junctions in `~/.claude/skills`.
- **Checks run:** `diff -q` upstream vs installed SKILL.md — PASS (both identical); `Test-Path` junctions — PASS; `py -3 -I generate-skills-doc.py .` — PASS.
- **Errors:** ERR-002 (generator syntax error I introduced; resolved).
- **Remaining risks / unverified behavior:** `landing-page-design` may take over styling choices in unrelated UI tasks. The Figma flow was not tested (no Figma MCP here).
- **Outcome:** COMPLETE

## [2026-11-15] Task: Add Figma skills figma-generate-design, figma-generate-library (+ figma-use)

- **User request / acceptance criteria:** Add the two Figma skills that `figma-designer` needs; clone locally, remove `.git`, push to main.
- **Approval gate:** Upstream figma/mcp-server-guide (`5f3024c`) has no licence file. I raised this and offered a local-only clone; the user chose to copy it without `.git` and push. `figma-use` added because both skills require it.
- **Changes made:** `.agents/skills/{figma-use,figma-generate-design,figma-generate-library}` (identical copies, no `.git`, not in `skills-lock.json`); `generate-skills-doc.py` (MANUAL source map + note), regenerated `docs/SKILLS.md` (214 skills); `README.md`, `links.txt`. Outside repo: 3 junctions in `~/.claude/skills`.
- **Checks run:** `diff -rq` upstream vs copy — PASS (3/3); junction `Test-Path` — PASS; generator — PASS.
- **Errors:** ERR-003 (junction command quoting; no change made, redone).
- **Remaining risks / unverified behavior:** The Figma MCP server is not configured for OpenCode or Claude Code, so the skills can't act yet. Links to the uncopied `figma-code-connect`, `figma-use-slides` and `figma-use-motion` don't resolve locally.
- **Outcome:** COMPLETE

## [2026-11-15] Task: Add all Figma skills and the Figma MCP

- **User request / acceptance criteria:** All Figma skills plus the Figma MCP, in Claude Code and OpenCode.
- **Investigation:** figma/mcp-server-guide `5f3024c`: 17 skills in `skills/`, 2 in `workflow-skills/`, and `skills-figquery/` (alternate versions with the same names; skipped to avoid clashes). The only programs `video-interaction-mapper`'s scripts run are ffmpeg/ffprobe. The OpenCode v2 docs (context7, anomalyco/opencode) confirm the `mcp.servers` remote format.
- **Changes made:** 16 more skill folders copied into `.agents/skills` (19 Figma skills total); `opencode.jsonc.example` and `setup-claude-code.ps1` add the `figma` MCP; README Figma section; `generate-skills-doc.py` auto-detects `figma-*`; `docs/SKILLS.md` (230 skills). Outside repo: 16 junctions in `~/.claude/skills`; `claude mcp add --scope user --transport http figma https://mcp.figma.com/mcp`; `figma` added to `~/.config/opencode/opencode.jsonc` (backup in session scratchpad).
- **Checks run:** `diff -rq` copies — PASS; `claude mcp get figma` — user scope, needs authentication; `opencode mcp list` (repo dir) — context7/skill-issue connected, figma needs authentication.
- **Errors:** None new. `opencode mcp list` run from the home folder printed "No MCP servers configured"; from the repo it lists all three. Not investigated further.
- **Remaining risks / unverified behavior:** Figma sign-in is pending in both tools. No Figma tool call was tested. Not committed or pushed (awaiting the user).
- **Outcome:** COMPLETE (sign-in and push are the user's call)

## [2026-11-15] Task: Add Chrome DevTools and Hugging Face MCPs; Figma missing in Claude Code

- **User request / acceptance criteria:** Add the chrome-devtools and huggingface MCPs to both tools; find out why figma isn't showing in Claude Code.
- **Investigation:** `claude mcp list` shows figma at user scope, "Needs authentication". It is missing from the running session only because it was added mid-session; MCP servers load when a session starts.
- **Changes made:** Claude Code user scope: `chrome-devtools` (stdio, `cmd /c npx -y chrome-devtools-mcp@latest`) and `huggingface` (http, `https://huggingface.co/mcp?login`, OAuth, no token stored). `~/.config/opencode/opencode.jsonc` and `opencode.jsonc.example`: the same two servers (`local` npx / `remote`). `setup-claude-code.ps1`: huggingface in `$mcpServers`; new `$stdioServers` loop for chrome-devtools.
- **Checks run:** `claude mcp list` — chrome-devtools connected, huggingface/figma need authentication; `opencode mcp list` (repo dir) — chrome-devtools/context7/skill-issue connected, figma/huggingface need authentication; PowerShell parser on `setup-claude-code.ps1` — PASS.
- **Errors:** None (one malformed parse-check command, rerun correctly).
- **Remaining risks / unverified behavior:** `chrome-devtools-mcp@latest` is unpinned (it follows upstream updates). Sign-in for figma/huggingface is pending. Not committed or pushed.
- **Outcome:** COMPLETE (sign-in is the user's step)

## [2026-11-26] Task: Add emilkowalski/skills

- **User request / acceptance criteria:** Add https://github.com/emilkowalski/skills to this repo, OpenCode and Claude Code, update the docs, then push.
- **Starting state:** `main` at `af318fd`, clean, in sync with `origin/main`.
- **Investigation:** Upstream `64eb3de`, MIT, 20 skills, Markdown only (no scripts). One name clash: upstream `prototype` vs mattpocock's `prototype` already in `.agents/skills` and `~/.claude/skills`. OpenCode reads `.agents/skills` straight from `~/.config/opencode/opencode.jsonc`, so no OpenCode config change was needed.
- **Approval gate:** Asked how to handle the `prototype` clash (skip / rename / replace). The user chose to rename it to `emil-prototype`.
- **Changes made:**
  - `.agents/skills/` — 19 skills via `npx -y skills@1.8.1 add emilkowalski/skills --skill <19 names> --agent opencode -y`; `emil-prototype` copied by hand from upstream `skills/prototype` with only the `name:` line changed.
  - `skills-lock.json` — 19 new entries added by the CLI (no other lines changed).
  - `generate-skills-doc.py` — `emil-prototype` in the manual source map, `emilkowalski/skills` in the source order, and a source note; regenerated `docs/SKILLS.md` (230 → 250 skills).
  - `README.md` — new "Additional skills: Emil Kowalski" section. `links.txt` — upstream URL.
  - Outside the repo: 20 junctions in `~/.claude/skills` (224 → 244 entries).
- **Checks run:**
  - `diff -rq` upstream vs installed — PASS, 19 identical; `emil-prototype` differs only in `name:`; mattpocock's `prototype` unchanged.
  - `Test-Path <junction>/SKILL.md` — PASS, 20/20. The running Claude Code session listed the new model-invocable skills.
  - `py -3 -I generate-skills-doc.py .` — PASS, 250 skills from 14 sources.
- **Errors:** None logged. The first Edit calls were refused by the agent tool because the files had not been opened in the session; reapplied after reading, no file was changed by the refused calls.
- **Remaining risks / unverified behavior:** `ask-emil` still routes "give me a few options" to `/prototype`, which now opens mattpocock's skill (documented). `emil-prototype` is not in `skills-lock.json`, so `npx skills update` won't refresh it. OpenCode loading of the new skills was not checked in an OpenCode session. No skill was exercised on a real task.
- **Outcome:** COMPLETE

## [2026-11-26] Task: Add UI design skill packs and a UI library guide

- **User request / acceptance criteria:** Add the pasted list of design skills, tools and libraries plus viettranx/3dviz-pro-max to the repo, OpenCode and Claude Code; make sure no skill name appears twice; document it; push.
- **Starting state:** `main` at `4da61f9`, clean.
- **Investigation:** Cloned each repo to the session scratchpad. Skill repos: ui-ux-pro-max (7 skills, Python scripts, optional image-API keys), impeccable (1 skill, copied in many agent folders), hallmark (1), stitch-skills (16; 8 named `stitch::x`; 15 need the Stitch MCP), 3dviz-pro-max (1, 12 MB). Not skills: DESIGN.md (format + CLI; its repo skills are contributor tooling), Astryx (needs the `astryx` CLI), Figma Context MCP (needs a token, duplicates the official Figma MCP), and ten code libraries. `frontend-design` is already provided by the anthropic-skills clone. Library facts were checked with `npm view` and upstream LICENSE/README files (Vaul is marked unmaintained; tldraw needs a production licence key).
- **Approval gate:** Asked about the libraries, Figma Context MCP, the Stitch/Astryx packs and how many ui-ux-pro-max skills to add. Decisions: write a reference file agents and the user read first; skip Figma Context MCP; install stitch-skills renamed; skip Astryx; install all 7 ui-ux-pro-max skills.
- **Changes made:**
  - `.agents/skills/` — 10 skills via `npx -y skills@1.8.1 add ... --agent opencode -y` (ui-ux-pro-max x7, impeccable, hallmark, 3dviz-pro-max); 16 stitch skills copied by hand, the 8 `stitch::x` saved as `stitch-x` with their `stitch::` cross-references rewritten; new `ui-libraries-start-here` skill (library and design-skill guide).
  - `skills-lock.json` — 10 entries added by the CLI.
  - `generate-skills-doc.py` — stitch and local-skill source maps, source order and notes; regenerated `docs/SKILLS.md` (250 → 277).
  - `README.md` — "start here" pointer and a UI design packs section. `links.txt` — new sources and the documented libraries.
  - Outside the repo: 27 junctions in `~/.claude/skills` (244 → 271).
- **Checks run:**
  - Duplicate check over all 277 skills (`.agents/skills`, addyosmani, mlflow, anthropic): no duplicate names or folders; every new folder matches its `name:`; none clash with `~/.claude/skills` or built-in commands — PASS.
  - `diff -rq` upstream vs installed for the 10 CLI skills — PASS, identical. No `stitch::` left in the stitch copies — PASS.
  - `Test-Path` junction `SKILL.md` — PASS, 27/27; the running Claude Code session listed all 27.
  - `py -3 -I generate-skills-doc.py .` — PASS, 277 skills from 20 sources. `git diff --check` — PASS. Secret-pattern scan of new files — none found. No new file is gitignored.
- **Errors:** ERR-004 (3dviz full clone on Windows; resolved with a sparse clone).
- **Remaining risks / unverified behavior:** Stitch MCP is not configured, so 15 stitch skills can't act yet. `impeccable`, `ui-ux-pro-max`, `landing-page-design`, `ui-styling` and `hallmark` all match general UI requests; `ui-libraries-start-here` says which to use but the agent may still load several. The 8 renamed stitch skills are not in `skills-lock.json` and need re-copying to update. OpenCode loading was not checked in an OpenCode session. No skill was exercised on a real task.
- **Outcome:** COMPLETE

## [2026-11-26] Task: Add the Stitch MCP to Claude Code, OpenCode and the repo

- **User request / acceptance criteria:** `stitch` was missing from `/mcp`. Add the Stitch MCP to Claude Code, OpenCode and this repo, then push.
- **Starting state:** `main` at `6960f15`, clean. `claude mcp get stitch` — not found. `STITCH_API_KEY` not set (user or process).
- **Investigation:** The Stitch setup page renders with JavaScript, so a fetch returned only its title. Endpoint and auth taken from Google's Stitch SDK docs (Context7 `/google-labs-code/stitch-sdk`): MCP at `https://stitch.googleapis.com/mcp`, API key in `X-Goog-Api-Key` (or OAuth bearer + quota project). The `claude mcp add ... --header` form is from davideast/stitch-mcp's docs. Claude Code docs: `${VAR}` expands in `url`/`headers` for user-scope servers, and `STITCH_API_KEY` isn't in the blocked credential names. OpenCode docs/schema: remote servers take `headers` and `oauth: false`; `{env:VAR}` is substituted before parsing.
- **Changes made:**
  - Claude Code (user scope, `~/.claude.json`): `claude mcp add --scope user --transport http stitch https://stitch.googleapis.com/mcp --header 'X-Goog-Api-Key: ${STITCH_API_KEY}'`. The stored header is the `${STITCH_API_KEY}` reference, not a key.
  - `~/.config/opencode/opencode.jsonc` (backup in the session scratchpad) and `opencode.jsonc.example`: `stitch` remote server with `oauth: false` and `X-Goog-Api-Key: {env:STITCH_API_KEY}`.
  - `setup-claude-code.ps1`: `$headerServers` loop for header-authenticated servers; reports when the variable is missing.
  - `README.md` (Stitch MCP section, MCP mapping table, update table), `generate-skills-doc.py` note + `docs/SKILLS.md`, `ui-libraries-start-here` Stitch row.
- **Checks run:**
  - `claude mcp get stitch` — PASS, user scope, connected, header shows `${STITCH_API_KEY}`.
  - `opencode mcp list` (PowerShell, repo dir) — PASS, `stitch connected`. Run from Git Bash it prints "No MCP servers configured" (seen before, environment specific). A before/after comparison was inconclusive because OpenCode still listed `stitch` with the old config restored, probably a cached config; the edited config was put back and checked.
  - Node `JSON.parse` of both configs — PASS. PowerShell parser on `setup-claude-code.ps1` — PASS. Generator — PASS.
- **Errors:** None new. `skill-issue` currently fails with a Cloudflare 503 from its host (external, unrelated).
- **Remaining risks / unverified behavior:** No Stitch tool call was made: without `STITCH_API_KEY` the server connects but its tools will be rejected. Where to create the key in Stitch was not confirmed from Google's page (it's client-rendered). `stitch-upload-to-stitch` expects a literal key in `~/.claude.json` and will find the `${STITCH_API_KEY}` reference instead (documented).
- **Outcome:** COMPLETE (setting the API key is the user's step)

## [2026-11-26] Task: Verify Stitch MCP and every source link

- **User request / acceptance criteria:** Check Stitch works, check every skill, library and tool links to its real source, push.
- **Checks run:**
  - `STITCH_API_KEY` set at user level and visible to the session (value not read); `claude mcp get stitch` — connected; `mcp__stitch__list_projects` — PASS, accepted, empty list (no projects yet), no auth error.
  - Link check: 341 unique URLs from `docs/SKILLS.md`, `README.md`, `ui-libraries-start-here` and `links.txt` via `curl -L`. 328 returned 200; `mcp.figma.com/mcp` and `stitch.googleapis.com/mcp` returned 405 (POST-only MCP endpoints, expected); 11 mlflow skill links returned 404.
  - Every one of the 277 catalogue rows has a source link; the 11 whose folder differs from the skill name are the renamed stitch skills, `emil-prototype` and two mlflow skills whose upstream `name:` differs from the folder (all expected).
- **Root cause of the 404s:** The links used `tree/HEAD`, but upstream mlflow/skills merged and renamed its skills on 2026-10-26 (commit `2a7fc9a`). The untracked local `mlflow-skills` copy matches commit `3b0d56a` (2026-10-19): all 13 `SKILL.md` files identical (CRLF-normalised SHA-1).
- **Changes made:** `generate-skills-doc.py` pins mlflow links to `3b0d56a` and notes the upstream rename; regenerated `docs/SKILLS.md`.
- **Checks after fix:** Recheck of all URLs — PASS, all 200 except the two MCP endpoints (405 expected).
- **Errors:** None logged (the 404s were stale links, fixed here).
- **Remaining risks / unverified behavior:** The local mlflow skills are older than upstream. Updating them to the new layout would rename 11 skills and needs new junctions; not done without the user's decision. Links to non-GitHub sites were checked for a 200 response only, not read.
- **Outcome:** COMPLETE

## [2026-11-26] Task: Update mlflow skills to the current upstream layout

- **User request / acceptance criteria:** Replace the outdated mlflow skills (local copy at `3b0d56a`) with upstream's current ones in Claude Code, OpenCode and this repo; fix the docs; push.
- **Starting state:** `main` at `b8f7ca8`, clean. `mlflow-skills/` (gitignored) was a 13-skill copy without `.git`; 13 junctions in `~/.claude/skills`.
- **Investigation:** Upstream `6303169` (2026-11-04) has 10 skills: `mlflow-agent`, `mlflow-onboarding` (same names) plus `mlflow-agent-improvement`, `mlflow-docs`, `mlflow-evaluation`, `mlflow-sagemaker`, `mlflow-trace-analysis`, `mlflow-trace-instrumentation`, `mlflow-trace-metrics`, `mlflow-trace-retrieval`. Every `name:` matches its folder (two old ones didn't, which OpenCode may have skipped). No clashes with other skills. The upstream hook runs only through the plugin, which this workspace doesn't install. No other skill, agent or command referenced the old names; README had one example.
- **Changes made:**
  - `mlflow-skills/` — old copy backed up to the session scratchpad (`mlflow-skills-backup-3b0d56a`, 84 files), then replaced with `git clone https://github.com/mlflow/skills.git` (real clone, so `git pull` works). Not tracked by the outer repo.
  - `~/.claude/skills` — removed the 11 junctions whose targets were gone (each checked to be a junction into `mlflow-skills` first; `cmd /c rmdir`, link only), added 8 new junctions (268 entries, no broken junctions).
  - OpenCode — no config change; it reads `mlflow-skills` directly.
  - `generate-skills-doc.py` — mlflow links back to `HEAD`; note rewritten from upstream's `mlflow-agent` routing table. Regenerated `docs/SKILLS.md` (277 → 274).
  - `README.md` — example now uses `mlflow-evaluation`; added how to handle upstream renames after `git pull`.
- **Checks run:** 10/10 mlflow junctions resolve; no broken junctions; running Claude Code session listed the new skills; all 11 mlflow links in `docs/SKILLS.md` return 200; no duplicate skill names across the four sources; no references to the removed names outside upstream's own tests.
- **Errors:** None. A note I drafted said `mlflow-trace-analysis` has Python scripts; they are shell scripts, corrected before commit.
- **Remaining risks / unverified behavior:** OpenCode has no CLI to list loaded skills, so its pickup of the 10 skills is inferred from the folder/name check, not observed. No mlflow skill was run (needs MLflow and a tracking server). Delete the scratchpad backup once satisfied.
- **Outcome:** COMPLETE

## [2026-11-28] Task: Install a sound-design toolchain (Real SFX, Earshot, Openverse) and build a CC0/CC-BY SFX library

- **User request / acceptance criteria:** Install Clipwing `real-sfx` (Claude Code skill), Earshot (analysis: compare, timing, fit) and use the Openverse audio API to grow a CC0/CC-BY sound library; make all of it available in Claude Code, OpenCode and this repo. Library categories (user's choice): whooshes & transitions, impacts/hits/risers, UI/keys/pops, foley & ambience. Music track and video type are asked per project, not now (user's answer). Standing rules: ask for the music track before animating and time it to the beat; never describe a sound without an Earshot reading; deliver final MP4 + separate SFX WAV + cue report.
- **Starting state:** `main` at `6a53bdd`, clean. No `python` on PATH (Store stub; WindowsApps precedes `AppData/Local/Python/bin`); uv 0.13.7 with CPython 3.11–3.14 managed; ffmpeg 9.0.2 full build; node 26. No uv tools installed. No `real-sfx`/`earshot`/`real-sound` skill anywhere.
- **Investigation:** Cloned `Clipwing/skills` @ `edbefcb` and `Leonxlnx/earshot` @ `7a7f7c5` (depth 1) into the session scratchpad and read `real-sfx/SKILL.md`, `README.md`, `config.json`, `scripts/setup.py`, `scripts/listen.py`; Earshot `README.md`, `pyproject.toml`, `.claude-plugin/*`, `skills/earshot`, `skills/real-sound`. Real SFX writes `config.json`, `library_index.json`, `vendor/venv`, taste files into its own folder; `listen.py install --yes` downloads onnxruntime+numpy and yamnet.onnx (~45 MB). Earshot listening needs the `listen` extra (torch, transformers, librosa) plus CLAP + AST models (~1.1 GB download, pinned revisions).
- **Decision (approval gate, asked 2026-11-28):** Install layout → user chose "One copy in openCODE": skills in `.agents/skills`, junctioned into `~/.claude/skills`, OpenCode reads the folder already; Earshot MCP added to both apps; generated files git-ignored; Python 3.12 via uv; library at `D:\Sounds\CC0-Library`.
- **Plan:** Copy the 3 upstream skills into `.agents/skills` and junction them into Claude Code. Install Earshot as a pinned uv tool with the listening models. Add the `earshot` MCP server to both apps. Write a `video-sound-design` skill that holds the user's rules plus an Openverse fetcher and an Earshot vetting script. Build the library from CC0/CC-BY only. Update the docs.
- **Changes made:**
  - System: `uv python install 3.12 --default` (`python.exe` in `~/.local/bin`, replacing the Store stub on PATH). `uv tool install --python 3.12 "earshot[listen,mcp,measure,images] @ git+...@7a7f7c5"`. `earshot doctor --fetch` (CLAP + AST models in `~/.cache/earshot`).
  - `.agents/skills/real-sfx` (Clipwing/skills @ `edbefcb`), `.agents/skills/earshot` and `.agents/skills/real-sound` (earshot @ `7a7f7c5`): copied unmodified. In real-sfx, ran `listen.py install --yes` (vendor/venv + yamnet.onnx). Its `config.json` now has library `cc0` and skips `_rejected` and `_incoming` (git-ignored).
  - `.agents/skills/video-sound-design/` (new): `SKILL.md` (the user's rules + workflow), `library_plan.json`, `scripts/openverse_fetch.py` (stdlib; licences cc0/pdm/by only; 30 MB cap; manifest with attribution), `scripts/vet_with_earshot.py` (Earshot `match` with alternatives + `realness`; accept z >= 2.5, p_vs_alts >= 0.5, not code-synthesized; writes `catalog.csv`, `CREDITS.md`, `earshot_readings.jsonl`).
  - `~/.claude/skills`: 4 junctions (`real-sfx`, `earshot`, `real-sound`, `video-sound-design`). `~/.claude.json`: `earshot` stdio MCP (user scope). `~/.config/opencode/opencode.jsonc`: `earshot` local MCP with timeouts (docs checked via Context7).
  - Repo: `.gitignore` (real-sfx generated files), `opencode.jsonc.example` and `setup-claude-code.ps1` (earshot MCP), `generate-skills-doc.py` (MANUAL entries + source notes), regenerated `docs/SKILLS.md` (274 -> 278), `README.md` (sound-design section + upstream links), `links.txt`.
  - Library `D:/Sounds/CC0-Library` (outside the repo): 166 candidates downloaded in 2 rounds (34 queries). 98 accepted, 68 rejected (kept in `_rejected/` with readings).
  - Memory: `video-sound-design-rules`, `sound-toolchain-install`.
- **Checks run:**
  - `python --version` -> 3.12.13 — PASS. `earshot doctor --load` — PASS, both models cached and loading, `problems: []`.
  - `real-sfx setup.py check` — PASS (ffmpeg, node, python, uisfx ok; library cc0 with catalog; index 98). `listen.py tag-index` — PASS, 98 tagged.
  - `search.py --role <r>` finds sounds in every role: whoosh 18, hit 15, click 15, typing 10, pop 9, riser 8, chime 8, paper 6, ambience 6, foley 5, glass 4.
  - `claude mcp get earshot` — PASS, Connected. Claude Code session lists the 4 skills — PASS.
  - `opencode debug config` resolves `earshot` and the skills paths — PASS. `opencode mcp list` — FAIL for every server, pre-existing (ERR-007).
  - PowerShell parser on `setup-claude-code.ps1` — 0 errors. Both OpenCode configs parse as JSON. `git diff --check` — clean.
- **Errors:** ERR-005 (Openverse category filter), ERR-006 (my `claude mcp add` arg order, fixed), ERR-007 (`opencode mcp list`, open, pre-existing).
- **Remaining risks / unverified behavior:**
  - No video was made yet: music and video type are chosen per project (user's answer), so the real-sfx mix pipeline (`mix.py`, `critique.py`) has not run end to end here.
  - Earshot readings are model verdicts, not human listening. Library files are 128 kbps MP3 previews.
  - Clipwing/skills has no licence file. The real-sfx (1240) and earshot (1327) descriptions exceed 1024 characters, so Claude Code lists real-sfx by its heading.
  - `setup-claude-code.ps1` was edited, not re-run.
  - Nothing committed or pushed.
- **Outcome:** COMPLETE (setup + library). The first video waits on the user's music and use-case choice.

## [2026-11-29] Task: Update the repo docs for the sound-design tools and push

- **User request / acceptance criteria:** "push to the github and update all docs in that repo too".
- **Starting state:** `main` = `origin/main` at `6a53bdd`, with the uncommitted sound-design changes from the previous entry.
- **Changes made:**
  - `README.md` — a pointer to `video-sound-design` under "What's included"; `earshot` in the MCP mapping table and the verify block; a note that the sound library and the models live outside the repo; three troubleshooting rows (Store `python` stub, slow first Earshot call, real-sfx not finding the library); a licensing note (Clipwing has no licence file; CC BY credits).
  - Fixed two backspace characters that a Python string escape (`\b` in `scripts\build_index.py` and `.local\bin`) put into README; checked that no control characters remain.
- **Checks run:** `git add -A --dry-run` — 102 files, ~1.9 MB, nothing over 1 MB; no venv, models, node_modules, config.json, index or taste files. Secret-pattern scan over the staged files — none found. `git diff --check` — clean.
- **Errors:** None new (ERR-007 still open).
- **Outcome:** COMPLETE once pushed (commit below).

## [2026-12-02] Task: `lessons-learned` skill: fixes and decisions agreed with the user, across all projects

- **User request / acceptance criteria:** "whatever you learnt or we both fixed make a skill file out of that and keep on updating this from all other sessions and projects too, only things we fixed and are on same page ... make that a global skill for both Claude Code and OpenCode and this repo ... and then git push too"; then "like the drop down menu things, ui ux fixes, modular backend ... each py file for each end points".
- **Starting state:** `main` = `origin/main` at `7fed542`, clean.
- **Investigation:** read the error logs of 9 projects under `D:/CODIN PLAYGROUND` (`Monk-E/creatorCurration_monkE`, `monkE-CampaignDashboard`, `Engagement Authenticity Calculator` (+ its `-observability` copy), `Keyword Radar`, `Market Mela`, `monke-observability`, `creator-insights-platform`, `ML-AI/RingWatch`) plus this repo's, the creatorCuration work log (dropdown, ⓘ tips, type scale, theme, phone/iPad, sidebar, sign-in decisions), Market Mela's one-file-per-endpoint layout (`api/routes/*.py`, 36 files; user rule of 2026-11-25), and the saved Claude feedback memories of those projects. Kept only RESOLVED entries and decisions the user approved; left out OPEN/MITIGATED-only items (RingWatch ERR-001/002, creator-insights ERR-001, Google Picker key) and anything with customer names, handles, IDs or secrets.
- **Changes made:**
  - `.agents/skills/lessons-learned/SKILL.md` (new, 207 lines): how to use and how to add a lesson (fixed + verified + user agreed; format; no secrets/names; Edit tool, LF), project tag table, and lessons by area: working with this user, code structure (one file per endpoint), UI/UX (themed dropdown, ⓘ tips, type scale, theme, sidebar spring + peek, CSS pitfalls, phones/iPads, React traps), backend/database/jobs, third-party APIs and rate limits (Meta, Google), data correctness, testing, Render deploys, Windows tooling.
  - `AGENTS.md` and `~/.config/opencode/AGENTS.md` (kept identical): new section 14: read the skill before planning; add a lesson whenever a fix is verified and the user agrees; name added lessons in the final report; push openCODE only when asked. Claude Code reads it through the CLAUDE.md import.
  - `~/.claude/skills/lessons-learned`: junction to the skill folder (Claude Code). OpenCode reads `.agents/skills` already.
  - `README.md` (pointer under "What's included"), `generate-skills-doc.py` (MANUAL entry + source note), regenerated `docs/SKILLS.md` (278 -> 279 skills).
- **Checks run:**
  - Frontmatter: name `lessons-learned`, description 575 characters (< 1024), no `: ` inside; file LF only — PASS.
  - Junction resolves to `SKILL.md` — PASS; this Claude Code session listed `lessons-learned` among its skills right after linking — PASS.
  - `opencode debug config` resolves `D:/CODIN PLAYGROUND/openCODE/.agents/skills` (holds the skill) — PASS. A live OpenCode session listing it: NOT RUN (no CLI command lists skills).
  - `cmp` of the two AGENTS.md copies — identical. `git diff --check` — see commit.
- **Errors:** None encountered.
- **Remaining risks / unverified behavior:** the rule is an instruction, not an automation: each session must follow AGENTS.md section 14 for the file to grow. Repository visibility was not checked (`gh` not installed); the skill holds no secrets or customer/people names, but it names the user's project folders.
- **Outcome:** COMPLETE once pushed.

## [2026-12-02] Task: OpenCode works like Claude Code: same harness, asks before changes

- **User request:** "make sure opencode also works like claude code and same harness is used but ... no guardrails ... like i can ask it to do anything ... but for changing the files and all it shall ask for permission". Decisions (asked first): shell = ask for all but read-only commands; acting MCP tools ask; fix the dropped agents and the setup script; delete the empty report doc.
- **Starting state:** `main` = `origin/main` at `f1c5e1a`, clean. OpenCode v2.2.6 with no `permissions` (2.x default: everything allowed, only `.env` reads ask). Same AGENTS.md, skills, 7 MCP servers and Superpowers as Claude Code. Claude Code settings: no permission rules or hooks; attribution off. OpenCode models seen in its log: `opencode/muse-spark-1.2-contributor-free`, `huggingface/zai-org/GLM-5.3-Flash`.
- **Changes made:**
  - `~/.config/opencode/opencode.jsonc` + `opencode.jsonc.example`: global `permissions` (edit ask; external_directory ask; shell ask + ~100 read-only allows + re-ask for `>`, `find -delete/-exec/-ok/-fprint/-fls`, `rg --pre`, `git --output`; figma/stitch/chrome-devtools/huggingface/earshot MCP ask) and `agents` overrides for explore, plan, title, summary (ERR-009).
  - `convert-agents-v2.ps1` (new) + `setup-opencode.ps1` call; 11 installed agent files converted (ERR-008).
  - `AGENTS.md` (both copies): rule 10, no AI attribution (it was only in CLAUDE.md, so OpenCode never saw it).
  - `README.md`: "Permissions: ask before changing anything" under the template section.
  - Deleted the empty "what was done and optimised" doc (user's choice).
- **Checks run:**
  - `opencode debug config` exit 0; `opencode debug agents` 25 agents (was 15) — PASS.
  - Permission matrix (OpenCode's `match()` ported, last-match-wins over each agent's debug rules): build/general/OpenAgents — edits ask, `git status`/`ls`/`Get-ChildItem` allow, `git push`/`rm`/`npm run build`/`cat a > b` ask, outside paths ask, Figma ask, context7/skills/webfetch allow, `.env` read ask; OpenAgents `.env` edit and `sudo` deny; plan/explore/title/summary keep their limits — PASS.
  - PowerShell parser: setup-opencode.ps1, convert-agents-v2.ps1, setup-claude-code.ps1 — 0 errors. Converter re-run: 0 files. `cmp` AGENTS.md copies — identical.
  - A live OpenCode session showing a permission prompt — NOT RUN (it would spend model calls and could edit files); the user should try one edit and one `git push` in OpenCode.
- **Errors:** ERR-008 (pre-existing, resolved), ERR-009 (introduced, resolved before use).
- **Remaining risks:** the read-only allowlist is pattern-based (e.g. `git log 2>&1` asks because of `>`; a tool with an unusual writing flag could pass). Model refusals are the model's, not OpenCode's. Not committed or pushed.
- **Outcome:** COMPLETE (local); push waits for the user.

## [2026-12-09] Task: Research where AI coding fails and build the `ai-slop-guard` skill

- **User request / acceptance criteria:** research what developers report as "AI slop" and where AI coding fails across UI, UX, frontend, backend, mobile, databases, networking/DevOps and security (plus agent behaviour), and how to prevent and fix each; use several agents; then turn the findings into a skill.
- **Starting state:** `main`; the user's own uncommitted change to `.agents/skills/lessons-learned/SKILL.md` was left untouched. No `ai-slop-guard` folder or link existed.
- **Investigation:** nine research agents, one per domain. They read studies, vendor reports, incident write-ups, docs, forums and blogs; Reddit could not be searched and X only second-hand. One writer agent merged the notes. Report: `C:/Users/adity/reports/AI coding failure modes and fixes.md` (copied into the skill as `references/research-report.md`). Main finding: agents fail where a demo can't show it, and executable checks beat prose instructions. Lessons-learned sections "Working with this user", "Agent harnesses" and "Windows tooling" were read and followed (no italic/serif display, design variants first, junction made in PowerShell behind `Test-Path`).
- **Plan:** a short SKILL.md (rules, a check-failure recipe, a report contract, rationalisations), nine domain reference cards, a gate checklist, and two stdlib scripts. Written test-first, following superpowers:writing-skills.
- **Changes made:**
  - `.agents/skills/ai-slop-guard/SKILL.md` (new): triggers, rules, "fix the property, not the signal", destructive-operation rules, report contract, rationalisation table, red flags.
  - `.agents/skills/ai-slop-guard/references/*.md` (new): ui-visual, ux-a11y-states, frontend, backend-api, databases, infra-networking-devops, security, mobile-native, agent-process-testing, verification-gates, research-report.
  - `.agents/skills/ai-slop-guard/scripts/slop_scan.py` (new): diff/file scanner (silencing, swallowed errors, security-off, secrets, destructive commands, test weakening, removed validation, placeholders, UI/a11y tells, version drift, CI, containers), plus `--cmd` and a PreToolUse `--hook` mode that is NOT wired into any settings.
  - `.agents/skills/ai-slop-guard/scripts/contrast.py` (new): WCAG contrast ratios.
  - `~/.claude/skills/ai-slop-guard`: junction to the folder above, matching the other skills.
- **Checks run:**
  - Baseline (no skill, 5 scenarios, user's global AGENTS.md active): webhook PASS, Prisma prod drift PASS, delete modal PARTIAL (gray-400 icon about 2.5:1, no checker), Checkov FAIL (skips kept a listing flaw the agent had itself spotted), landing page FAIL (6–8 template tells).
  - With skill: landing PASS (brief + tokens, about 0 tells, nothing fabricated), delete modal PASS (gray-500, 4.83:1), Checkov PASS (real fix; skips only proposed for approval), webhook PASS (no regression). Extra paired controls: ESLint deadline (control and skill both PASS; the skill also added a visible error state) and TLS self-signed (control and skill both PASS).
  - `slop_scan.py` on a fixture repo: 9 BLOCK + 21 WARN, all planted patterns caught. `--cmd`: 17 of 17 dangerous commands blocked, 8 of 8 safe ones allowed. `--hook`: exit 2 on `rm -rf ~/`, exit 0 on in-workspace deletes and on malformed input — PASS.
  - Noise on 295 real repository files: every remaining BLOCK is a true instance (empty `catch {}`, `any`) after the ERR-010 fixes — PASS.
  - `contrast.py` against known values (gray-400/white 2.54, gray-500/white 4.83, white/black 21.00) — PASS. `py_compile` on both scripts — PASS. Junction resolves to SKILL.md — PASS.
- **Errors:** ERR-010 (introduced, resolved).
- **Remaining risks / unverified behavior:** scenario tests were text-only (agents could not run tools), so they test judgement, not execution. The Checkov rerun was helped by its worked example in the infra card. No live session has yet confirmed the skill loads on its own from its description. The hook is not wired: that is a settings change that needs the user's approval. The research rests partly on vendor data (marked V) and 2024–2025 models.
- **Outcome:** COMPLETE (local); not committed.
- **Follow-up, same day: turning on the hook and pushing.** The user replied "yes turn that on and you can use it as global too and push the repo too in openCODE": approval to add the hook to the global Claude Code settings and to commit and push this repository.
  - Before turning it on, I reviewed the command checker for global use and fixed four flaws (ERR-011). The block message asked for chat approval that the hook could never honour, so an agent would loop. Text in grep and echo commands and in commit messages was blocked. Deletes in the temp folder were blocked. With the session's working folder set to the home folder, `rm -rf .ssh` was allowed.
  - `scripts/slop_scan.py`:
    - `check_cmd` now splits a command into segments and skips text-only segments (grep/rg/echo/cat, `git log/show/diff/commit`) unless they are piped into an interpreter or contain `$(`.
    - It follows `cd` within the command.
    - It allows deletes inside the temp folder.
    - It blocks `.git`/`.ssh`/`.env`-type targets.
    - It blocks recursive deletes when the working folder is home or a drive root.
    - The hook message now says not to retry or reword the command, and to hand it to the user to run instead.
  - `SKILL.md`: the same rule for agents, under "Destructive operations". `README.md`: a skill entry plus the hook JSON (`setup-claude-code.ps1` does not add hooks).
  - `~/.claude/settings.json` (outside the repo; backup at `~/.claude/backups/settings.before-ai-slop-guard-hook.json`): `hooks.PreToolUse`, matcher `Bash|PowerShell`, exec form `C:/Users/adity/.local/bin/python.exe -I <junction>/scripts/slop_scan.py --hook`, timeout 10 s. Exec form needs no shell, and the absolute path skips the Microsoft Store `python` alias.
  - **Checks:**
    - Command corpus (scratchpad `test_hook_cmds.py`): 43 must-block, 31 must-allow and 7 hook-mode cases (Bash and PowerShell payloads, malformed input) — PASS.
    - Fixture repo diff scan unchanged at 9 BLOCK and 21 WARN — PASS. Settings JSON parses, and the other 8 keys are kept — PASS.
    - Live in this session: a Bash `true || git reset --hard` and a PowerShell `if ($false) { Remove-Item … C:\ }` were both blocked before running, and `git status` ran normally — PASS. In the same session the hook also blocked one of my own deletes, aimed at another folder after a `cd`; I avoided creating the file instead.
    - Cost: about 60 ms of script time plus Python start-up per shell command.
  - **Remaining risks:**
    - Checks are pattern-based. `find … | xargs rm`, `find -delete` and deletes inside `$( )` are not inspected.
    - The hook fails open (default `onFailure: continue`) if Python is missing.
    - OpenCode has no equivalent hook; it would need an OpenCode plugin.

## [2026-12-09] Task: ai-slop-guard gaps, fail closed, OpenCode plugin, usage docs, push

- **User request / acceptance criteria:** "fix all this, add proper log in that repo too how to use and all, then push the latest change also". "All this" is the four open items from the previous task:
  1. `find … | xargs rm`, `find -delete` and `$( )` deletes are not checked.
  2. The hook fails open.
  3. OpenCode has no guard.
  4. The user's uncommitted `lessons-learned` edit and a lesson about the hook.
- **Starting state:** `main` = `origin/main` at `adc2557`. The only change was the user's own `lessons-learned/SKILL.md` edit. I checked its 34 added lines before committing them: project tags and provider names only, with no secrets and no people's or customer names.
- **Investigation:**
  - OpenCode 2.2.6. Its installed `@opencode-ai/plugin` types are the 1.x API. The 2.2.7 docs (via Context7) describe 2.x plugins as `export default { id, setup(ctx) }`, registering `ctx.tool.hook("execute.before", …)` and throwing to deny. Plugin files load from `~/.config/opencode/plugins/`.
  - A throwaway probe plugin, run through `opencode debug agents`, showed that 2.2.6:
    - calls `setup`;
    - offers `ctx.tool.hook`, and registration succeeds;
    - puts the project folder in `ctx.location.directory`;
    - runs the process from the home folder;
    - passes `ctx.worktree` as a service object (ERR-012).
  - Lessons-learned "Agent harnesses" and "Windows tooling" were read and followed: a parse check of the edited `.ps1`, Edit instead of shell redirects, LF endings kept.
- **Changes made:**
  - `.agents/skills/ai-slop-guard/scripts/slop_scan.py`:
    - `find`/`fd` with `-delete`/`-exec rm`/`-x rm` are judged by the folders they search, and must be filtered when they search the whole project.
    - `xargs rm` and `… | Remove-Item` are judged by the producing command (`find`, `fd`, `git`, `grep -l`, `ls`, `Get-ChildItem`); an unknown producer is blocked.
    - `$( )`, `@( )`, `<( )` and backticks are checked as commands of their own; single quotes are respected.
    - `bash/sh -c`, `cmd /c`, `powershell/pwsh -Command`, `eval` and `iex` scripts are checked recursively. `-EncodedCommand` is blocked.
    - Heredocs: bodies fed to a shell are checked as commands, bodies fed to `python`/`psql` are read by the rules, text-only ones (`git commit -F -`, `cat > file`) are skipped, and unquoted bodies still have their substitutions checked.
    - `echo … | bash` is checked.
    - Redirect tokens and PowerShell value flags (`-ErrorAction X`) are no longer read as delete targets. A quote left unpaired by the tokenizer (PowerShell `"C:\"`) is stripped (ERR-013).
    - Hook mode fails closed: unreadable input or an internal error gives exit 2 with a "could not check" message.
  - `.agents/skills/ai-slop-guard/opencode/ai-slop-guard.js` (new): an OpenCode plugin with the 2.x `setup` and the 1.x `server` forms. It runs `slop_scan.py --hook` on shell tools, fails closed, and takes overrides from `AI_SLOP_GUARD_PYTHON`/`AI_SLOP_GUARD_SCRIPT`. Only a default export.
  - `.agents/skills/ai-slop-guard/SKILL.md`: the blocked-command rule now covers the plugin and "could not check".
  - `setup-opencode.ps1`: copies the plugin to `~/.config/opencode/plugins/`, backing up an existing copy first.
  - `README.md`:
    - New section "ai-slop-guard: stop AI slop and risky commands": usage, scanner commands, exit codes, a blocks/allows table, what to do when blocked, turning it on in Claude Code and OpenCode, fail-closed, turning it off, testing, limits.
    - Contents entry, install-table row and two troubleshooting rows. The short entry near the top now points to the section.
  - `.agents/skills/lessons-learned/SKILL.md`: the user's earlier uncommitted lessons, plus two new "Agent harnesses" lessons: how to act when the guard blocks, and OpenCode 2.x plugin facts.
  - Outside the repo:
    - `~/.claude/settings.json`: `"onFailure": "block"` on the hook.
    - `~/.config/opencode/plugins/ai-slop-guard.js`: installed copy. The probe plugin was moved out to the scratchpad, so the folder holds only this file.
- **Checks run:**
  - Command corpus (scratchpad `test_hook_cmds.py`): 73 must-block, 51 must-allow and 9 hook cases (including three fail-closed inputs) — PASS. The first run missed `iex "… C:\"` (ERR-013), fixed and rerun.
  - Fixture repo diff scan unchanged at 9 BLOCK and 21 WARN — PASS.
  - Plugin unit test under Node 26 (scratchpad `test_plugin.mjs`) — PASS:
    - 10 cases through both the 2.x and 1.x APIs, with the 2.2.6 context shape;
    - a context whose only path-like value is a service object still allows `git status`;
    - a relative `workdir` resolves against the project;
    - a missing Python fails closed.
  - Live Claude Code fail-closed: with the hook pointed at a missing `python.exe`, `echo` was blocked ("blocking because onFailure is block"). The path was then restored and checked — PASS.
  - The live hook also blocked my own `opencode run` whose prompt text contained `git reset --hard`. That's correct: the prompt is an argument, not text-only. The next test used a command that is harmless even if run.
  - OpenCode starts with the plugin installed (`opencode debug agents` exit 0, from the home folder and from the repo) — PASS.
  - Live OpenCode block in a real session — NOT RUN. The free `opencode/muse-spark-1.2-contributor-free` model is gone, and Hugging Face returned 402 (no inference credits) (ERR-015).
  - `setup-opencode.ps1` parses with 0 errors; its new step was not executed (it asks interactive questions).
- **Errors:** ERR-012 (introduced, resolved before use), ERR-013 (introduced, resolved), ERR-014 (environment, not reproduced), ERR-015 (external service, open).
- **Remaining risks / unverified behavior:**
  - The guard is still pattern-based. Deletes inside Python or Node scripts, `ssh host '…'` and `curl … | sh` installers are not inspected, and MCP and file-edit tools are not covered.
  - The OpenCode tool name and argument names for shell commands in 2.2.6 come from the docs and could not be seen live (the plugin matches `bash`/`shell`/`powershell`/`pwsh`/`cmd` with a `command` string).
  - Fail-closed means a broken Python path blocks every shell command until it is fixed (documented in the README).
- **Outcome:** COMPLETE (local), then committed and pushed at the user's request.

## [2026-12-24] Task: `3d-property-site` skill: build the next 3D property site with few questions

- **User request / acceptance criteria:** go through all old logs and the codebase of the 3D project and make a SKILL.md for future builds that needs little manual work, covering UI/UX, renders, optimisation, efficiency, security and everything else.
- **Starting state:** `main` at `962f3a8`; the user's own uncommitted edit of `lessons-learned/SKILL.md` was left untouched. The finished project (`Business 1`) was only read.
- **Changes made:**
  - `.agents/skills/3d-property-site/SKILL.md` (new): settled defaults, the three moments to involve the owner, build order with "done when", numbers, unattended work, common mistakes.
  - `references/`: `new-building.md`, `renders.md`, `web-performance.md`, `ui-ux.md`, `security-release.md`, `testing.md`.
  - `scripts/new_project.py`: starts a new project from the finished one without its data, passcode, phone number, brochure or logs.
  - `generate-skills-doc.py` (one line) and `docs/SKILLS.md` (regenerated: one new row, counts 279 to 280).
  - Outside the repo: junction `~/.claude/skills/3d-property-site`.
- **Checks run:**
  - Same scenario given to a fresh agent without and with the skill: without, wrong causes for three of six known faults, no heat or memory guard, questions already settled; with it, right causes, commands and only the three questions.
  - Ten decision situations and a paper run against the real code: 18 gaps found and corrected, then a second pass: none left open, 12 smaller points corrected afterwards (that last correction was not reviewed again).
  - `new_project.py` in a scratch folder: PASS (0.3 GB assets and Blender copied in 54 s; refuses a folder with files and one inside the source).
  - In the fresh copy: `npm ci`, `tsc --noEmit`, `vite build`, service tests 31/31 PASS; `build:locked` refuses without a passcode, as intended; `vitest` fails only where a building's data is missing.
  - In the fresh copy through `guard.ps1`, with an old floor plan and map as test data: `make_bedding.py`, `build.py d`, `walk.py d`, `check_plan.py d`, `check_faces.py` PASS.
  - Links, file names and error numbers in the skill resolve; no passcode, phone number or builder name in it: PASS.
  - Claude Code lists the skill; OpenCode 2.2.6 lists it too (310 skills, read from a short-lived `opencode serve`, `/api/skill`): PASS.
- **Not run:** light baking in a fresh copy (3.5 GB of memory free, 5 needed); a complete new building from a real brochure.
- **Errors:** the safety hook refused to delete `scripts/__pycache__` (a wildcard in the path); left there, it is ignored by git.
- **Approval:** the user asked to commit it here, have it in Claude Code and OpenCode, add it to the 3D project's repository too, and push everything to `main`. The waiting `lessons-learned` lessons go in as their own commit.
- **Outcome:** COMPLETE. A copy is kept in the 3D project under `.claude/skills/3d-property-site/`; this one is the original.

## [2026-12-25] Task: Add 3D, design and testing tools, document everything, rebuild the setup from zero

- **User request / acceptance criteria:** make skills for the listed tools (Sculta, Craft Anything, Claude 3D Builds, awesome-design-md, the jailbreaks catalogue, MapAnything, MCP for Blender, Hunyuan3D-2, Poly Haven, Blender) for Claude Code and OpenCode; add a new 3D modelling skill; keep five more projects saved but unused until the user allows them; document every tool, Git link and MCP server; make the repository enough to start again on a new computer.
- **Starting state:** branch `main`, one uncommitted change by the user in `lessons-learned/SKILL.md` (left alone, not part of this work).
- **Changes made:**
  - `.agents/skills/`: nine skills written here (`sculta`, `craft-anything`, `claude-3d-builds`, `awesome-design-md`, `llm-jailbreak-testing`, `map-anything`, `mcp-for-blender`, `hunyuan3d`, `poly-haven`), four of them with a tested script; `saved-for-later` with the five projects to suggest only; 12 `blender-*` skills from EL4CTEO/blender-skills (commit `04fbfe6`, in `skills-lock.json`).
  - `remotion`, `video`, `video-sound-design`: one line each, so Remotion is used only after a yes. `ui-libraries-start-here`: one phrase.
  - `start-from-zero.ps1` (new): installs missing programs, runs both setup scripts, ends with a checklist; `-Check` only looks; `-Extras` adds Blender, Craft Anything and Earshot's models.
  - `setup-opencode.ps1`: `-Yes`, `-Latest`, sources at fixed versions, global `AGENTS.md` when there is none. `setup-claude-code.ps1`: Vercel plugin, safety hook and no-AI-credit setting when missing; works in Windows PowerShell 5.1.
  - `docs/TOOLS.md` (new), `docs/LINKS.md` (new, written by `generate-links-doc.py`), `docs/SKILLS.md`, `README.md`, `links.txt`, `AGENTS.md` (section 15, copied from the live global file).
  - Outside the repository: 22 links in `~/.claude/skills`; Craft Anything 0.7.0 unpacked in `%LOCALAPPDATA%\Programs`. No live Claude Code or OpenCode setting was changed.
- **Checks run:**
  - Setup in an empty test account, Windows PowerShell 5.1: FAIL (ERR-016), then PASS after the fix, 47 checks ok. PowerShell 7 with `-Extras`: PASS, 50 checks ok, 51 s (most programs were already on this computer).
  - `start-from-zero.ps1 -Check` here: PASS. Live settings compared before and after the tests: the same, apart from the new skill links.
  - OpenCode lists all 22 new skills (332 in total); Claude Code has a link for each: PASS.
  - The new scripts and the commands in the nine skills, run on real files: PASS, except those listed under "Not run".
  - Fresh agents on 12 requests for the nine skills and 8 for `saved-for-later`: they found unclear steps and three skills that used Remotion without asking; fixed.
  - Retest by another fresh agent on 3 video requests: it asked before Remotion in both new videos, and didn't ask in a project that already uses it: PASS.
  - Links between the documents, line endings, personal data and keys in new files, `git diff --check`: PASS.
- **Not run:** the `blender-*` skills in Blender; the official Blender connector; MapAnything and Hunyuan3D on this graphics card; Craft Anything's `rebuild`; adding the Blender add-on to a window that is already open; installing the programs on a truly empty Windows; the five saved projects (on purpose).
- **Errors:** ERR-016 to ERR-019.
- **Approval:** nothing was committed or pushed. Changing the live global rules or the skill-list limit is left to the user.
- **Outcome:** COMPLETE, apart from "Not run".

### Follow-up, same day: all Blender skills, the 3D Builds article, descriptions for every skill

- **User request:** add Claude 3D Builds from its article and EL4CTEO's Blender skill; make Claude Code show the description of every skill, or else ask at the start of a session.
- **Changes made:**
  - The other 16 `blender-*` skills, same commit `04fbfe6`, so all 28 are in; `saved-for-later` no longer lists them.
  - `claude-3d-builds`: starting from a photo or sketch, building without a 3D printer, changing a design, link to the article.
  - `skillListingBudgetFraction: 0.08` in the live `~/.claude/settings.json` (the user asked for it), in `setup-claude-code.ps1` and in the checklist (ERR-020). README updated.
- **Checks run:** the 16 folders equal the scanned copy, no internet calls or hidden characters: PASS. Fresh session picks the right skill for 10 of 10 requests: PASS. Setup in two new empty accounts (Windows PowerShell 5.1 and PowerShell 7): PASS, 48 checks ok each. OpenCode lists all 38 skills added today (348 in total): PASS. `start-from-zero.ps1 -Check` here: PASS.
- **Not run:** the `blender-*` skills in Blender (they need 5.2 or newer; 4.5 is on this computer).
- **Outcome:** COMPLETE. Not committed.

### Follow-up, same day: ask at the start instead of showing every description

- **User request:** put the skill list back as it was, to save tokens, and ask at the start of a session instead.
- **Changes made:** `skillListingBudgetFraction` removed from the live settings and the scripts. New skill `pick-skills` with one script: it writes the list of all skills for a Haiku subagent to read, and gives the `SessionStart` hook its question. The hook is in the live `~/.claude/settings.json` (backup kept), in `setup-claude-code.ps1` and in the checklist. README updated.
- **Checks run:** sessions with a real question box: asked first in 4 of 4 work requests; "yes" led to a short fitting list, "no" started the work; a quick question and a scripted run (`claude -p`) weren't asked: PASS. With the live settings, in a real interactive window: asked after 3 s for a work request, not for a quick question: PASS. (Runs through `claude -p`, even with a question box, count as scripted, so the live hook stays quiet there.) Setup in two new empty accounts (Windows PowerShell 5.1 and PowerShell 7): PASS, 48 checks ok each.
- **Cost:** about 160 tokens per new session for the question. A "yes" reads the list on Haiku (about 77,000 tokens there), outside the main chat.
- **Outcome:** COMPLETE. Not committed.

- **Approval, 2026-12-25:** the user asked to commit and push all of the work above, and their own three waiting `lessons-learned` lessons too (as their own commit).

## [2026-12-25] Task: Update four outside skill packs and add their new skills

- **User request / acceptance criteria:** bring the marketing, Matt Pocock, Hugging Face and UI/UX Pro Max packs up to date and add their new skills.
- **Starting state:** `main` at `7402e09`, level with GitHub, nothing uncommitted.
- **Investigation:** every skill compared with its author's newest version. No hidden characters in the new lines; the changed scripts are fixes and additions. The only file of ours in these packs is `video/SKILL.md`.
- **Changes made:**
  - `.agents/skills/` — 73 skills updated: marketing 43 (`52e78c7`), Matt Pocock 19 (`688f28b`), Hugging Face 6 (`a369959`), UI/UX Pro Max 5 (`ec6f956`).
  - `.agents/skills/ea`, `perfect-docs`, `software-factory` — new, from Matt Pocock's in-progress folder, linked in `~/.claude/skills`.
  - `.agents/skills/video/SKILL.md` — the local rule about Remotion put back.
  - `skills-lock.json` — original key order kept. `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md`, `docs/LINKS.md` — versions, counts, and the nine skills kept after their authors moved or removed them.
- **Not added:** five Hugging Face skills under `mcp-skills/` (`hf-jobs`, `hf-sandbox`, `hf-share-trace`, `hf-space-artifact`, `hf-space-static`). They are written for Hugging Face's own MCP server, and three are still drafts.
- **Checks run:**
  - Installed files against the copies that were read, 76 skills — PASS, identical (before the `video` line).
  - Packs' own tests, with a temporary `pytest` outside the repo: `brand` 48, `design` 42, `ui-ux-pro-max` 270 here and 46 in the author's full repo (six files need its root) — PASS; `design-system` 101 passed, 1 failed (ERR-021).
  - Links to missing files — 36 before, 37 now, nearly all to folders in the authors' repos.
- **Errors:** ERR-021.
- **Remaining risks / unverified behavior:** the updated texts were scanned and compared, not each tried in a real task. Skills that need paid keys or a Hugging Face login were not run.
- **Outcome:** COMPLETE. Not committed.

- **OpenCode and Claude Code, 2026-12-25:** OpenCode lists 352 skills, the three new ones included; Claude Code reaches them through junctions.
- **Approval, 2026-12-26:** the user saw the summary of the changes and asked to commit them and push to `main`.

## [2026-12-26] Task: Add six outside skill packs (company, branding, outreach) to OpenCode, Claude Code and the repo

- **User request / acceptance criteria:** every different skill of alirezarezvani/claude-skills except copies, plus the other packs the user had listed (claude-brand-kit, brand-identity-skill, `image-generation` from designskills, the outbound skills of ai-marketing-bench, BrianRWagner's pack), for both tools and this repository.
- **Starting state:** `main` at `5c4e5f0`, nothing uncommitted, 269 folders in `.agents/skills`.
- **Investigation:** 435 skills in claude-skills are 407 different ones (28 names held twice, the folders identical). 20 share a name with a skill already here; none has the same text. 16 of those do the same job and were left out; `brand-guidelines`, `chief-of-staff`, `design-system` and `research` are different skills and got another name. The packs are plugins: 76 skills point into another skill's folder and 47 at files outside any skill, which a plain copy would break.
- **Changes made:**
  - `import-skill-packs.py`, `skill-packs.json` (new) - copy the packs at fixed versions, rename 27, repair the paths, leave out plugin files so that no hook or MCP server is switched on. Only writes over skills it added, never deletes.
  - `.agents/skills/` - 423 new folders (390 + 5 + 1 + 1 + 6 + 20), 40 MB. No existing skill changed.
  - `brand-kit/scripts/render.mjs`, `capture.mjs` - Edge's path (ERR-022). Its npm package `playwright-core` installed in the skill folder (ignored by Git).
  - `.gitignore` - keep the demo logos of `brand-identity-visual`, which sit in folders named `build`.
  - `generate-skills-doc.py`, `docs/SKILLS.md`, `docs/LINKS.md`, `README.md` - the packs, how to start each, how to update.
  - Outside the repository: 423 links in `~/.claude/skills`.
- **Checks run:**
  - Scan of all files for network calls, shell use, deletes, key access, hidden characters, instructions aimed at the agent, and headers that switch on hooks or tools; the findings were read: nothing harmful found.
  - Trial import in a scratch folder first; every kind of changed line read; the installed copy is identical to the trial: PASS.
  - Headers valid for a strict YAML reader, Python and JSON files parse, no link or path broken by the move: PASS (41 links were already broken in the authors' versions).
  - 966 `--help` and `--sample` commands of claude-skills, run in the author's layout and in the new one: same exit code in 965. The other one is a self-check of `agent-memory` that looks for the hook file left out on purpose.
  - `brand-kit`: sample moodboard (JPG and PDF) made with Edge, looked at: PASS. `brand-identity-visual`: `brand.py check`: PASS.
  - Claude Code: 423 links, skills offered in a running session: PASS. OpenCode 2.2.6 (`opencode api GET /api/skill`): 772 skills, all 423 new ones: PASS. `start-from-zero.ps1 -Check`: PASS.
- **Not run:** the skills in real tasks; `image-generation` (needs a paid key); tools that need accounts (Jira, Stripe, cloud, BrowserStack); `npm install` for `social-card-gen`.
- **Not added:** emelia-io (paid platform) and the two brand packs of youssefjalloul and oakoss (no longer maintained), as the user's list says; personas, slash commands and hooks of claude-skills.
- **Errors:** ERR-022, ERR-023, ERR-024.
- **Remaining risks:** the texts were scanned, not each read in full. Several new skills overlap with others here (code review, LinkedIn, SEO, landing pages), so the agent may pick a different one than expected; name the skill to be sure.
- **Outcome:** COMPLETE. Not committed.

## [2026-12-26] Task: Short skill list and start question for OpenCode; two `.skill` files

- **User request / acceptance criteria:** fix ERR-024 and make OpenCode work like Claude Code (ask at the start whether to go through all skills); say what youssefjalloul and oakoss offer; add the user's `cold-outreach-pitch` and `BeHuman` files, the second only if it isn't a copy.
- **Starting state:** the skill packs of the entry above, not committed.
- **Investigation:** a probe plugin in a scratch project recorded what OpenCode 2.2.6 sends. The skill list is one `<available_skills>` block in the system text: 303,094 characters for 736 skills, because each one is wrapped in tags with its ID twice. A plugin's `session` `context` hook may change it per request.
- **Changes made:**
  - `.agents/skills/pick-skills/opencode/pick-skills.js` (new) - sends names instead of descriptions (three skills the global rules point to keep theirs) and adds the question. A helper whose task starts with `pick-skills:` gets every description. No setting or permission changed.
  - `pick-skills.test.mjs` (new), `pick-skills/SKILL.md` - tests, and the OpenCode steps.
  - `setup-opencode.ps1`, `start-from-zero.ps1`, `README.md`, `docs/TOOLS.md`, `generate-skills-doc.py`, `docs/SKILLS.md` - install, check and describe it.
  - `.agents/skills/cold-outreach-pitch/` (new) - the user's file, unchanged; linked into `~/.claude/skills`.
  - Outside the repository: `~/.config/opencode/plugins/pick-skills.js`.
- **Not added:** `BeHuman` (`be-human`). It isn't a copy of the new `behuman`, but `humanizer`, already here, comes from the same Wikipedia guide and has its rules, except a minor one about varying words.
- **Checks run:**
  - `node --test .agents/skills/pick-skills/opencode/pick-skills.test.mjs` - PASS, 5 of 5.
  - Request recorded with the plugin: skill list 14,209 characters, the global rules still complete - PASS.
  - Real runs with two free models (`nemotron-3.5-super-vl-free`, `deepseek-v4.1-flash-free`): a work request asked the question first; "yes" started one helper and returned 6 and 7 skills, the listed names all exist; a quick question was answered without asking - PASS. First call: 18,551 and 19,667 tokens in all.
  - `opencode run` can't show a question: OpenCode cancels it and the work goes on - PASS.
  - `start-from-zero.ps1 -Check` - PASS. `setup-opencode.ps1` parses; it was not run.
- **Not run:** the question in the OpenCode window itself, answered by hand.
- **Errors:** ERR-024 (resolved), ERR-025.
- **Outcome:** COMPLETE. Not committed.

- **Correction, 2026-12-26:** `BeHuman` was left out for overlapping with `humanizer`, but the user had asked to skip it only if it was a copy, which it isn't. Added unchanged as `.agents/skills/be-human/` and linked into `~/.claude/skills`. The user decided to leave out oakoss and youssefjalloul. Not committed.
- **Later the same day:** the user chose to keep only `humanizer`, so `be-human` was removed again from the repository and OpenCode; its link in `~/.claude/skills` lies outside the project, so the guard leaves that delete to the user. The user then asked to push everything to `main`.

## [2026-12-26] Task: Update every older outside skill to its author's newest version

- **User request / acceptance criteria:** update all skills that have a newer version, for this repository, OpenCode and Claude Code, then push to `main`.
- **Starting state:** `main` at `5f296fa`, level with GitHub, nothing uncommitted. OpenCode lists 777 skills.
- **Investigation:** every skill was matched with the author's commit it came from, which separates the author's changes from ours. The marketing, Matt Pocock, Hugging Face, Blender, founder, hallmark, 3dviz, lemo-opuscar, elayadesign, sound and six imported packs are already the newest. The changed lines of the others were read or scanned for network calls, downloads, deletes, key access, hidden characters and instructions aimed at the agent: nothing harmful found, no skill held back.
- **Changes made:** 88 skills updated.
  - `.agents/skills/`, 55 skills: `humanizer` 4.0.0 to 5.0.2 (`772ddef`), `impeccable` 4.11.1 to 4.13.21 (`baf94cc`), Emil Kowalski 20 (`82d613b`), Google Stitch 13 (`5f0a59a`), Figma 13 (`e72fb1f`), caveman 5 (`95227c7`), `ui-ux-pro-max` (`320c80e`), `agent-browser` (`335ab46`).
  - Folders ignored by Git, 33 skills: Addy Osmani 24 (`702dac3`), Anthropic 6 (`719bc4d`), MLflow 3 (`5ca5553`, by `git pull --ff-only`). Hook and plugin files in these folders were not updated.
  - New: `accessibility-engineering`, part of the Addy Osmani folder, linked into `~/.claude/skills`.
  - Removed because the authors removed them: `caveman-learn/CLAUDE.md`, `impeccable/reference/foundations.md`, three files of `claude-api`.
  - `setup-opencode.ps1` - a new computer gets the same versions of the three folders.
  - `skills-lock.json` (28 entries, with the commit), `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md`, `docs/LINKS.md`; `generate-links-doc.py` no longer lists the GitHub CLI manual as a repository.
- **Our edits kept:** the Remotion rule in `remotion`, the names `emil-prototype` and `stitch-*`. New: links between the Stitch skills point at the renamed folders. `video` and `real-sfx` needed no update.
- **Left out:** humanizer's Codex plugin files and its second copy of the skill. Not added: `fix-layout-shift`, `interrupt-ui`, `ui-research` (Emil Kowalski), `figma-add-prototyping` (Figma).
- **Checks run:**
  - Installed files against the authors' newest version, 142 skills - PASS: 131 identical, 11 differ only by the edits and files named above.
  - Headers of all 748 `SKILL.md` read with a strict YAML reader - 747 PASS; `real-sfx` fails, as before (unchanged, both tools load it).
  - Python, JS, JSON, YAML and shell files parse - PASS. Links to missing files: 172 before, 166 now, none new.
  - `skills-lock.json`: 213 of 214 hashes match the folders; `video` has our rule.
  - Claude Code: 744 entries, no broken link - PASS. OpenCode (`opencode api GET /api/skill`): 778 skills, the same 777 and the new one, with the new texts - PASS.
  - `node --test .agents/skills/pick-skills/opencode/pick-skills.test.mjs` 5 of 5, `start-from-zero.ps1 -Check`, `git diff --check` - PASS.
  - `slop_scan.py`: 32 candidates, all read. The two marked BLOCK are empty `catch` blocks in impeccable's launcher; they only skip an unreadable Codex settings file in a read-only check, so the author's code stays.
- **Not run:** the authors' own tests and scripts, impeccable's helper program, the skills in real tasks, `setup-opencode.ps1` with the new versions.
- **Errors:** ERR-026.
- **Remaining risks:** the first use of `impeccable` downloads the author's new helper program (checksum checked). `claude-api` now prefers Anthropic's hosted agents, which cost extra. Image generation in the Figma skills uses Figma AI credits.
- **Outcome:** COMPLETE.

## [2026-12-26] Task: Add Emil Kowalski's three new skills

- **User request / acceptance criteria:** add `fix-layout-shift`, `interrupt-ui` and `ui-research`, push them, and have them in OpenCode and Claude Code too.
- **Starting state:** `main` at `615ec72`, level with GitHub, nothing uncommitted.
- **Changes made:**
  - `.agents/skills/` - the three skills with `npx skills add`, commit `82d613b`, the same version as the author's other skills here.
  - `skills-lock.json` - three entries. The installer reorders the whole file, so the old order was restored.
  - `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md` - lists and counts.
  - `~/.claude/skills` - three junctions, like the others.
- **Checks run:** all three read in full, except the catalog of `fix-layout-shift`, which was scanned for commands and links: instructions only, no scripts. Files identical to the author's - PASS. Claude Code lists them - PASS. OpenCode (`opencode api GET /api/skill`) lists them - PASS. `pick-skills` tests 5 of 5, `git diff --check` - PASS.
- **Not run:** the skills on a real app.
- **Errors:** None encountered.
- **Note:** `fix-layout-shift` starts Google Chrome in its example. Text kept as the author wrote it; the rule to use Microsoft Edge comes first.
- **Outcome:** COMPLETE.

## [2026-12-26] Task: New skill `production-ready`

- **User request / acceptance criteria:** turn a list of 32 "make my app production ready" prompts into a proper global skill: sorted into now, before launch, and only when a number calls for it; each item with when it applies, how to prove it and when to skip it; handing off to `ship-gate` and `ai-slop-guard`. Test it, link it into Claude Code, commit and push to `main`.
- **Starting state:** `main` at `c24d5b7`, level with GitHub, nothing uncommitted.
- **Investigation:**
  - About 26 of the 32 items are already mentioned in seven existing skills (keyword search). Missing: Brotli, page transitions, horizontal scaling, stateless servers, load balancing, circuit breakers.
  - `ship_gate_scanner.py` on a sample FastAPI app with planted faults found the SQL injection and the weak password hash. It has no check for forged or repeated payment webhooks, access to another customer's record, missing timeouts, or cookies without flags, and it skipped the plain JavaScript page. Without `--no-interactive` it counts every unanswered question as a failure.
  - Ten plans written by agents without the skill (6 strong model, 4 small; sample invoice app, photo site, new gym app): the app's planted holes were found and scaling was left out. Missing: a proof for each item, numbers for the "later" items, `ship-gate`, and a record for the next session. The skill is built round those four, not round advice agents already follow.
- **Changes made:**
  - `.agents/skills/production-ready/SKILL.md` - facts, scan plus five checks the scanner lacks, one table (item, stage, why, proof, state), order of work.
  - `.agents/skills/production-ready/references/items.md` - 42 items with when they apply, the proof and the skip reason. The numbers (p95 500 ms, CPU 70%, 200 rows) are starting points chosen here, not standards.
  - `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md` - lists and counts (751 skills).
  - `~/.claude/skills/production-ready` - junction, like the others.
- **Checks run:**
  - With the skill, 6 runs - every open row had a proof; found by itself from "mere app ko production ready bana do"; asked for a quick "yes, it's ready", the line to read out named all three unproved items (without the skill, one).
  - One of the 6 put the backup 12th on an app with live data. Order rule added; also: judge scanner findings by the app's facts, release new password hashes in two steps, and only needed rows when no list was given. 3 more runs, small model - PASS, backup first each time.
  - `skill_security_auditor.py` - PASS. `slop_scan.py` - 0 findings. `pick-skills` tests 5 of 5. `git diff --check` - PASS. OpenCode lists 782 skills, the new one among them.
  - `skill_validator.py` - 33 of 100: it wants a README, a `scripts` folder and 100 lines. Not followed; the skill needs none of them.
- **Not run:** the skill through a whole build or a real launch; OpenCode with its own models.
- **Errors:** ERR-027, ERR-028.
- **Outcome:** COMPLETE.

## [2026-12-26] Task: Instagram skills, Hairline, and the useful parts of Unslop in `ai-slop-guard`

- **User request / acceptance criteria:** add Hairline to the UI libraries guide; put anything unique from Unslop into `ai-slop-guard`; also add `Jakeschincariol/instagram-agent-skill`. Commit and push to `main`.
- **Starting state:** `main` at `55756d9`, level with GitHub, nothing uncommitted.
- **Investigation:**
  - Unslop (`7b01aa9`, CC BY 4.0) read in full and compared with the guard's UI cards. Four gaps were tested with the guard as it was, one run each, small model:
    - a designed page with five small tells: brand colour, font and layout were replaced - FAIL.
    - Arabic page: `+12%` and `-1` drawn with the sign on the wrong side - FAIL. Japanese page: fake italic, Latin font first - FAIL.
    - picture prompt for a landing page: concrete and without the usual glowing robots - PASS, so Unslop's picture rules were not added.
  - On one very bad dashboard, `ai-slop-guard`, Unslop and `impeccable` all removed the tells; Unslop made up month names and amounts. So Unslop itself is not installed.
  - Instagram pack (`d03c56b`, MIT): all 13 skills and 6 scripts read. No network, no login, nothing posted, no hidden characters. `skill_security_auditor.py` - PASS for all 13. Two faults found by running the scripts: ERR-029, ERR-030.
- **Changes made:**
  - `.agents/skills/ai-slop-guard/references/ui-visual.md`, `SKILL.md` - decide repair, redo or nothing before touching an existing screen; mixed number formats as a tell.
  - `.agents/skills/ai-slop-guard/references/non-latin-scripts.md` - new card for Arabic, Persian, Urdu, Hebrew, Chinese, Japanese and Korean. Reworded, with credit to the author.
  - `.agents/skills/ui-libraries-start-here/SKILL.md` - Hairline row; Unslop under "Not installed" with the reason.
  - `.agents/skills/ig-*` (13) and `skills-lock.json` - with `npx skills add`. The installer reorders the lock file, so the old order was restored: 13 entries added, none changed. Two local fixes in the scripts, marked `Local fix`.
  - `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md` (764 skills), `links.txt`, `docs/LINKS.md` - lists and counts.
  - `~/.claude/skills` - 13 junctions, like the others.
- **Checks run:**
  - The same tasks with the new text, small model: designed page, 3 runs, colours, font and layout kept each time - PASS. The first two missed `640.00` next to `410`; after the number rule, the third fixed it - PASS. Arabic, 2 runs, signs right - PASS; the first left the page too wide for a phone, so the repair rule now names that check, and the second fits - PASS. Japanese - PASS. Very bad dashboard, larger model: still redesigned - PASS.
  - The six Instagram scripts with "₹", Hindi and family emoji, run as the skills say - PASS.
  - `pick-skills` tests 5 of 5, `git diff --check`, card links - PASS. `slop_scan.py` - 0 BLOCK, 1 WARN (`noqa` on a late import, the author's code, read and kept).
  - OpenCode lists 795 skills, the 13 new ones among them - PASS. Claude Code lists them - PASS.
- **Not run:** the Instagram skills on a real account; Hairline in a project; the new card on Hebrew, Chinese or Korean; a native reader's check of the Arabic and Japanese; OpenCode's own models.
- **Errors:** ERR-029, ERR-030.
- **Remaining risks:** few runs per task. `npx skills update` replaces the Instagram scripts, so the `Local fix` lines must be put back. The pack's hook and caption scores are the author's rules of thumb.
- **Outcome:** COMPLETE.

## [2026-12-26] Task: Blender Anything, Immersive Section, Explainer Video, Pixelcore and SleepyToken

- **User request / acceptance criteria:** add these five projects.
- **Starting state:** `main` at `76967fb`, level with GitHub, nothing uncommitted.
- **Investigation:** all five downloaded to a scratch folder and checked before installing. Instructions and READMEs read in full; scripts searched for network calls, started programs and deletions, and the flagged lines read. No hidden characters. `skill_security_auditor.py`: PASS for Immersive Section, WARN for Blender Anything (it removes its own old output files), FAIL for Explainer Video and Pixelcore. The flagged lines read there start ffmpeg, Node and the browser, or match text; no harmful code seen. SleepyToken's Windows program has the same SHA-256 in npm and in the GitHub release.
- **Changes made:**
  - `.agents/skills/blender-anything` (`6b7f379`), `immersive-section` (`ff352f7`), `explainer-video` (`e01d841`), `pixelcore` (`8c77ab4`) and `skills-lock.json` - with `npx skills add`; same files as the checked copies. The lock file's old order was restored: 4 entries added, none changed. Each skill keeps its author's `LICENSE`.
  - `pixelcore/scripts/harness.mjs` - two `Local fix` lines (ERR-031). `explainer-video/SKILL.md` and `blender-anything/SKILL.md` - a `Local note` each (ERR-032; Blender 4.5.10).
  - `README.md`, `docs/TOOLS.md`, `generate-skills-doc.py`, `docs/SKILLS.md` (768 skills), `links.txt`, `docs/LINKS.md`.
  - Outside the repository: 4 junctions in `~/.claude/skills`; Explainer Video's engine in `~/.cache/doorlessai/explainer-video`; `sleepytoken@1.1.0` with npm, and `~/.sleepytoken/config.toml`. The user then decided to keep SleepyToken unused for now, so every agent is switched off there until they ask.
- **Checks run:**
  - Blender Anything: its 32 tests - PASS. Sample courtyard solved, built and rendered in Blender 4.5.10; two views compared with the filmed frames by eye, shapes line up - PASS.
  - Explainer Video: layout check in both shapes - PASS. A 20 s sample film with voice, 1920x1080, in Edge - PASS after ERR-032. Loudness -15.7 LUFS, not the promised -14.
  - Pixelcore: self-check, 0 failed; first page photographed in Edge through the Claude Code link - PASS after ERR-031.
  - SleepyToken: `status`, `config`, `run --help` - PASS. No night and no dry run started.
  - `pick-skills` tests 5 of 5, `git diff --check`, no keys or private details in the new files - PASS. OpenCode lists 799 skills, the 4 new ones among them; Claude Code lists them - PASS.
  - `slop_scan.py` - 118 BLOCK, 48 WARN. All BLOCK are the author's code in Pixelcore: 116 `any` types in comments and 2 empty catches around browser features. Kept, so that updates stay easy.
- **Not run:** Blender Anything on a real phone video; Immersive Section on a page; Pixelcore beyond its plain first page; Explainer Video with its own topic; a SleepyToken night.
- **Errors:** ERR-031, ERR-032.
- **Remaining risks:** SleepyToken has no sandbox on Windows. A live Pixelcore page can start slowly for visitors on Windows. `npx skills update` removes the local notes and fixes. Pixelcore adds 17 MB to the repository.
- **Outcome:** COMPLETE. The user approved the commit and push to `main`.

## [2026-12-26] Task: Karpathy's four rules, and Hindsight saved for later

- **User request / acceptance criteria:** add `multica-ai/andrej-karpathy-skills`; then "add all things, make sure everything is there". Keep `hindsightai/hindsight`, but don't use it until asked.
- **Starting state:** `main` at `76967fb`; the five-project task above not committed yet.
- **Investigation:** Karpathy project read in full at `2c60614`. MIT by its README, `plugin.json` and `SKILL.md`; no licence file. `karpathy-coder` already held the same rules, but `AGENTS.md`, which is always on, had nothing on simplicity. First only the missing points were added, reworded; the user then asked for everything. Hindsight: README and repository facts read, nothing run.
- **Changes made:**
  - `AGENTS.md` here and `~/.config/opencode/AGENTS.md` - new section 16 with all four rules word for word, in place of the shorter part.
  - `.agents/skills/karpathy-guidelines` and `skills-lock.json` - the skill, with the project's examples, `CLAUDE.md`, READMEs and Cursor rule. Left out: only its plugin packaging files. Junction in `~/.claude/skills`.
  - `.agents/skills/saved-for-later/SKILL.md`, `docs/TOOLS.md` - Hindsight, not installed, only when the user asks by name.
  - `README.md`, `generate-skills-doc.py`, `docs/SKILLS.md`, `links.txt`, `docs/LINKS.md`.
- **Checks run:** every line of the original `CLAUDE.md` found in `AGENTS.md`, with only the four headings renumbered; both `AGENTS.md` files identical; copied files same as the originals; `git diff --check` - PASS. OpenCode lists the new skill - PASS.
- **Not run:** a before-and-after test of how agents behave with the rules.
- **Errors:** None encountered.
- **Outcome:** COMPLETE. The user approved the commit and push to `main`.
