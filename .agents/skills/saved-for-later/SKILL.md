---
name: saved-for-later
description: "Use when a task could use a tool the user has saved but not installed: breaking down or remaking an existing video (rea-video), making videos or motion graphics in code (Remotion, video-shotcraft, raea), or memory shared between coding agents (agentmemory). Also when the user asks for Hindsight. Also when the user asks which tools are saved, or says to save one for later."
---

# Saved for later

Tools the user wants to keep in mind. **None of these is installed, and being on this list isn't permission to use one.**

## When one fits

1. First check the skills already installed: `video`, `video-sound-design`, `lemo-opuscar` and `real-sfx` cover many video jobs.
2. Suggest it in two lines: what it would add to this task, and what it needs (install, licence, cost, what leaves the computer, anything it adds outside the project). Name the way that needs no install too.
3. **Wait for a clear yes to that tool.** "Install raea" is a yes to raea; still say what it adds outside the project before running its installer. "Just get it done" isn't a yes: use the way that needs no install. A yes is for this task only. After a no, don't ask again in this task.
4. After a yes, read its README and any install script first. Install it for this project, not for the whole computer, and at a fixed version. If its installer can only add skills, hooks or MCP servers for every project, get a yes to that too.
5. At the end, say what was installed and how to remove it. If the user wants to keep it, give it a skill of its own and remove its row here.

## The list

Every command here is for after the yes.

| Tool | Suggest it when | Know before you ask |
|---|---|---|
| [rea-video](https://github.com/JuneYaooo/rea-video) | The user has a video and wants to know how each shot was made (filmed, AI or code) and how to remake it | Apache-2.0. Python 3.10+ and FFmpeg. It works on this computer; its optional video model (Gemini or Doubao, with a key) would send the video out. Its instructions are in Chinese. Remake the idea, not someone's brand, face or footage |
| [Remotion](https://github.com/remotion-dev/remotion) ([docs](https://www.remotion.dev/docs/)) | A video should be built in React: templates, many versions from data, captions | **Free for people and companies of up to 3; bigger companies need a paid licence**, so ask. Start: `npx create-video@<version>`. The installed `remotion` skill only covers walkthrough videos of Stitch designs, and needs the same yes |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | A product promo from the user's own pages and screenshots, cut to music | Apache-2.0, but built on Remotion, so the same company licence. It can also post to social media: never without a separate yes |
| [raea](https://github.com/shinyobjectz/raea) ([site](https://raea.io)) | Video, motion graphics, 3D or a small game drawn on the graphics card, or an editor to change the result by hand | Free app, paid extras; FSL-1.1 licence (not for building a rival product). New and unstable on Windows. Its installer adds its own skills to `~/.claude/skills` |
| [agentmemory](https://github.com/rohitg00/agentmemory) | The user keeps repeating the same background in Claude Code and OpenCode, or wants one memory for both | Apache-2.0. **It records coding sessions through hooks**, on this computer by default, so client data can end up in it. It overlaps with `lessons-learned` and Claude's own memory. Once installed, `agentmemory connect <agent> --dry-run` shows its changes first |
| [Hindsight](https://github.com/hindsightai/hindsight) ([docs](https://hindsight.ai/oss)) | **Never suggest it: only when the user asks for it by name** (their decision, 26 December 2026) | MIT. Long-term memory for agents, or for an app you build. Runs on this computer (`pip` or Docker, Windows supported) with its own database, and needs a model: an API key, a Claude plan or a local model. Its coding-agent package reads Git history and past sessions **by itself**, so client data ends up in it, and the text goes to the model you choose. Point clients at `http://localhost:8888`, because some use the paid Hindsight Cloud by default. It overlaps with `lessons-learned` and Claude's own memory; pick one of Hindsight and agentmemory |

Read on 25 and 26 December 2026. These projects change quickly: check the README again before suggesting a command.

## Save another one

Don't install it. In the openCODE repository (this skill's real folder is `.agents/skills/saved-for-later` there):

1. Read its page. If it can't be read, say so and don't guess. Check that it isn't in the list already.
2. Add a row: link, when to suggest it, licence, what it needs, what it sends or changes.
3. If it does something new, add that to this skill's description, or agents won't think of it.
4. Add the link to `links.txt` and to "Kept for later" in `docs/TOOLS.md`, then run `python generate-links-doc.py .`.
