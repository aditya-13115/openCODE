# Tools

Everything this workspace uses: programs, MCP servers, plugins, skill sources and keys. To set it all up on a new computer, see [Start from zero](../README.md#start-from-zero-on-a-new-computer).

- What each skill does: [`SKILLS.md`](SKILLS.md)
- Every link, including all Git repositories the skills mention: [`LINKS.md`](LINKS.md)
- What is missing on this computer: `.\start-from-zero.ps1 -Check`

## Programs

`start-from-zero.ps1` installs all of these. "Last used" is the version this workspace worked with on 25 December 2026.

| Program | For | Install | Last used |
|---|---|---|---|
| [Git](https://gitforwindows.org) | Everything | `winget install --id Git.Git -e` | 2.56 |
| [Node.js](https://nodejs.org) LTS | OpenCode, `npx`, web projects, Sculta | `winget install --id OpenJS.NodeJS.LTS -e` | 26.13 |
| [uv](https://docs.astral.sh/uv/) | Python and Python tools | `winget install --id astral-sh.uv -e` | 0.13.7 |
| Python 3.12 (from uv) | Skill scripts and the safety guard | `uv python install 3.12 --default` | 3.12.13 |
| [Claude Code](https://code.claude.com/docs/en/setup) | Main coding agent | `irm https://claude.ai/install.ps1 \| iex` | 2.1.358 |
| [OpenCode](https://opencode.ai) 2 ([repo](https://github.com/anomalyco/opencode)) | Second coding agent | `npm install -g @opencode/cli@2` | 2.2.6 |
| [FFmpeg](https://ffmpeg.org) | Video, sound, pictures | `winget install --id Gyan.FFmpeg -e` | 9.0.2 |
| [Earshot](https://github.com/Leonxlnx/earshot) | Listening to and checking sound | `uv tool install --python 3.12 "earshot[listen,mcp,measure,images] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5"` | 1.0.0 |
| [agent-browser](https://github.com/vercel-labs/agent-browser) | Browser checks | `npm install -g agent-browser` | 0.41.2 |
| [GitHub CLI](https://cli.github.com) | Pull requests | `winget install --id GitHub.cli -e` | 2.106 |
| [Vercel CLI](https://vercel.com/docs/cli) | Vercel deploys | `npm install -g vercel` | 68.6 |
| [Render CLI](https://render.com/docs/cli) | Render deploys | `winget install --id Render.CLI -e` | 2.37 |
| [PowerShell 7](https://github.com/PowerShell/PowerShell) | Shell | `winget install --id Microsoft.PowerShell -e` | 7.6.11 |
| [Microsoft Edge](https://www.microsoft.com/edge) | The browser agents use | Comes with Windows | |

Added with `-Extras`:

| Program | For | Notes |
|---|---|---|
| [Blender](https://www.blender.org/download/) | `blender-*`, `blender-anything`, `mcp-for-blender`, `3d-property-site` | `winget install --id BlenderFoundation.Blender -e`. The `blender-*` skills need 5.2 or newer; `3d-property-site` keeps its own 4.5 |
| [Craft Anything](https://github.com/storytold/craft-anything) 0.7.0 | `craft-anything` | Checksum and signature are checked, then it is unpacked to `%LOCALAPPDATA%\Programs` |
| Earshot's listening models | `earshot`, `real-sound`, `video-sound-design` | About 1.1 GB, `earshot doctor --fetch` |

Installed by hand, not by the script:

| Program | For | Install | Notes |
|---|---|---|---|
| [SleepyToken](https://github.com/erkamyaman/sleepytoken) 1.1.0 | Unfinished ideas, worked on at night | `npm install -g sleepytoken@1.1.0` | Read [the README section](../README.md#additional-tool-sleepytoken) first. Kept switched off until the owner asks |
| [Explainer Video](https://github.com/doorlessai/explainer-video)'s engine, `e01d841` | `explainer-video` | [Four commands in the README](../README.md#additional-skills-explainer-videos-and-pixel-art) | About 520 MB in `~/.cache/doorlessai` |

Run on demand, nothing to install: [Sculta](https://github.com/wrong-nebula/sculta) (`npx -y sculta-3d@0.5.1`), [gltf-transform](https://github.com/donmccurdy/glTF-Transform) (`npx @gltf-transform/cli`), the [skills CLI](https://github.com/vercel-labs/skills) (`npx skills`).

## MCP servers

Set up in both Claude Code and OpenCode, for every project:

| Server | For | Address or command | Sign-in |
|---|---|---|---|
| `context7` | Current library documentation | `https://mcp.context7.com/mcp` | None |
| `chrome-devtools` | Driving and inspecting a browser | `npx -y chrome-devtools-mcp@latest` ([repo](https://github.com/ChromeDevTools/chrome-devtools-mcp)) | None |
| `earshot` | Listening to sound | `earshot mcp` | None |
| `stitch` | Google Stitch designs | `https://stitch.googleapis.com/mcp` | `STITCH_API_KEY` |
| `figma` | Figma files | `https://mcp.figma.com/mcp` | In the browser |
| `huggingface` | Models, datasets, demos | `https://huggingface.co/mcp?login` | In the browser |
| `skill-issue` | [Skill Issue](https://skill-issue.in), a library of agent skills | `https://skill-issue.in/api/mcp` | In the browser, if asked |

Sign in with `/mcp` in Claude Code, and `opencode mcp auth <name>` in OpenCode.

Added to one project only, when a task needs it:

| Server | Command | Skill |
|---|---|---|
| `blender` | `claude mcp add blender -s project -e DISABLE_TELEMETRY=true -e BLENDER_MCP_SAFE_MODE=1 -- uvx mcp-for-blender@2.7.0` ([repo](https://github.com/ahujasid/mcp-for-blender)) | `mcp-for-blender` |
| Official Blender connector | In the Claude desktop app: add Blender from the [connector directory](https://claude.ai/directory/connectors/ant.dir.gh.blender.blender-mcp) ([repo](https://projects.blender.org/lab/blender_mcp)). Not tried here | `mcp-for-blender` |
| `sculta` | `claude mcp add sculta -s project -- npx -y -p sculta-3d@0.5.1 sculta-mcp --root .` | `sculta` |
| `craft-anything` | `craft-anything-cli setup --dry-run` shows it first | `craft-anything` |

The Vercel plugin brings its own server. Connectors such as Gmail or Google Sheets belong to the Claude account and come back when you sign in.

## Plugins

| Plugin | Claude Code | OpenCode |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | `superpowers@claude-plugins-official` | `superpowers@git+https://github.com/obra/superpowers.git` |
| [Vercel](https://github.com/vercel/vercel-plugin) | `vercel@claude-plugins-official` | |
| `ai-slop-guard` (written here) | Hook in `settings.json` | `~/.config/opencode/plugins/ai-slop-guard.js` |
| `pick-skills` (written here) | `SessionStart` hook in `settings.json` | `~/.config/opencode/plugins/pick-skills.js` |

Claude Code gets its plugins from [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official).

## Where the skills come from

`.agents/skills` is stored in this repository, so it needs no download. `setup-opencode.ps1` fetches the four sources below at the versions listed; `-Latest` takes the newest instead.

| Source | Version | Date |
|---|---|---|
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `1be8e34` | 2026-10-10 |
| [anthropics/skills](https://github.com/anthropics/skills) | `dbd4588` | 2026-10-09 |
| [mlflow/skills](https://github.com/mlflow/skills) | `6303169` | 2026-11-04 |
| [remcocats/opencode-agents](https://github.com/remcocats/opencode-agents) (agents and commands) | `79110ed` | 2025-11-28 |

Every other source, with its skills and notes, is in [`SKILLS.md`](SKILLS.md).

## Kept for later

Saved, not installed: [rea-video](https://github.com/JuneYaooo/rea-video), [Remotion](https://github.com/remotion-dev/remotion), [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft), [raea](https://github.com/shinyobjectz/raea), [agentmemory](https://github.com/rohitg00/agentmemory) and [Hindsight](https://github.com/hindsightai/hindsight) (only when you ask for it by name). The [`saved-for-later`](../.agents/skills/saved-for-later/SKILL.md) skill tells agents when to suggest one, and to wait for a yes before using it.

## Keys

Never stored in this repository. In PowerShell, paste the key at the prompt so it stays out of the history:

```powershell
[Environment]::SetEnvironmentVariable('STITCH_API_KEY', (Read-Host 'Key' -MaskInput), 'User')   # PowerShell 7
```

| Name | For | Needed |
|---|---|---|
| `STITCH_API_KEY` | The `stitch` server | For Stitch |
| `HF_TOKEN` | Hugging Face skills | For private models, training and uploads |
| `GEMINI_API_KEY` | Pictures in `design`; second opinions in `real-sfx` and `earshot` | Optional |
| `TOGETHER_API_KEY` | Pictures in `hallmark` | Optional |

Other names that appear in the skills belong to services you'd only need for that one task.

## Not in this repository

Copy these from the old computer or a backup:

| What | Where | Without it |
|---|---|---|
| Project folders | Your own repositories | Clone each one |
| `.env` files and keys | Each project, and the Windows user variables | Create them again |
| Claude's memory and past chats | `%USERPROFILE%\.claude\projects` | Claude starts without them |
| Sound library | `D:\Sounds\CC0-Library` | Build it again: see [Sound design](../README.md#additional-skills-and-tools-sound-design-for-videos) |
| Lemo-Opuscar styles | `~\lemo-opuscar`, `~\lemo-my-styles` | The first is downloaded again; your own styles aren't |
| Claude Code looks and model choice | `%USERPROFILE%\.claude\settings.json` | Choose them again |

## Keep this page true

After adding a tool, change this page, then run:

```powershell
python generate-skills-doc.py .
python generate-links-doc.py .
.\start-from-zero.ps1 -Check
```
