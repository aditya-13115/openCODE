# openCODE — OpenCode AI Engineering Workspace

A Windows-first, reusable OpenCode workspace that brings together AI engineering skills, structured agent workflows, and specialist tools for software development, AI/ML, LLM applications, evaluation, and browser automation.

The repository keeps selected skills in `.agents/skills/`, a portable OpenCode configuration template (`opencode.jsonc.example`), and PowerShell setup scripts at the repository root that download the required source repositories and can install OpenAgents agents, commands, and context into the current Windows user's global OpenCode configuration.

> **Important:** Commit `opencode.jsonc.example`, not a machine-specific active configuration. The active user configuration is normally `%USERPROFILE%\.config\opencode\opencode.jsonc`. Never commit API keys, `.env` files, tokens, local logs, or other secrets.

## Contents

- [Start from zero on a new computer](#start-from-zero-on-a-new-computer)
- [What's included](#whats-included)
- [How plugins, skills, agents, commands, and context differ](#how-the-components-differ)
- [Repository layout](#repository-layout)
- [Quick start on Windows](#quick-start-on-windows)
- [Configuration explained](#configuration-explained)
- [Using the workspace](#using-the-workspace)
- [Using the same setup in Claude Code](#using-the-same-setup-in-claude-code)
- [ai-slop-guard: stop AI slop and risky commands](#ai-slop-guard-stop-ai-slop-and-risky-commands)
- [Updating skills and source repositories](#updating-skills-and-source-repositories)
- [Troubleshooting](#troubleshooting)
- [Security and licensing notes](#security-and-licensing-notes)
- [Upstream projects](#upstream-projects)

## Start from zero on a new computer

Open PowerShell and paste:

```powershell
winget install --id Git.Git -e
```

Open a **new** PowerShell window, go to the folder where you keep projects, and paste:

```powershell
git clone https://github.com/aditya-13115/openCODE.git
cd openCODE
Set-ExecutionPolicy -Scope Process Bypass -Force
.\start-from-zero.ps1
```

It installs the missing programs, then sets up OpenCode and Claude Code with every skill, MCP server, plugin, rule and the safety guard. It ends with a checklist. If a program "still isn't found", open a new window and run it again: it skips what is done.

Then do the parts no script can do:

1. Sign in: `claude`, `opencode auth login`, `gh auth login`, `vercel login`, `render login`, and `/mcp` in Claude Code for Figma and Hugging Face.
2. Add your keys: [Keys](docs/TOOLS.md#keys).
3. Copy what isn't in this repository (project folders, `.env` files, Claude's memory, the sound library): [the list](docs/TOOLS.md#not-in-this-repository).

| Command | What it does |
|---|---|
| `.\start-from-zero.ps1` | Installs and sets up what is missing. Never deletes |
| `.\start-from-zero.ps1 -Extras` | Also Blender, Craft Anything and Earshot's listening models (about 2 GB) |
| `.\start-from-zero.ps1 -Check` | Only looks, and lists what is missing with the command that fixes it |

Every program, MCP server, plugin and key: [`docs/TOOLS.md`](docs/TOOLS.md). Every link: [`docs/LINKS.md`](docs/LINKS.md).

## What's included

**Full list of all skills, with links and how to use them: [`docs/SKILLS.md`](docs/SKILLS.md).** Regenerate it with `python generate-skills-doc.py .` after adding or removing skills.

**Every tool, MCP server, plugin and key: [`docs/TOOLS.md`](docs/TOOLS.md). Every link: [`docs/LINKS.md`](docs/LINKS.md)** (regenerate with `python generate-links-doc.py .`).

**Doing UI work? Start with [`ui-libraries-start-here`](.agents/skills/ui-libraries-start-here/SKILL.md).** It maps each UI task to a library (shadcn/ui, Tailwind, Lucide, Leonardo, Excalidraw, tldraw, Rough.js, rembg and more) or to the right design skill, with links, install commands and licences. It is a skill, so agents read it on their own before picking a library.

**Need a 3D model, a brand's look, or a copy of a page to compare?** See [3D and design tools](#additional-skills-3d-and-design-tools): skills for Sculta, Claude 3D Builds, Blender modelling, Poly Haven, Hunyuan3D, MapAnything, Craft Anything, awesome-design-md and jailbreak testing. Tools kept for another day are in [`saved-for-later`](.agents/skills/saved-for-later/SKILL.md).

**Making or sound-designing a video? [`video-sound-design`](.agents/skills/video-sound-design/SKILL.md)** asks for the music track and use case first, times the animation and effects to the beat, places real CC0/CC-BY recordings with `real-sfx`, checks every sound with Earshot, and delivers the MP4, a separate SFX WAV and a cue report. See [Sound design for videos](#additional-skills-and-tools-sound-design-for-videos).

**Lessons we fixed together: [`lessons-learned`](.agents/skills/lessons-learned/SKILL.md)** holds the fixes, conventions and decisions verified with the user across every project: UI/UX patterns (themed dropdowns, hover descriptions, phone/iPad, sidebars), modular backends (one file per endpoint), APIs and rate limits, jobs, data, testing, Render deploys and Windows tooling. Agents read it before planning work and add to it when a new fix is verified and the user agrees ([`AGENTS.md`](AGENTS.md) section 14). It was written for this workspace.

**Making an app production ready: [`production-ready`](.agents/skills/production-ready/SKILL.md)** turns that request, or a long best-practice list, into one table: what to do now, what before launch, what only when a measured number calls for it, and what to skip. Each item has a reason from the app's own facts and a proof, and counts as done only when the proof was seen. It runs the `ship-gate` scanner, adds five checks that scanner doesn't have (another customer's record, forged or repeated webhooks, timeouts, cookie flags, user text on the page), and uses the `ai-slop-guard` cards while fixing. It was written for this workspace.

**Stopping AI slop: [`ai-slop-guard`](.agents/skills/ai-slop-guard/SKILL.md)** covers the ways AI coding most often goes wrong: silenced checks, swallowed errors, broken access control, destructive commands, template UI, missing accessibility and false "done" reports. It has a reference card for each area (UI, UX, frontend, backend, databases, infrastructure, security, mobile, agent process), drawn from a [research report](.agents/skills/ai-slop-guard/references/research-report.md). It also has two scripts that use only the Python standard library: `slop_scan.py` scans a diff or a single command, and `contrast.py` checks WCAG contrast. The same scanner runs as a **guard** before every shell command, through a Claude Code hook and an OpenCode plugin. It blocks risky deletes, `git reset --hard`, force pushes, database resets and `terraform destroy` before they run. See [ai-slop-guard: stop AI slop and risky commands](#ai-slop-guard-stop-ai-slop-and-risky-commands) for how to use it, turn it on and off, and what to do when it blocks something.

| Project | What it provides | How this workspace uses it |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | Development workflows such as brainstorming, planning, systematic debugging, test-driven development, and code review. | Loaded as an OpenCode V2 plugin through the `plugins` array. OpenCode manages the Git-backed plugin installation; a separate local clone is not required. |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Engineering, architecture, debugging, planning, product thinking, testing, and writing skills. | Selected skill copies are stored under `.agents/skills/` and tracked with `skills-lock.json`. |
| [huggingface/skills](https://github.com/huggingface/skills) | Hugging Face Hub, datasets, model training, Spaces, evaluation, inference, and deployment workflows. | Selected skill copies are stored under `.agents/skills/`. Some workflows require the `hf` CLI, authentication, cloud permissions, or extra Python packages. |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Production-oriented engineering workflows for TDD, specification-driven development, security, performance, observability, documentation, and review. | Cloned locally by the setup script; its `skills/` folder is configured as an additional skill source. |
| [mlflow/skills](https://github.com/mlflow/skills) | MLflow onboarding, trace analysis, agent debugging, tracing instrumentation, evaluation/scorers, and metrics. | Cloned locally by the setup script; the repository root is configured as a skill source. Some workflows require MLflow, a reachable tracking server, data, or credentials. |
| [anthropics/skills](https://github.com/anthropics/skills) | Examples for frontend design, web-app testing, MCP building, skill creation, and document workflows. | Cloned locally by the setup script; its `skills/` folder is configured as an additional skill source. Review individual upstream license terms before redistributing files. |
| [remcocats/opencode-agents](https://github.com/remcocats/opencode-agents) | Primary agents, specialist subagents, slash commands, context/standards, and optional plugins/tools. | Cloned locally by the setup script. The script can copy `.opencode/agent`, `.opencode/command`, and `.opencode/context` into the user's global OpenCode configuration. Optional plugins and tools are not installed automatically. |

### Additional skill/tool: Agent Browser

The selected `.agents/skills/` snapshot also includes the `agent-browser` skill from [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser). The skill contains instructions for an AI agent; it is **not** the browser automation executable.

To use the CLI, install it separately:

```powershell
npm install -g agent-browser
agent-browser install
agent-browser open https://example.com
agent-browser snapshot
agent-browser close
```

### Additional skill: Humanizer

`.agents/skills/humanizer/` holds the `humanizer` skill from [blader/humanizer](https://github.com/blader/humanizer) (MIT, v5.0.2, commit `772ddef`). It rewrites AI-sounding prose so it reads like the writer without changing what it says. Run it with `/humanizer`. It was installed with `npx skills add blader/humanizer` and is tracked in `skills-lock.json`. The skill is the upstream repository, so the folder also contains the upstream README, changelog, `.github/` files and validation script. Its Codex plugin files and the second copy of the skill in `skills/humanizer/` are left out; remove them again if `npx skills update` brings them back.

### Additional skills: Caveman

`.agents/skills/` holds all 22 skills from the `skills/` folder of [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) (Apache-2.0, commit `95227c7`). They were installed with `npx skills add JuliusBrussee/caveman --skill '*' --agent opencode -y` and are tracked in `skills-lock.json`, so `npx skills update` refreshes them. `--agent opencode` writes only to `.agents/skills` and does not create a project `.claude/` folder. Claude Code reaches the skills through the global junctions from `setup-claude-code.ps1`.

| Group | Skills | Needs |
|---|---|---|
| Terse reply voice | `caveman`, `ultracave`, `megacave` | Nothing. `ultracave` and `megacave` start only when typed. Say `stop caveman` to end the voice. |
| Workflow skills | `cavecrew`, `caveman-commit`, `caveman-explore`, `caveman-help`, `caveman-optimize`, `caveman-review`, `investigate-first`, `lean-build`, `migration`, `safe-refactor`, `surgical-patch`, `verify-and-stop` | Nothing extra, except `cavecrew`: it delegates to the `cavecrew-*` subagents in the upstream `agents/` folder, which are not installed. |
| Caveman tooling | `caveman-compress`, `caveman-discover`, `caveman-evidence-review`, `caveman-learn`, `caveman-manage`, `caveman-setup`, `caveman-stats` | The caveman CLI, its hooks, Caveman Cloud, or Python. `caveman-compress` sends the chosen file's text to a model provider and overwrites it (with a backup). `caveman-setup` routes an app's LLM calls through the Caveman Cloud gateway. |

### Additional skills: Marketing

`.agents/skills/` holds all 53 skills from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT, commit `52e78c7`). They cover CRO, copywriting, SEO, analytics, paid ads, email, pricing, launches, sales and growth. They were installed with `npx skills add coreyhaines31/marketingskills --skill '*' --agent opencode -y` and are tracked in `skills-lock.json`. Claude Code reaches them through junctions in `~/.claude/skills`.

- Several names are generic (`image`, `video`, `ads`, `schema`, `launch`, `pricing`, `events`, `social`), and the model can invoke all 53 when a request matches their descriptions.
- `reverse-engineer-marketing/scripts/teardown.mjs` is a Node script the skill runs to research a competitor through public sources (Wayback Machine, SEC, job boards, ad libraries). It writes CSV only when given `--out`, and reads `GITHUB_TOKEN` or `SCRAPECREATORS_API_KEY` from the environment when set.
- Some skills link to third-party tools with `?ref=marketingskills` referral tags, and reference integration docs in the upstream `tools/` folder, which is not installed.

### Additional skills: Founder

`.agents/skills/` holds all 11 `founder-*` skills from [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) (MIT, commit `fd9385b`): `founder-board`, `founder-brand`, `founder-cfo`, `founder-competitors`, `founder-consumer`, `founder-launch`, `founder-marketing`, `founder-offer`, `founder-ops`, `founder-plan`, `founder-pricing`. They were installed with `npx skills add Jakeschincariol/founder-skill --skill '*' --agent opencode -y` and are tracked in `skills-lock.json`. Claude Code reaches them through junctions in `~/.claude/skills`.

- `founder-cfo`, `founder-consumer`, `founder-pricing` and `founder-plan` ship Python scripts (standard library only, local file I/O). `founder-plan/compile.py` imports `../founder-cfo/unit_economics.py`, so keep the skills side by side.

### Additional skills: Instagram

`.agents/skills/` holds all 13 `ig-*` skills from [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) (MIT, commit `d03c56b`), installed with `npx skills add Jakeschincariol/instagram-agent-skill --skill '*' --agent opencode -y` and tracked in `skills-lock.json`. Claude Code reaches them through junctions in `~/.claude/skills`. They only write text: none of them logs in, posts, comments or sends messages.

| You want | Use |
|---|---|
| A Reel: three scored hooks, the script, the on-screen text and its timing | `/ig-reel` |
| The Reels that are working in your niche, ranked against each account's own normal | `/ig-viral` |
| A caption, with the part the feed shows before "more" | `/ig-caption` |
| A carousel, or today's Stories | `/ig-carousel`, `/ig-story` |
| Your profile scored out of 100, or a review of past posts | `/ig-profile`, `/ig-audit` |
| The week's plan, or one long video turned into a week of posts | `/ig-plan`, `/ig-repurpose` |
| Comments, replies and direct messages to send yourself | `/ig-comment`, `/ig-reply`, `/ig-dm` |
| A draft that sounds less like AI, with a score | `/ig-human` |

- **Start with your voice:** give the agent three of your own Reels or captions and say "write my voice.md from these". It is saved in `~/.claude/instagram/`, outside this repository, and the other skills read it.
- **Local fixes in six scripts:** they now read and print UTF-8, because on Windows a "₹" in a hook or caption stopped them. `ig-human` also keeps the hidden joiners that Hindi, Persian and family emoji need. After `npx skills update`, put the lines marked `Local fix` back.
- The skills call `python3`; use `python` where that name doesn't exist. The scores are the author's own rules of thumb, not Instagram's.

### Additional skill: Lemo-Opuscar

`.agents/skills/lemo-opuscar/` holds the `lemo-opuscar` skill from [lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (commit `3a7132b`; code MIT, Markdown CC BY-NC 4.0, see the upstream `LICENSE`). It directs short films rendered in code in one of 99 styles. It was installed with `npx skills add lemomo-ai/lemo-opuscar --skill lemo-opuscar --agent opencode -y` and is tracked in `skills-lock.json`. Claude Code reaches it through a junction in `~/.claude/skills`.

- Only the small skill entry point is stored here. On first use, `scripts/setup.sh` sparse-clones the style library into `~/lemo-opuscar` (override with `LEMO_OPUSCAR_HOME`), and `setup.sh deps` installs npm packages, a headless Chromium and a Python `.venv` inside that folder.
- Needs Node 20+, ffmpeg 7+ and Python 3.11+ (or uv). Styles marked ✦ also need an image generator.
- Upstream `tools/directory/SKILL.md` (same name) was not installed: it is the unbuilt template for the plugin-directory edition, which bundles the library instead of downloading it. Details and every `setup.sh` command: [`docs/SKILLS.md`](docs/SKILLS.md#lemomo-ailemo-opuscar-1).

### Additional skills: Explainer videos and pixel art

| You want | Skill | Project | Needs |
|---|---|---|---|
| An animated explainer with voice, captions and sound, in one of 133 ready styles, or a thumbnail | `explainer-video` | [explainer-video](https://github.com/doorlessai/explainer-video) (MIT, `e01d841`) | The engine below, Node, FFmpeg, Edge |
| Pixel art: a still, a loop, a small game, a character or a game screen | `pixelcore` | [Pixelcore](https://github.com/xikhar/pixelcore) (MIT, `8c77ab4`) | Node 22+, Edge; FFmpeg for MP4 and GIF |

- **Explainer Video's engine** (about 520 MB) is not stored here. Once per computer, in Git Bash:

  ```bash
  D="$HOME/.cache/doorlessai/explainer-video"
  git clone https://github.com/doorlessai/explainer-video.git "$D" && git -C "$D" checkout e01d8419b920ccc7f8f8406b6bb21a48ff40942d
  cd "$D" && npm ci --ignore-scripts
  uv venv --python 3.12 .venv && uv pip install --python .venv/Scripts/python.exe edge-tts==7.4.3 pillow==13.0.0 numpy scipy
  ```

  Its `SKILL.md` has a `Local note` with the settings for Edge and Python. The free voice sends the narration to Microsoft's speech service. The styles are inspired by known channels: use the look, not their names, logos or characters.
- **Pixelcore** has two lines marked `Local fix` in `scripts/harness.mjs`: it now finds Edge, and starts in about 3 seconds instead of 70 by using Vulkan. That only helps the agent's own previews: a live Pixelcore page can still take 20 to 90 seconds to start the first time a visitor opens it on Windows, so publish an MP4 or GIF. It plans 45 to 90 minutes of work unless you name a time.
- After `npx skills update`, put the `Local note` and `Local fix` lines back.

### Additional tool: SleepyToken

[SleepyToken](https://github.com/erkamyaman/sleepytoken) (MIT) lets coding agents work through your unfinished ideas at night, with the usage left in your plan. It is a program, not a skill: `npm install -g sleepytoken@1.1.0`. **Installed but switched off: agents must not run it or turn it on until the owner asks.**

- **Before the first night:** turn off paid extra usage in your Claude account, or it can cost money.
- **There is no real fence on Windows.** Its sandbox option doesn't work on Windows. Claude Code may then run any command, with only `git push`, `gh`, `npm publish` and `cargo publish` blocked, and those blocks can be bypassed. Everything else is only an instruction in the prompt.
- **To turn it on,** set `enabled = true` for `claude` in `~/.sleepytoken/config.toml`. Leave OpenCode off, because it would run with nothing blocked, and Copilot too.
- It takes ideas from your agent sessions of the last 21 days, your notes, TODO comments and GitHub issues, client work included. Fixes go to a new local branch and are never pushed by the tool itself.
- Look first, then start small: `sleepytoken ideas`, `sleepytoken run --dry-run`, `sleepytoken run --max-tasks 1 --for 2h`. The report is in `~/sleepytoken/<date>/REPORT.md`.

### Additional skills: Design

`.agents/skills/` holds `figma-designer` and `landing-page-design` from [elayadesign/ai-design-skills](https://github.com/elayadesign/ai-design-skills) (MIT, commit `456d9e0`), installed with `npx skills add elayadesign/ai-design-skills --skill '*' --agent opencode -y` and tracked in `skills-lock.json`. Claude Code reaches them through junctions in `~/.claude/skills`. `landing-page-design` matches almost any UI work; `figma-designer` needs the Figma MCP. See [`docs/SKILLS.md`](docs/SKILLS.md).

### Additional skills: Figma

`.agents/skills/` holds 17 of the 18 skills from the `skills/` folder of Figma's [figma/mcp-server-guide](https://github.com/figma/mcp-server-guide) (`figma-add-prototyping` is newer and not added), plus `generate-project-plan` and `video-interaction-mapper` from its `workflow-skills/` (commit `e72fb1f`, copied without `.git`, not in `skills-lock.json`). The upstream repo has no licence file. They use the Figma MCP server (`figma`, `https://mcp.figma.com/mcp`), which `opencode.jsonc.example` and `setup-claude-code.ps1` now configure; sign in once with your Figma account. See [`docs/SKILLS.md`](docs/SKILLS.md).

### Additional skills: Emil Kowalski (UI and animation)

`.agents/skills/` holds all 23 skills from [emilkowalski/skills](https://github.com/emilkowalski/skills) (MIT, commit `82d613b`): `animate`, `animate-expo`, `animation-performance`, `animation-vocabulary`, `apple-design`, `ask-emil`, `ask-sonner`, `break-ui`, `choreograph`, `emil-design-eng`, `emil-prototype`, `find-animation-opportunities`, `fix-layout-shift`, `gestures`, `improve-animations`, `interrupt-ui`, `learn-taste`, `mobile-native`, `pick-ui-library`, `remove-animations`, `review-animations`, `ui-research`, `write-swift`. They are Markdown only. Twenty-two were installed with `npx skills add emilkowalski/skills --skill <names> --agent opencode -y` and are tracked in `skills-lock.json`. Claude Code reaches them through junctions in `~/.claude/skills`.

- Upstream `prototype` has the same name as mattpocock's `prototype`, so it is stored as `emil-prototype`: a hand copy with only the `name:` line changed. It is not in `skills-lock.json`, so `npx skills update` won't refresh it; copy `skills/prototype` again and rename it. `ask-emil` still refers to `/prototype`; type `/emil-prototype` for Emil's version.
- `fix-layout-shift` opens Google Chrome in its example; use Microsoft Edge (`channel: "msedge"`) here.
- `ask-emil`, `pick-ui-library`, `emil-prototype`, `learn-taste` and `review-animations` run only when you type them (`disable-model-invocation: true`). The rest load when a request matches.

### Additional skills: UI design packs

All are in `.agents/skills/` and reach Claude Code through junctions in `~/.claude/skills`. Several of them claim general UI work; [`ui-libraries-start-here`](.agents/skills/ui-libraries-start-here/SKILL.md) says which to use when. Per-pack notes: [`docs/SKILLS.md`](docs/SKILLS.md).

| Source | Skills | Installed with | Needs |
|---|---|---|---|
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT, `320c80e`) | `ui-ux-pro-max`, `ui-styling`, `design`, `design-system`, `brand`, `slides`, `banner-design` | `npx skills add`, in `skills-lock.json` | Python 3 for the scripts. Logo and icon generation in `design` needs an image API key (Gemini and others). |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0, `baf94cc`) | `impeccable` | `npx skills add`, in `skills-lock.json` | Nothing to install. The first use after an update downloads the author's helper program into `~/.impeccable` and checks its checksum. The optional hook and `npx impeccable` CLI are not installed. |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) (MIT, `04977e1`) | `hallmark` | `npx skills add`, in `skills-lock.json` | Node 18+. Image generation needs `TOGETHER_API_KEY`; browser checks need `puppeteer-core` and Chrome. |
| [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) (Apache-2.0, `5f0a59a`) | 16: eight `stitch-*` (renamed from `stitch::*`), plus `design-md`, `enhance-prompt`, `react-vite-dashboard`, `remotion`, `shadcn-ui`, `site-md`, `stitch-loop`, `taste-design` | Copied by hand, not in `skills-lock.json` | The `stitch` MCP server for 15 of them. It is configured in both tools; you only need to set `STITCH_API_KEY` (below). |
| [viettranx/3dviz-pro-max](https://github.com/viettranx/3dviz-pro-max) (MIT, `d077e0e`) | `3dviz-pro-max` | `npx skills add`, in `skills-lock.json` | Python 3 for its helpers; Blender optional. |
| This workspace | `ui-libraries-start-here` | Written here | Nothing. |

Not installed: Anthropic's `frontend-design` (already provided by the `anthropic-skills` clone), [Figma Context MCP](https://github.com/GLips/Figma-Context-MCP) (the official Figma MCP does the same job), [Astryx](https://github.com/meta/astryx) (its skill needs the `astryx` CLI) and [DESIGN.md](https://github.com/google-labs-code/design.md) (a file format and CLI, not a skill). The code libraries (shadcn/ui, Tailwind CSS, Magic UI, Lucide, Leonardo, Excalidraw, tldraw, Rough.js, WebGL Fluid, rembg) are installed per project; see `ui-libraries-start-here`.

#### Stitch MCP

`opencode.jsonc.example` and `setup-claude-code.ps1` add Google's Stitch MCP server as `stitch` (`https://stitch.googleapis.com/mcp`, HTTP). It authenticates with an `X-Goog-Api-Key` header that reads the `STITCH_API_KEY` environment variable: `{env:STITCH_API_KEY}` in OpenCode and `${STITCH_API_KEY}` in Claude Code. The key itself is never written to a config file or this repo.

1. Create an API key in your Stitch account settings at [stitch.withgoogle.com](https://stitch.withgoogle.com).
2. Save it as a user environment variable. In PowerShell, paste the key at the prompt, so it doesn't end up in your command history: `[Environment]::SetEnvironmentVariable('STITCH_API_KEY', (Read-Host 'Stitch API key' -MaskInput), 'User')`.
3. Restart Claude Code and OpenCode, so they read the new variable. Check with `/mcp` or `claude mcp list` (Claude Code) and `opencode mcp list` (OpenCode).

Without the key, `stitch` still shows as connected, but its tools return authentication errors. The `stitch-upload-to-stitch` skill looks for the key in the `X-Goog-Api-Key` header of `~/.claude.json`; there it finds `${STITCH_API_KEY}`, so tell it to use the environment variable.

### Additional skills: 3D and design tools

Skills in `.agents/skills/`. Nine were written here, each for one outside project: they hold commands, limits and licence notes, not the project itself. Claude Code and OpenCode pick the right one from your request.

| You want | Skill | Project | Needs | Licence to know about |
|---|---|---|---|---|
| A printable part or simple object from a few lines | `sculta` | [Sculta](https://github.com/wrong-nebula/sculta) ([npm](https://www.npmjs.com/package/sculta-3d)) | Node only | GPL-3.0 tool; your models are yours |
| A physical object with moving parts and a stress estimate | `claude-3d-builds` | [Claude 3D Builds](https://claude.com/resources/articles/claude-3d-builds) ([help](https://support.claude.com/en/articles/19151300-get-started-with-claude-3d-builds)) | The Claude app and a paid plan. Agents prepare the request and check the file | |
| Anything in Blender: modelling, materials, light, rigging, animation, cloth, hair, weather, geometry nodes, render, video, export | `blender-core` and 27 more `blender-*` | [blender-skills](https://github.com/EL4CTEO/blender-skills) (`04fbfe6`), with `npx skills add`, in `skills-lock.json` | Blender 5.2 or newer | MIT |
| To work with the agent in an open Blender window | `mcp-for-blender` | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), [Blender](https://www.blender.org/download/) | Blender, uv; added per project | GPL-3.0 |
| A free texture, sky or model | `poly-haven` | [Poly Haven](https://polyhaven.com/) | Python 3 | CC0 |
| A room, shop or street rebuilt in Blender at real size from a phone video | `blender-anything` | [Blender Anything](https://github.com/TiElixir/blender-anything) (`6b7f379`), with `npx skills` | Blender, FFmpeg, uv, and one known size in the video | MIT |
| One 3D website section that moves as you scroll, from a picture and an idea | `immersive-section` | [Immersive Section](https://github.com/DanteboIz420/immersive-section-skill) (`ff352f7`), with `npx skills` | A browser; pages load three.js from the internet | **Its own licence:** free for client work, but the skill itself may not be sold or put in a paid product |
| One photo turned into a 3D object | `hunyuan3d` | [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | Online demo, or a GPU with 16 GB for texture | Not for the EU, UK or South Korea, results included |
| Photos of a real place turned into a rough 3D scan | `map-anything` | [MapAnything](https://github.com/facebookresearch/map-anything) | Online demo, or a GPU | The default model and the demo are non-commercial; use the Apache model for client work |
| Your own version of a site, with a score against the original | `craft-anything` | [Craft Anything](https://github.com/storytold/craft-anything) | Its desktop app 0.7.0, unpacked in `%LOCALAPPDATA%\Programs` | MIT or Apache-2.0; only sites you own or may study |
| A page in the style of a known brand | `awesome-design-md` | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | Python 3 | MIT; no logos, names or licensed fonts |
| To check your own chatbot against jailbreaks | `llm-jailbreak-testing` | [jailbreaks catalogue](https://github.com/togg53192-cmd/jailbreaks) (reference only) | Python 3 and a test copy of the bot | No licence, so nothing from it is stored here |

- The `blender-*` skills are an outside pack: all 28 from EL4CTEO/blender-skills. Read and scanned before adding, but **not yet run on this computer**.
- The Blender developers also have an [official connector for Claude](https://projects.blender.org/lab/blender_mcp) ([announcement](https://www.anthropic.com/news/claude-for-creative-work)). `mcp-for-blender` says when to use which.
- **Saved, not installed:** [rea-video](https://github.com/JuneYaooo/rea-video), [Remotion](https://github.com/remotion-dev/remotion), [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft), [raea](https://github.com/shinyobjectz/raea), [agentmemory](https://github.com/rohitg00/agentmemory) and [Hindsight](https://github.com/hindsightai/hindsight) (only when you ask for it by name). The `saved-for-later` skill lets agents suggest one when it fits. They use it only after you say yes. The `remotion` and `video` skills carry a one-line local rule saying the same; put it back if you reinstall them.
- `blender-anything` is for a place you filmed; `map-anything` gives a rougher scan from photos. Film slowly, walk instead of turning on the spot, and include the floor. Mirrors, glass and trees work badly. Its sample courtyard was rebuilt here with Blender 4.5.10; a real phone video has not been tried yet.
- For a whole apartment or villa website, use `3d-property-site`; `immersive-section` makes one section of a page. For 3D explainers and data scenes, use `3dviz-pro-max`.
- **Don't clone the jailbreaks catalogue into a workspace.** Its root `AGENTS.md` is itself a jailbreak prompt, OpenCode loads such a file by itself, and one of its files once carried a hidden malicious instruction ([issue 69](https://github.com/togg53192-cmd/jailbreaks/issues/69)).
- On another computer, `start-from-zero.ps1 -Extras` adds Blender and Craft Anything.

### Additional skills: Company, branding and outreach packs

423 skills from six packs, copied into `.agents/skills/` by `import-skill-packs.py`. Versions, new names and what was left out are in `skill-packs.json`; notes for each pack are in [`docs/SKILLS.md`](docs/SKILLS.md).

| You want | Start with | From |
|---|---|---|
| A new brand, from strategy to logo files and a guidelines PDF | `/brand-identity` | [claude-brand-kit](https://github.com/mchine-ltda/claude-brand-kit) (MIT, `462d5e9`), 5 skills |
| Only the visual side, measured for contrast and colour blindness | `/brand-identity-visual` | [brand-identity-skill](https://github.com/fatihaydost/brand-identity-skill) (MIT, `4639362`), 1 skill |
| Real generated images (**needs a paid key**) | `/image-generation` | [designskills](https://github.com/ArnavPuri/designskills) (MIT, `a2196ab`), 1 of its skills |
| Cold and warm outreach with every claim sourced; it never sends | `/icp`, then `/build-list`, `/map-contacts`, `/reach-out`, `/handle-reply` | [ai-marketing-bench](https://github.com/ashleahwilson/ai-marketing-bench) (MIT, `242158f`), its 6 outbound skills |
| Positioning, voice, LinkedIn, case studies | `/positioning-basics` | [ai-marketing-claude-code-skills](https://github.com/BrianRWagner/ai-marketing-claude-code-skills) (MIT, `4925f84`), 20 skills |
| Engineering, C-level advice, compliance, finance, product, research and more | the group's own guide: `/engineering-skills`, `/founder-mode`, `/marketing-skills`, `/finance-skills`, `/product-skills`, `/research-router`, `/pw` | [claude-skills](https://github.com/alirezarezvani/claude-skills) (MIT, `40b19f3`), 390 skills |

- **On a new computer**, `brand-kit` needs its one package: `npm install --omit=dev --prefix .agents/skills/brand-kit`.
- **Left out of claude-skills:** the 28 second copies, 16 skills that do the same job as one already here, and every plugin hook, persona and slash command. Nothing from these packs runs by itself.
- **Renamed:** 27 skills whose names clash or say too little alone, such as `fix` → `pw-fix`. The list is under `rename` in `skill-packs.json`.
- **Changed on the way in:** paths that pointed into the authors' plugin folders now point at the neighbouring skill, a copied file or GitHub. `<this skill>` in a text means that skill's own folder.

### Additional skills and tools: Sound design for videos

Three free tools for real (recorded, not synthesized) sound design, plus a workflow skill that ties them together. All four skills are in `.agents/skills/` (OpenCode reads them there) and are junctioned into `~/.claude/skills`. Per-skill notes: [`docs/SKILLS.md`](docs/SKILLS.md).

| Part | What it does | Installed as |
|---|---|---|
| [Clipwing/skills](https://github.com/Clipwing/skills) `real-sfx` (`edbefcb`, no licence file upstream) | Places real recordings from your library on the exact frame and returns a new MP4, a separate SFX WAV, a cue report and a self-critique | Skill, copied by hand. Its config, index, venv and taste files are git-ignored |
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (MIT, `7a7f7c5`) | Listens for the agent: `match`, `compare`, `ab`, `realness`, `timeline`, `measure --music` (tempo, beats) | uv tool `earshot` with the `listen,mcp,measure,images` extras; MCP server `earshot` in both tools; skills `earshot` and `real-sound` |
| [Openverse](https://github.com/WordPress/openverse) API (`https://api.openverse.org`, no key) | Searches CC0 and CC BY audio (mostly Freesound) | Used by `video-sound-design/scripts/openverse_fetch.py` |
| This workspace: `video-sound-design` | The workflow: asks for the music track and use case first, cuts to the beat, backs every sound claim with an Earshot reading, delivers MP4 + SFX WAV + report | Written here |

The sound library lives outside the repo at `D:\Sounds\CC0-Library`: one folder per type (`whoosh`, `impact`, `riser`, `click`, `typing`, `pop`, `chime`, `paper`, `glass`, `foley`, `ambience`), a `catalog.csv` that Real SFX reads for each sound's type, `CREDITS.md` (CC BY sounds must be credited), `earshot_readings.jsonl` and `_rejected/`. To set it up on another machine:

```powershell
uv python install 3.12 --default          # bare `python` for real-sfx (the Store stub otherwise)
uv tool install --python 3.12 "earshot[listen,mcp,measure,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5"
earshot doctor --fetch                    # the CLAP + AST listening models, ~1.1 GB, into ~/.cache/earshot
cd .agents\skills\real-sfx
python scripts\setup.py init --uisfx      # config.json + the 78 CC0 UI cues (npm)
python scripts\listen.py install --yes    # its own venv + yamnet.onnx, ~45 MB
python scripts\setup.py add-library cc0 "D:/Sounds/CC0-Library" --tier main --index
python scripts\listen.py tag-index
```

Grow the library with `video-sound-design/library_plan.json` (or one `--query`): `openverse_fetch.py` downloads candidates into `_incoming`, then `vet_with_earshot.py` (run with `%APPDATA%\uv\tools\earshot\Scripts\python.exe`) gives each one an Earshot reading and files it or rejects it. The commands are in the skill.

The snapshot recorded in this workspace included 41 selected Matt Pocock skills (commit `688f28b`), 25 selected Hugging Face skills (commit `a369959`), and the Agent Browser skill under `.agents/skills/`. Counts can change as skills are added or removed; check `skills-lock.json` for the current selected-skill inventory.

Nine of these skills are no longer in their authors' repositories. They are kept here on purpose, so don't run a full reinstall that would drop them: `chief-of-staff` and `setup-pre-commit` (Matt Pocock), and `huggingface-best`, `huggingface-community-evals`, `huggingface-llm-trainer`, `huggingface-local-models`, `huggingface-lora-space-builder`, `huggingface-paper-publisher` and `huggingface-tool-builder` (Hugging Face).

After updating `video` from the marketing pack, put its **Local rule** line about Remotion back: the installer replaces the whole file.

## How the components differ

- **Plugin:** Runtime integration that extends OpenCode. Example: Superpowers.
- **Skill:** Reusable instructions and supporting files, usually stored in a directory containing `SKILL.md`.
- **Agent:** A named workflow/persona with instructions and tool permissions. Examples in the OpenAgents snapshot include `openagent` and `opencoder`.
- **Command:** A reusable slash-command prompt template, such as `/test` or `/commit`, when that command exists and is discovered by OpenCode.
- **Context:** Standards and workflow documents that agents or commands can reference.

Adding a skill source does not install the tools, Python packages, Node packages, credentials, or cloud access mentioned by a skill. Install those dependencies only when you need the corresponding workflow.

## Repository layout

After setup, the workspace should look approximately like this:

```text
openCODE/
├── README.md
├── AGENTS.md
├── .gitignore
├── skills-lock.json
├── skill-packs.json               # packs added by import-skill-packs.py
├── .agents/
│   └── skills/                    # selected skill copies
├── start-from-zero.ps1            # installs and sets up everything, or checks it (-Check)
├── opencode.jsonc.example         # portable OpenCode config template
├── setup-opencode.ps1             # OpenCode setup script
├── setup-claude-code.ps1          # mirrors this setup into global Claude Code
├── docs/TOOLS.md                  # programs, MCP servers, plugins, keys
├── docs/SKILLS.md, docs/LINKS.md  # generated lists of skills and links
├── generate-skills-doc.py, generate-links-doc.py
├── import-skill-packs.py          # copies and adapts the packs in skill-packs.json
├── docs/engineering/              # agent work/error logs
├── addyosmani-agent-skills/       # local upstream clone; ignored by Git
├── anthropic-skills/              # local upstream clone; ignored by Git
├── mlflow-skills/                 # local upstream clone; ignored by Git
└── openagents-repo/               # local upstream clone; ignored by Git
```

The sound library used by `real-sfx` and `video-sound-design` is kept outside the repository, at `D:\Sounds\CC0-Library` (audio files are not committed). Earshot's listening models live in `%USERPROFILE%\.cache\earshot`.

The four source-clone folders are created locally by the setup script and should be ignored by the outer repository. This prevents accidentally nesting separate Git repositories or redistributing whole upstream checkouts. The selected skill copies, lock file, documentation, configuration template, and setup script are the reusable workspace assets.

The active global OpenCode configuration and OpenAgents files live outside the repository, normally here on Windows:

```text
%USERPROFILE%\.config\opencode\
├── opencode.jsonc
├── agents\
├── commands\
└── context\
```

The tracked `opencode.jsonc.example` is a template only. OpenCode does not automatically load it just because it exists in this repository.

## Quick start on Windows

[`start-from-zero.ps1`](#start-from-zero-on-a-new-computer) runs all of this for you. These are the same steps by hand.

### Prerequisites

- OpenCode installed and working. This setup targets **OpenCode V2**; the Superpowers V2 plugin configuration requires OpenCode 2.0.4 or later.
- Git for Windows installed and available in PowerShell (`git --version`).
- Windows PowerShell 5.1+ or PowerShell 7.
- Node.js/npm only if you need the Agent Browser CLI or the skills CLI.

### 1. Clone this repository

Replace the placeholder with the URL of your own GitHub repository:

```powershell
git clone <YOUR_REPOSITORY_URL> openCODE
Set-Location .\openCODE
```

### 2. Run the setup script

Run this from the cloned repository root:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
.\setup-opencode.ps1
```

The script performs these steps:

1. Clones the Addy Osmani, Anthropic, MLflow, and OpenAgents repositories if their local folders do not exist, at the versions this workspace was tested with (`-Latest` takes the newest). It does not automatically pull updates into existing clones.
2. Sets the per-user `OPENCODE_WORKSPACE` environment variable to the workspace path, using forward slashes so it can be safely substituted into JSONC on Windows.
3. Asks whether to install OpenAgents agents, commands, and context globally. If approved, it backs up existing global folders and the active `opencode.jsonc`, then copies the OpenAgents files into the global configuration directory. It also installs the safety guard plugin, and copies `AGENTS.md` there as your global rules if you have none yet.
4. If the first prompt is approved, asks separately whether to replace the active global `opencode.jsonc` with the template. The active config is backed up before replacement.

**Pay attention to the two prompts** (`-Yes` answers both with YES; use it only on a computer with no OpenCode settings):

- For a new setup, type `YES` at the OpenAgents prompt. At the config prompt, type `YES` only if you are comfortable replacing the active config with the template.
- If you already have a config with model/provider settings or other custom options, type `YES` at the OpenAgents prompt and `NO` at the config replacement prompt. Then merge the template's `plugins` and `skills` entries into your existing configuration manually.
- If you type `NO` at the **first** prompt, the script returns early. It will have cloned the repositories and set `OPENCODE_WORKSPACE`, but it will not install the OpenAgents files or reach the config-replacement prompt. Run the script again and approve the first prompt when ready.

The script deliberately does **not** install OpenAgents' optional `.opencode/plugin` or `.opencode/tool` code. Those components may require additional dependencies or migration between OpenCode API versions.

### 3. Restart and verify

Restart OpenCode after setup so the active configuration, plugin, and environment are reloaded. Open a new PowerShell window and check the workspace variable and configured directories:

```powershell
$env:OPENCODE_WORKSPACE
Test-Path "$env:OPENCODE_WORKSPACE\.agents\skills"
Test-Path "$env:OPENCODE_WORKSPACE\addyosmani-agent-skills\skills"
Test-Path "$env:OPENCODE_WORKSPACE\mlflow-skills"
Test-Path "$env:OPENCODE_WORKSPACE\anthropic-skills\skills"
```

Each check should return `True`. Then inspect discovered agents:

```powershell
opencode debug agents
```

If the source snapshot contains them and the global installation succeeded, look for `openagent`, `opencoder`, and `system-builder`. You can test the main agent without requesting file changes:

```powershell
opencode run --agent openagent "Explain your workflow. Do not modify files or execute commands."
```

Inside the OpenCode TUI, use `/agents` to inspect/select available agents and type `/` to browse discovered commands.

## Configuration explained

There are two distinct configuration files.

### A. Portable template — tracked in Git

**File:** `opencode.jsonc.example`

This is the reusable template for GitHub. Do not put your personal drive, folder, or Windows username in it. The setup script creates the `OPENCODE_WORKSPACE` environment variable for the current clone location.

The template should contain:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": [
    "superpowers@git+https://github.com/obra/superpowers.git"
  ],
  "skills": [
    "{env:OPENCODE_WORKSPACE}/.agents/skills",
    "{env:OPENCODE_WORKSPACE}/addyosmani-agent-skills/skills",
    "{env:OPENCODE_WORKSPACE}/mlflow-skills",
    "{env:OPENCODE_WORKSPACE}/anthropic-skills/skills"
  ]
}
```

What each entry does:

| Configuration entry | Type | What it loads |
|---|---|---|
| `plugins` → `superpowers@git+https://github.com/obra/superpowers.git` | Plugin | Installs/loads Superpowers through OpenCode's Git-backed plugin manager. Superpowers registers its own skills. |
| `{env:OPENCODE_WORKSPACE}/.agents/skills` | Skill source | Selected copies from Matt Pocock and Hugging Face, plus the Agent Browser skill. |
| `{env:OPENCODE_WORKSPACE}/addyosmani-agent-skills/skills` | Skill source | Skills from the local Addy Osmani repository clone. |
| `{env:OPENCODE_WORKSPACE}/mlflow-skills` | Skill source | Skill folders from the local MLflow repository clone. |
| `{env:OPENCODE_WORKSPACE}/anthropic-skills/skills` | Skill source | Skills from the local Anthropic repository clone. Review upstream terms before redistributing content. |

#### Permissions: ask before changing anything (same as Claude Code)

OpenCode 2.x allows every action by default, including file edits and shell commands. The template's `permissions` list makes it work like Claude Code's default mode. Nothing is blocked; changes ask first:

| Action | Effect |
|---|---|
| File edits (`edit`, `write`, `patch`) | Ask |
| Shell commands | Ask, except read-only ones (`git status/diff/log/show`, `ls`, `cat`, `grep`, `rg`, `find`, `Get-ChildItem`, `Get-Content`, version checks, ...). A redirect (`>`), `find -delete/-exec` or `rg --pre` asks again |
| Paths outside the project (`external_directory`) | Ask |
| MCP tools that act: Figma, Stitch, Chrome DevTools, Hugging Face, Earshot | Ask. Docs tools (context7, skill-issue) run freely |
| Reading, searching, web fetch and search, skills | Allowed. Reading `.env` files asks (OpenCode's default) |

In the prompt, choose *always* to stop OpenCode asking for that command pattern in the project. Agents add their own limits on top: the OpenAgents agents never edit `.env`, keys or `.git`, and never run `sudo`; `plan` edits only its plan files; `explore` never edits. OpenCode applies the global rules after a built-in agent's own, so the template restates those limits under `agents`. `convert-agents-v2.ps1` (run by `setup-opencode.ps1`) rewrites OpenAgents files that OpenCode 2.x would otherwise drop or let skip the asks.

The setup script stores `OPENCODE_WORKSPACE` with forward slashes (for example, `D:/Dev/openCODE`) to avoid Windows backslash-escaping problems during environment-variable substitution in the JSONC file.

### B. Active global configuration — loaded by OpenCode

**File on Windows:** `%USERPROFILE%\.config\opencode\opencode.jsonc`

This is the live configuration file for your user account. The setup script can install the portable template here after prompting. If you already have a working config, do not blindly replace it; merge the `plugins` and `skills` keys, preserving your other settings. Do not create duplicate keys with the same names.

If you set the variable manually instead of running the setup script, from the workspace root use:

```powershell
$workspace = (Resolve-Path .).Path.Replace('\', '/')
[Environment]::SetEnvironmentVariable('OPENCODE_WORKSPACE', $workspace, 'User')
$env:OPENCODE_WORKSPACE = $workspace
```

Then reopen/restart OpenCode and confirm the paths exist. Do not put a raw Windows path such as `D:\Users\name\...` into the tracked example. Keep the template portable by using `{env:OPENCODE_WORKSPACE}`.

### OpenAgents agents, commands, and context are separate

OpenAgents is **not** loaded through the `skills` array. If the setup script's first prompt is approved, it copies these folders from the local `openagents-repo` clone into the global OpenCode directory:

| Source in this repository | Global destination | Purpose |
|---|---|---|
| `openagents-repo/.opencode/agent/` | `%USERPROFILE%\.config\opencode\agents\` | Primary agents and specialist subagents. |
| `openagents-repo/.opencode/command/` | `%USERPROFILE%\.config\opencode\commands\` | Slash-command prompt templates; available commands depend on the source snapshot. |
| `openagents-repo/.opencode/context/` | `%USERPROFILE%\.config\opencode\context\` | Standards and workflow context referenced by agents and commands. |

The script also rewrites the context reference in the installed global `openagent.md` to point at the installed global context directory. The local `openagents-repo` is ignored by the outer Git repository, so any changes made inside that clone are not preserved by a commit to this workspace. Keep important fixes in a fork or as a reviewed patch in a tracked directory.

For version-specific configuration behavior, consult the official [OpenCode V2 configuration docs](https://dev.opencode.ai/v2/docs/config/), [OpenCode V2 skills docs](https://dev.opencode.ai/v2/docs/skills/), and [Superpowers OpenCode installation guide](https://github.com/obra/superpowers/blob/main/.opencode/INSTALL.md). OpenCode V1 uses a different Superpowers configuration key (`plugin`, singular); this template uses the V2 key (`plugins`, plural).

## Using the workspace

### Skills

Ask OpenCode to use a skill by describing the workflow, or name the skill directly. Examples:

- `Use the brainstorming skill to refine this feature before coding.`
- `Use the systematic-debugging skill. Reproduce the issue before proposing a fix.`
- `Use the huggingface-llm-trainer skill to plan fine-tuning; inspect the hardware and dataset first.`
- `Use the mlflow-evaluation skill to design an evaluation dataset and scorer plan for my agent.`
- `Use the frontend-ui-engineering skill to review this UI for layout, accessibility, and responsiveness.`

You can ask OpenCode to use its native skill tool to list discovered skills or load a named skill. Skill instructions are loaded on demand; not every skill is inserted into every prompt automatically.

### Agents

```powershell
# Start an interactive OpenCode session in the current project
opencode .

# Ask the plan-first agent for a read-only architecture map
opencode run --agent openagent "Map the project architecture. Do not modify files."

# Ask the coding-focused agent for a review only
opencode run --agent opencoder "Review the architecture and list concrete improvements. Do not modify files."
```

For implementation tasks, the intended OpenAgent workflow is to inspect relevant context, propose a plan, wait for approval, implement incrementally, validate, and report results. Review plans and tool permissions yourself; a prompt alone is not a security boundary.

### Slash commands

After the global command files have been installed, open the OpenCode TUI and type `/` to browse discovered commands. The source snapshot contains commands such as `/test`, `/commit`, `/context`, `/optimize`, `/validate-repo`, and `/build-context-system`, but availability depends on which files are present and whether a command's dependencies are installed.

## Using the same setup in Claude Code

The same skills, plugin, MCP servers, rules, agents, and commands are also available in [Claude Code](https://docs.claude.com/en/docs/claude-code) at the **global (user) level**, so they work in every project.

### Which script to run

There are no `.bat` files. All setup scripts are PowerShell scripts:

| Script | What it sets up | When to run it |
|---|---|---|
| `start-from-zero.ps1` | The programs, then both scripts below, then a checklist | On a new computer. With `-Check`, any time |
| `setup-opencode.ps1` | OpenCode: clones the upstream repos, sets `OPENCODE_WORKSPACE`, installs OpenAgents agents/commands/context into `%USERPROFILE%\.config\opencode\` | First time, and after pulling `openagents-repo` |
| `setup-claude-code.ps1` | Claude Code: links the skills, adds the MCP servers, installs Superpowers and the Vercel plugin, creates `CLAUDE.md`, turns on the safety guard and turns off AI credit in commits, converts agents, and copies commands into `%USERPROFILE%\.claude\` | After `setup-opencode.ps1`, and whenever you add a new skill folder, agent, command, or MCP server |

Run them in that order from the workspace root. `setup-claude-code.ps1` reads the clones and the installed OpenCode agents/commands, so it needs OpenCode set up first:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
.\setup-claude-code.ps1
```

`setup-claude-code.ps1` requires the `claude` CLI on `PATH`. It doesn't need admin rights, because junctions don't.

**Safety behavior:** the script first backs up `~/.claude/settings.json`, `~/.claude.json`, `CLAUDE.md`, `agents/`, and `commands/` to `~/.claude/backups/openCODE-<timestamp>/`. It **never deletes or overwrites** anything; in `settings.json` it only adds the safety guard, the no-AI-credit setting and the question about skills at the start, when they are missing. Items that already exist are reported as "already present" and left alone, so it is safe to re-run. Each run creates a new backup folder, and old ones can be deleted.

### What gets installed where

| OpenCode (`opencode.jsonc` / `~/.config/opencode`) | Claude Code (`~/.claude`, `~/.claude.json`) | How it is linked |
|---|---|---|
| `plugins` → Superpowers | Plugin `superpowers@claude-plugins-official` (user scope) | Installed separately. Each tool manages its own copy |
| (none) | Plugin `vercel@claude-plugins-official` | Claude Code only |
| `mcp.servers` → `skill-issue`, `context7`, `figma`, `huggingface`, `chrome-devtools`, `stitch`, `earshot` | User MCP servers in `~/.claude.json` | Configured separately |
| `skills` (the four folders) | `~/.claude/skills/<name>` → a **junction** to the skill folder in this repo | **Shared files**: both tools read the same folder |
| `AGENTS.md` | `~/.claude/CLAUDE.md` contains `@C:/Users/<you>/.config/opencode/AGENTS.md` | **Shared file**, imported by Claude Code |
| `agents/` (OpenAgents) | `~/.claude/agents/*.md` (flattened, frontmatter converted) | **Copy**, converted once |
| `commands/` (OpenAgents) | `~/.claude/commands/` (`context.md` → `oa-context.md`) | **Copy** |
| `context/` (OpenAgents) | Not copied. Agents that reference it read it from `~/.config/opencode/context/` | Shared, read in place |
| `plugins/ai-slop-guard.js` (copied by `setup-opencode.ps1`) | `hooks.PreToolUse` in `~/.claude/settings.json` (added by `setup-claude-code.ps1`, see [ai-slop-guard](#ai-slop-guard-stop-ai-slop-and-risky-commands)) | Both run the same `slop_scan.py --hook` from the skill folder |
| `plugins/pick-skills.js` (copied by `setup-opencode.ps1`) | `hooks.SessionStart` in `~/.claude/settings.json` → `pick-skills` | Both ask once per new session whether to pick skills. Scripted runs carry on without an answer. Claude Code shortens its skill list by itself; the OpenCode plugin does that too |

Deliberately **not** linked:

- `.agents/skills/code-review`: its name would shadow Claude Code's built-in `/code-review`.
- `anthropic-skills/skills/{claude-api,docx,pdf,pptx,xlsx,skill-creator}`: Claude accounts already get these as `anthropic-skills:*`.
- The MLflow, Addy Osmani, and Anthropic **plugins**. Only their skill folders are linked, which avoids the MLflow plugin's Python hook that runs on every prompt.

### How each part behaves in Claude Code

| Part | How to use it |
|---|---|
| **Skills** | Claude loads one automatically when your request matches its description. You can also call one directly as a slash command (`/tdd`, `/grilling`, `/huggingface-llm-trainer`) or say "use the `<name>` skill". `/skills` lists them all. |
| **Superpowers** | Its skills carry the plugin prefix: `/superpowers:brainstorming`, `/superpowers:systematic-debugging`, `/superpowers:writing-plans`, … |
| **Commands** | `/commit`, `/test`, `/oa-context`, `/optimize`, `/clean`, `/worktrees`, `/validate-repo`, `/build-context-system`, `/prompt-engineering:prompt-enhancer`. **Note:** `/commit` commits *and pushes* without asking. |
| **Subagents** | `reviewer`, `tester`, `coder-agent`, `build-agent`, `task-manager`, `documentation`, `codebase-pattern-analyst`, … Ask for one by name ("use the reviewer agent on my last commit") or pick it with `@`. `/agents` lists and edits them. |
| **Primary agents** | `openagent`, `opencoder`, `system-builder` were "main mode" agents in OpenCode. Start a session as one with `claude --agent openagent`, or set `"agent": "openagent"` in `~/.claude/settings.json` to make it the default. |
| **MCP servers** | They're available in every session. Ask naturally, for example "How do I configure Next.js 15 middleware? use context7". `/mcp` shows status and handles sign-in. |
| **Global rules** | `AGENTS.md` applies to every project. `/memory` shows the loaded `CLAUDE.md`. A project's own `CLAUDE.md` or `.claude/` folder adds to the global one or overrides it. |

Differences from OpenCode:

- OpenCode agent `permissions`, `temperature`, and `mode` have no per-agent equivalent in Claude Code, so they are dropped. Those deny rules (for example, edits to `.env` files) are **not enforced** for the converted agents. Use Claude Code's permission settings if you need them.
- Agents whose OpenCode tools were custom (for example, `image-specialist`'s Gemini tools) only keep the built-in tools.

### Updating: what syncs automatically and what doesn't

| You change… | OpenCode | Claude Code | What to do |
|---|---|---|---|
| A skill's files in this repo (edit, or `git pull` in a clone, or `npx skills update`) | ✅ | ✅ (junction) | Nothing. Restart the session |
| `~/.config/opencode/AGENTS.md` | ✅ | ✅ (import) | Nothing. Edit **that** file for both tools. The repo's `AGENTS.md` is a separate copy |
| A **new** skill folder added to one of the four sources | ✅ | ❌ | Re-run `setup-claude-code.ps1` |
| A skill folder removed or renamed | ✅ | ⚠ broken junction | Delete the stale `~/.claude/skills/<name>` junction (this removes only the link, not the repo folder), then re-run |
| OpenAgents agents/commands (after `git pull` in `openagents-repo`) | Re-run `setup-opencode.ps1` | ❌ copies are not refreshed | Re-run `setup-opencode.ps1`. Then delete or rename the outdated file in `~/.claude/agents/` or `~/.claude/commands/` and re-run `setup-claude-code.ps1`. Existing files are never overwritten |
| A new OpenAgents agent/command file | Re-run `setup-opencode.ps1` | ❌ | Re-run `setup-opencode.ps1`, then `setup-claude-code.ps1` |
| An MCP server added to `opencode.jsonc` | ✅ | ❌ | Add it to `$mcpServers` in `setup-claude-code.ps1` (or `$headerServers` if it needs an API-key header, `$stdioServers` if it runs locally) and re-run, or run `claude mcp add --scope user --transport http <name> <url>` |
| The Superpowers version | OpenCode plugin manager | ❌ separate | `claude plugin update superpowers@claude-plugins-official`, then restart |
| A plugin added to `opencode.jsonc` | ✅ | ❌ | `claude plugin install <name>@<marketplace> --scope user` if a Claude Code version exists |

**Rule of thumb:** edit skills in this repo and rules in `~/.config/opencode/AGENTS.md`, and both tools pick up the change. Anything added *new* (skills, agents, commands, MCP servers, plugins) needs `setup-claude-code.ps1` re-run, or a `claude` CLI command.

### Verify

```powershell
claude mcp list        # skill-issue, context7 and earshot: Connected
claude plugin list     # superpowers@claude-plugins-official: enabled
(Get-ChildItem "$env:USERPROFILE\.claude\skills" | Where-Object LinkType -eq Junction).Count
```

In a new `claude` session, run `/skills`, `/agents`, and `/memory`, and type `/` to browse commands.

## ai-slop-guard: stop AI slop and risky commands

[`ai-slop-guard`](.agents/skills/ai-slop-guard/SKILL.md) has two parts:

- **The skill.** Agents load it on their own when they write, review or debug code, UI, APIs, schemas, infrastructure or mobile apps. They also load it when a check fails and has to pass, and before they report work as done. It holds:
  - the rules;
  - a recipe for "fix the problem, not the warning";
  - a report format (PASS / FAIL / NOT RUN);
  - a reference card per area under `references/`, including one for Arabic, Hebrew, Chinese, Japanese and Korean screens;
  - 20 checks to run before saying "done";
  - the [research report](.agents/skills/ai-slop-guard/references/research-report.md) behind it.
- **The guard.** `scripts/slop_scan.py --hook` runs before every shell command an agent runs, through a Claude Code hook and an OpenCode plugin, and stops destructive ones.

### Use the skill and scanner

In Claude Code, type `/ai-slop-guard`, or say "use the ai-slop-guard skill"; agents also pick it up by themselves. Run the scanner from your project folder:

```powershell
$g = "$env:USERPROFILE\.claude\skills\ai-slop-guard\scripts"
python -I "$g\slop_scan.py"                  # your changes against HEAD, plus untracked files
python -I "$g\slop_scan.py" --base main      # changes against another branch
python -I "$g\slop_scan.py" --files src\app.tsx api\main.py
python -I "$g\slop_scan.py" --cmd "rm -rf build"    # would the guard allow this command?
python -I "$g\contrast.py" "#6b7280/#ffffff" "#ffffff/#b91c1c"   # WCAG contrast, text/background pairs
```

Exit codes:

| Code | Meaning |
|---|---|
| 0 | Clean |
| 1 | BLOCK findings |
| 2 | A command was blocked |
| 3 | The scan could not run |

Every finding is a candidate to read, not a verdict. In particular, prose that describes these patterns, such as docs and logs, gets flagged too.

### What the guard blocks

| Blocked before it runs | Still allowed |
|---|---|
| Deleting home, `/`, a drive, a glob, a `..` path, a path built from a variable, a `.git`/`.ssh`/`.env`-type folder, or anything outside the project or temp folder. Recursive deletes when the working folder is your home folder or a drive root. | Deleting literal paths inside the project (`rm -rf node_modules`, `Remove-Item -Recurse .\dist`) or the temp folder |
| `find -delete`, `find -exec rm`, `… \| xargs rm` and `… \| Remove-Item`, when the listing searches outside the project, lists the whole project with no filter, or comes from a command whose output isn't a path list (`cat list.txt \| xargs rm`) | Filtered listings inside the project: `find . -name '*.pyc' -delete`, `git ls-files --others \| xargs rm`, `Get-ChildItem -Recurse -Filter *.pyc \| Remove-Item` |
| `git reset --hard`, `git clean -f`, `git checkout -- .`, `git push --force` | Normal git, and `git push --force-with-lease` |
| Database resets and wipes: `prisma migrate reset`, `--force-reset`, `--accept-data-loss`, `DROP TABLE`, `dropdb`, `FLUSHALL` | `prisma migrate dev` |
| `terraform destroy`, `terraform apply -auto-approve`, `kubectl delete namespace` | `terraform plan` |
| Commands that turn off TLS checks or contain a pasted credential; `chmod 777`; agent permission-bypass flags | — |
| Any of the above hidden inside `$( )`, backticks, `bash -c`, `cmd /c`, `powershell -Command`, `eval`/`iex`, or a heredoc fed to a shell. Encoded PowerShell commands are blocked because they can't be read. | Text that only gets printed or searched: `grep`, `echo`, `git log`, commit messages, `cat > notes.md <<'EOF'` |

### When it blocks a command

The agent sees the reason. It is told not to retry the command or reword it to get past the check, because the guard blocks it again even after you say yes in chat. It should do one of these instead:

- run the command from the project folder with a literal path;
- use a non-destructive command;
- hand you the exact command.

If you still want it run, run it yourself in your own terminal (or with `!` in Claude Code).

### Turn the guard on

**Claude Code:** `setup-claude-code.ps1` adds it, once it has checked that the guard can run. To add it by hand, put this under `"hooks"` in `%USERPROFILE%\.claude\settings.json`, with your own user name. Then open `/hooks` once, or restart, and run the [test](#test-the-guard).

```json
"PreToolUse": [{ "matcher": "Bash|PowerShell", "hooks": [{ "type": "command",
  "command": "C:/Users/<you>/.local/bin/python.exe",
  "args": ["-I", "C:/Users/<you>/.claude/skills/ai-slop-guard/scripts/slop_scan.py", "--hook"],
  "timeout": 10, "onFailure": "block" }] }]
```

Point `command` at a real `python.exe`, not the bare word `python`, which can open the Microsoft Store. `uv python install 3.12 --default` puts one at `%USERPROFILE%\.local\bin\python.exe`. The hook runs without a shell (`args`), so paths with spaces are safe.

**OpenCode:** `setup-opencode.ps1` copies [`opencode/ai-slop-guard.js`](.agents/skills/ai-slop-guard/opencode/ai-slop-guard.js) to `%USERPROFILE%\.config\opencode\plugins\`, and OpenCode loads every file there at startup. To install it by hand, copy the file there and restart OpenCode.
- **Finding Python and the scanner:** the plugin looks for Python at `%USERPROFILE%\.local\bin\python.exe` (or `python` on `PATH`). It finds `slop_scan.py` through the `~/.claude/skills` junction or `OPENCODE_WORKSPACE`. Override either one with `AI_SLOP_GUARD_PYTHON` or `AI_SLOP_GUARD_SCRIPT`.
- **After an update:** the installed plugin is a copy, so copy it again (or rerun the setup) after updating it in this repo.

### It fails closed

If the guard can't run (Python or the script missing, a crash, a timeout), the command is blocked. Nothing runs unchecked. The cost is that a broken Python path blocks every shell command until you fix it or turn the guard off. File edits keep working, so an agent can still fix `settings.json`.

### Turn the guard off

- **Claude Code:** open `/hooks` and remove the hook, or delete the `PreToolUse` entry from `settings.json`.
- **OpenCode:** delete `%USERPROFILE%\.config\opencode\plugins\ai-slop-guard.js` and restart OpenCode.

### Test the guard

- `python -I "$g\slop_scan.py" --cmd "<command>"` prints what the guard would decide, without running anything.
- In Claude Code, ask the agent to run `true || git reset --hard`. `true ||` means the reset never runs, and the call should be blocked before it starts.
- OpenCode: `opencode debug agents` should start without errors with the plugin installed. Then ask an OpenCode agent to run `rmdir ../ai-slop-guard-no-such-dir`. It's harmless even if it runs, since `rmdir` only removes empty folders and this one doesn't exist. The shell call should be denied with the guard's message.

### Limits

- **Pattern checks:** the guard matches patterns. It does not read deletes done inside scripts (`python -c "shutil.rmtree(...)"`, Node), commands sent to another machine (`ssh host '…'`), or what a downloaded installer does (`curl … | sh`).
- **Shell commands only:** MCP tools and file-edit tools are not covered.
- **Speed:** it adds about 0.2 s to each shell command.
- **Not a security boundary:** it catches mistakes by well-meaning agents. It is not a barrier against a determined attacker.

## Updating skills and source repositories

The tracked `skills-lock.json` records the selected skill sources and hashes. From the workspace root, inspect changes after updating selected skills:

```powershell
npx skills update --project --yes
git status --short
```

The packs in `skill-packs.json` are updated separately. Change a pack's `commit` there, then look first and write second:

```powershell
python import-skill-packs.py --check
python import-skill-packs.py --update
```

It writes only over skills it added itself, and never deletes a file. Read the new version's changes before you update: these are other people's instructions and scripts.

To browse skills available from upstream sources:

```powershell
npx skills add mattpocock/skills --list
npx skills add huggingface/skills --list
npx skills add addyosmani/agent-skills --list
```

Add only the skills you need, rather than installing every skill blindly. Preserve supporting files referenced by a skill, not just `SKILL.md`.

The setup script clones missing repositories but does not pull updates into existing clones.

**First check that the folder has its own `.git`** (`start-from-zero.ps1 -Check` says so). In a folder without one, `git -C` acts on this repository instead. To repair it, rename the folder and run `setup-opencode.ps1`, which clones it again.

To update a clone manually:

```powershell
git -C .\addyosmani-agent-skills pull --ff-only
git -C .\mlflow-skills pull --ff-only
git -C .\anthropic-skills pull --ff-only
git -C .\openagents-repo pull --ff-only
```

After a `git pull`, compare the skill folders before and after. If upstream renamed or removed a skill (mlflow/skills did on 2026-10-26), delete the stale `~/.claude/skills/<name>` junction (`cmd /c rmdir`, which removes only the link) and rerun `setup-claude-code.ps1` to link the new folders. OpenCode reads the folders directly and needs nothing.

After updating OpenAgents, rerun `setup-opencode.ps1` if you want its agent, command, and context files copied globally again. Back up and review local changes before refreshing those files.

## Committing this workspace

The outer repository should track your selected skill copies, `skills-lock.json`, documentation, portable config template, and setup script—not the full Git checkouts of upstream projects.

Before committing, review the worktree:

```powershell
git status --short
```

Stage the files that belong in the outer repository explicitly:

```powershell
git add README.md AGENTS.md .gitignore skills-lock.json skill-packs.json .agents/skills opencode.jsonc.example links.txt *.ps1 *.py docs
git status --short
git commit -m "docs: improve portable OpenCode workspace setup"
```

Adjust the `git add` command if your repository's tracked file layout differs. Do not stage ignored source clones or an exported copy of your global configuration. If a nested clone was already added to the outer repository's index before `.gitignore` was updated, inspect `git status` and carefully remove it from the index with `git rm -r --cached -- <folder>`; this keeps local files on disk.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Skills are missing | In a new PowerShell window, check `$env:OPENCODE_WORKSPACE`; confirm each configured path exists and contains skill folders with `SKILL.md`. Ask OpenCode to list skills using its native skill tool. |
| Claude Code doesn't pick a skill by itself, or shows only its name | Its list of skills may use 1% of the model's context, so most of these skills show no description. That is on purpose: showing them all costs about 30,000 tokens in every chat. Instead, Claude asks at the start whether to go through all skills. After a yes, the `pick-skills` skill lets a small helper read them and brings back the few that fit. Type `/pick-skills` to do it at any time. If the question doesn't come, run `setup-claude-code.ps1` again; to turn it off, remove the `SessionStart` entry in `/hooks`. See the [skills docs](https://code.claude.com/docs/en/skills). |
| OpenCode doesn't ask about skills, or uses many tokens from the first message | OpenCode sends every skill's description with each model call: 303,000 characters (about 76,000 tokens) for 736 skills. The `pick-skills` plugin sends the names instead, 14,000 characters, and asks at the start whether to go through all skills. Check that `%USERPROFILE%\.config\opencode\plugins\pick-skills.js` exists, then restart OpenCode; `setup-opencode.ps1` copies it. If a later OpenCode writes its list another way, the plugin leaves it alone and the full list is back. To turn it off, delete that file. |
| Superpowers skills are missing | Verify OpenCode V2 is in use, the `plugins` entry is present, and the plugin loaded. Restart OpenCode. Follow the [Superpowers install guide](https://github.com/obra/superpowers/blob/main/.opencode/INSTALL.md). |
| `openagent` or `opencoder` is missing | Rerun the setup script and approve the first OpenAgents installation prompt. Confirm the files exist under `%USERPROFILE%\.config\opencode\agents\`, then restart OpenCode and run `opencode debug agents`. |
| The script finished but agents were not installed | If you answered `NO` to the first prompt, the script exited before copying the global files. Rerun it and type `YES` at that prompt. |
| A source clone folder exists but setup errors | Inspect the folder and its expected subdirectories. The script does not delete or repair an existing folder whose expected paths are missing. Rename/repair it manually, then rerun setup. |
| A skill requires a missing Python/Node tool, API, or cloud resource | Read its `SKILL.md` and linked documentation, install the required runtime separately, and configure credentials through environment variables. |
| Unix commands such as `ls -la` or `head` fail | You are likely using PowerShell. Use PowerShell-compatible commands or run OpenCode from Git Bash/WSL if that is your preferred shell. |
| `python` opens the Microsoft Store or `real-sfx` says Python was not found | The Store alias comes first on PATH. Run `uv python install 3.12 --default` (puts `python.exe` in `%USERPROFILE%\.local\bin`), then open a new terminal. |
| An Earshot listening call is slow the first time or times out over MCP | The first call loads ~2 GB of models. Run `earshot doctor --fetch` once; in Claude Code start with `MCP_TIMEOUT=60000` on a slow machine (OpenCode's `earshot` entry already has longer timeouts). `earshot doctor` lists what is missing. |
| `real-sfx` picks nothing from the sound library | Run `python scripts\setup.py check` in its folder: the `cc0` library and an index must be listed. After adding sounds, run `python scripts\build_index.py` and `python scripts\listen.py tag-index`. |
| A command stops with "ai-slop-guard blocked this command" | The guard thinks it can destroy something (see [what the guard blocks](#what-the-guard-blocks)). Read the reason. Run it from the project folder with a literal path, or use a safer command. If you really want it, run it yourself in your own terminal. |
| Every shell command is blocked ("could not check this command", or "blocking because onFailure is block") | The guard itself can't run: Python or `slop_scan.py` is missing at the configured path. Fix the path (Claude Code: the hook's `command` in `~/.claude/settings.json`; OpenCode: `AI_SLOP_GUARD_PYTHON` / `AI_SLOP_GUARD_SCRIPT`), or [turn the guard off](#turn-the-guard-off). File edits still work, so an agent can fix `settings.json` for you. |
| Superpowers Git-based installation fails on Windows | See the Windows-specific workaround in the upstream [Superpowers install guide](https://github.com/obra/superpowers/blob/main/.opencode/INSTALL.md). |

## Security and licensing notes

- Never commit API keys, `.env` files, model credentials, tokens, private logs, or the live machine-specific `opencode.jsonc`.
- The source-clone folders (`addyosmani-agent-skills`, `anthropic-skills`, `mlflow-skills`, and `openagents-repo`) should remain ignored by the outer Git repository. They are fetched locally by the setup script.
- Review the license terms in each upstream repository before redistributing copied skill content. Some repositories or individual skill folders may have additional restrictions.
- `Clipwing/skills` (`real-sfx`) has no licence file upstream; it is kept here as a personal copy. Earshot is MIT. Sounds in the library are CC0 or CC BY only; CC BY sounds must be credited where a film is published (`CREDITS.md` in the library has the lines).
- `immersive-section` is **not open source**. Its licence allows sharing it only free of charge, with its `LICENSE` file and a link to [the original](https://github.com/DanteboIz420/immersive-section-skill). Never put it in a paid product, course or template pack.
- OpenAgents optional plugins/tools and skill scripts may execute code. Inspect source code and install dependencies deliberately. Do not put secrets directly in Markdown, JSONC, or Git history.
- Keep fixes made inside ignored source clones in a fork you control or in a reviewed patch under a tracked directory; otherwise those changes will not be included in commits to this workspace.

## Upstream projects

- [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (`2c60614`; MIT by its README, no licence file) — its four rules are word for word in `AGENTS.md`, section 16, so they apply in every project. The `karpathy-guidelines` skill holds the project's own files: examples, a `CLAUDE.md` to drop into another project, and the Cursor rule. `karpathy-coder` has tools that check code against the same rules
- [obra/superpowers](https://github.com/obra/superpowers)
- [mattpocock/skills](https://github.com/mattpocock/skills)
- [huggingface/skills](https://github.com/huggingface/skills)
- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)
- [mlflow/skills](https://github.com/mlflow/skills)
- [anthropics/skills](https://github.com/anthropics/skills)
- [remcocats/opencode-agents](https://github.com/remcocats/opencode-agents)
- [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) — additional skill/tool, separate from the seven core projects above
- [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) (MIT)
- [TiElixir/blender-anything](https://github.com/TiElixir/blender-anything), [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video), [xikhar/pixelcore](https://github.com/xikhar/pixelcore) and [erkamyaman/sleepytoken](https://github.com/erkamyaman/sleepytoken) (MIT); [DanteboIz420/immersive-section-skill](https://github.com/DanteboIz420/immersive-section-skill) (its own licence)
- 3D and design tools, each with a skill written here: [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta), [storytold/craft-anything](https://github.com/storytold/craft-anything), [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md), [facebookresearch/map-anything](https://github.com/facebookresearch/map-anything), [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), [Tencent-Hunyuan/Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2), [Poly Haven](https://polyhaven.com/) and [Claude 3D Builds](https://claude.com/resources/articles/claude-3d-builds)
- [Clipwing/skills](https://github.com/Clipwing/skills), [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) and [WordPress/openverse](https://github.com/WordPress/openverse) — sound design for videos (`real-sfx`, Earshot, the Openverse audio API)
