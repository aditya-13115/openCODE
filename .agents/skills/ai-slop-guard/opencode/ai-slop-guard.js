// ai-slop-guard for OpenCode: runs the same check as the Claude Code hook (slop_scan.py --hook)
// before every shell command an agent runs, and blocks risky ones (deletes outside the project,
// git reset --hard, force push, database resets, terraform destroy, TLS off, pasted credentials).
//
// Install: copy this file to ~/.config/opencode/plugins/ai-slop-guard.js (setup-opencode.ps1 does it).
// Overrides: AI_SLOP_GUARD_PYTHON (Python to run), AI_SLOP_GUARD_SCRIPT (path to slop_scan.py).
// Turn off: delete ~/.config/opencode/plugins/ai-slop-guard.js and restart OpenCode.
//
// Fails closed: if the check can't run (no Python, no script, a crash, a timeout), the command is blocked.
// Only a default export: OpenCode 1.x treats every exported function as a plugin.
import { spawnSync } from "node:child_process"
import { existsSync } from "node:fs"
import { homedir } from "node:os"
import { join, resolve } from "node:path"

const SHELL_TOOL = /^(bash|shell|sh|powershell|pwsh|cmd|terminal)$/i
const str = (v) => (typeof v === "string" && v ? v : undefined)

function scriptPath() {
  const candidates = [
    process.env.AI_SLOP_GUARD_SCRIPT,
    join(homedir(), ".claude", "skills", "ai-slop-guard", "scripts", "slop_scan.py"),
    process.env.OPENCODE_WORKSPACE &&
      join(process.env.OPENCODE_WORKSPACE, ".agents", "skills", "ai-slop-guard", "scripts", "slop_scan.py"),
  ].filter(Boolean)
  return candidates.find((p) => existsSync(p)) ?? candidates[0]
}

function pythonPath() {
  if (process.env.AI_SLOP_GUARD_PYTHON) return process.env.AI_SLOP_GUARD_PYTHON
  const win = process.platform === "win32"
  const uv = join(homedir(), ".local", "bin", win ? "python.exe" : "python3")
  return existsSync(uv) ? uv : win ? "python" : "python3"
}

function guard(tool, args, projectDir) {
  if (!SHELL_TOOL.test(String(tool ?? "")) || typeof args?.command !== "string") return
  // The OpenCode process usually runs from the home folder, so process.cwd() is only a last resort.
  const base = str(projectDir) ?? process.cwd()
  const workdir = str(args.workdir) ?? str(args.cwd) ?? str(args.directory)
  const payload = JSON.stringify({
    tool_name: tool,
    cwd: workdir ? resolve(base, workdir) : base,
    tool_input: { command: args.command },
  })
  const run = spawnSync(pythonPath(), ["-I", scriptPath(), "--hook"], {
    input: payload,
    encoding: "utf8",
    timeout: 10_000,
    windowsHide: true,
  })
  if (run.status === 0) return
  if (run.status === 2) throw new Error((run.stderr || "ai-slop-guard blocked this command.").trim())
  const why = run.error ? run.error.message : `exit ${run.status ?? run.signal}`
  throw new Error(
    `ai-slop-guard could not check this command (${why}${run.stderr ? `: ${run.stderr.trim().slice(0, 300)}` : ""}), ` +
      "so it was blocked to be safe. Do not retry it. Tell the user: fix Python or the script path " +
      "(AI_SLOP_GUARD_PYTHON, AI_SLOP_GUARD_SCRIPT), run the command themselves, or delete " +
      "~/.config/opencode/plugins/ai-slop-guard.js to turn the guard off.",
  )
}

export default {
  id: "ai-slop-guard",
  // OpenCode 2.x
  async setup(ctx) {
    // 2.2.6 puts the project folder in ctx.location.directory (checked with a probe plugin).
    const dir = str(ctx?.location?.directory) ?? str(ctx?.directory) ?? str(ctx?.project?.directory)
    await ctx.tool.hook("execute.before", (event) => guard(event.tool, event.input, dir))
  },
  // OpenCode 1.x
  async server(input) {
    return {
      "tool.execute.before": async (info, output) => guard(info.tool, output.args, input?.directory),
    }
  },
}
