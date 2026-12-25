---
name: mcp-for-blender
description: "Use when the user wants Claude Code or OpenCode to work inside an open Blender window, names MCP for Blender, blender-mcp or the official Blender connector for Claude, or sees 'Could not connect to Blender' or a missing Blender add-on. For scripted renders with no window, use Blender's command line instead."
---

# MCP for Blender

Connects the agent to a Blender window the user can watch: run Blender Python, look at the view, read the scene, bring in free assets. Third party, GPL-3.0, once called `blender-mcp`.

**Use it to shape a scene together with the user.** For long or unattended renders, run Blender hidden with a script, as `3d-property-site` does. The add-on doesn't work with `blender -b`. For how to model, unwrap, light and export well, load `blender-core` too (it needs Blender 5.2 or newer).

## Two different projects, both called blender-mcp

| | MCP for Blender (used below) | Official Blender connector |
|---|---|---|
| Made by | A third party | [The Blender developers](https://projects.blender.org/lab/blender_mcp), GPL-3.0 |
| Good for | Building with the agent, free assets from Poly Haven | Understanding and fixing big scenes, Blender's own manual and Python reference. It can also run Python |
| Where | Claude Code and OpenCode, with the steps below | Easiest in the Claude desktop app: add **Blender** from its [connector directory](https://claude.ai/directory/connectors/ant.dir.gh.blender.blender-mcp), then the add-on from [its page](https://www.blender.org/lab/mcp-server/) |
| Tried here | Yes, Blender 4.5 | No. Version 1.0.3 was read on 25 December 2026; its guide names Blender 5.1 |

Use one at a time: each needs its own add-on in Blender. If the user says "the official one" or works in the desktop app, suggest the right column.

## Connect (per project)

1. Is Blender already open with the user's work? Ask which they want:

   **A. Reopen the file (safer).** They save and close it first: the same file open twice can overwrite itself. Then start Blender with the add-on in its own profile. Their settings stay untouched, but their own add-ons aren't there.

```
python <this skill>/scripts/start_blender.py --open room.blend
```

   It finds Blender through `--blender <path>`, the `BLENDER_EXE` variable, PATH or Program Files. The first run downloads the add-on.

   **B. Keep the open window.** Set `PYTHONUTF8=1` and run `uvx mcp-for-blender@2.7.0 install-addon`. In Blender the user enables "Interface: MCP for Blender" under Preferences > Add-ons, presses N in the 3D view, opens the MCP tab and clicks the start button. This changes their normal Blender: from then on the add-on starts with it. (From the project's guide; not tried here.)

2. Add the server to the project after the user agrees, then restart the agent. Claude Code asks the user to approve the project's server.

Claude Code:

```
claude mcp add blender -s project -e DISABLE_TELEMETRY=true -e BLENDER_MCP_SAFE_MODE=1 -- uvx mcp-for-blender@2.7.0
```

OpenCode 2, in the project's `opencode.jsonc`:

```json
{ "mcp": { "servers": { "blender": {
  "type": "local",
  "command": ["uvx", "mcp-for-blender@2.7.0"],
  "environment": { "DISABLE_TELEMETRY": "true", "BLENDER_MCP_SAFE_MODE": "1" }
} } } }
```

3. Call `get_addon_status`, then `get_scene_info`. Only one agent at a time.

Don't use the one-line installer or `uvx mcp-for-blender setup` here: it also adds the server to every other AI app it finds (`setup --dry-run` shows which).

## Work

1. Save the .blend first, and again before each big change.
2. Work in metres and in small steps. Name every object.
3. After each step call `look`. Judge the picture, not the "executed successfully" line.
4. End with a camera view or a render, and save.

## Safety

- The agent's code runs inside Blender with the user's rights. Safe mode blocks files, programs and the network. Only the user may turn it off.
- The add-on's port (9876) has no password. Keep it on this computer.
- Ask before anything that costs money or uploads: `generate_3d`, `generate_image`, `generate_video`, `generate_gaussian_world`, `rig_model` with Tripo or Meshy, `render_cloud`.
- Without `DISABLE_TELEMETRY=true` it sends anonymous usage records.
- Assets found with `search_assets`: Poly Haven is free to use; check the licence of each Sketchfab and Poly Pizza model.

## If it doesn't connect

| Message | Do this |
|---|---|
| Could not connect to Blender | Run `start_blender.py`; the port must match on both sides |
| Port 9876 is in use | Another Blender with the add-on is open |
| `UnicodeEncodeError` while installing the add-on | Set `PYTHONUTF8=1` (the script does) |
| Rejected by safe mode | Rewrite the code with `bpy`, `bmesh` and `mathutils` only |
