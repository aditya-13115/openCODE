"""Open Blender with the MCP for Blender add-on running, in a profile of its own.

  python start_blender.py --open room.blend
  python start_blender.py --blender "C:/path/to/blender.exe"

Without --blender it looks at the BLENDER_EXE variable, PATH, then Program Files (newest version).

The person's normal Blender settings and add-ons are never touched: everything lives in --profile.
Needs uv. Blender must have a window; the add-on doesn't work with "blender -b".
"""
import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

VERSION = "2.7.0"
SETUP = """
import bpy, sys
bpy.context.preferences.view.show_splash = False
bpy.ops.preferences.addon_enable(module="blender_mcp")
bpy.context.preferences.addons["blender_mcp"].preferences.port = {port}
bpy.ops.blendermcp.start_server()
sys.stdout.flush()
"""


def find_blender(given: Path | None) -> Path:
    if given:
        if not given.is_file():
            sys.exit(f"Blender isn't at {given}")
        return given
    installed = sorted(Path(os.environ.get("ProgramFiles", "C:/Program Files")).glob("Blender Foundation/Blender */blender.exe"),
                       key=lambda p: [int(n) for n in re.findall(r"\d+", p.parent.name)])
    for path in (os.environ.get("BLENDER_EXE"), shutil.which("blender"), *reversed(installed)):
        if path and Path(path).is_file():
            return Path(path)
    sys.exit("Blender wasn't found. Install it (winget install BlenderFoundation.Blender) or pass --blender <path>.")


def listening(port: int) -> bool:
    try:
        socket.create_connection(("127.0.0.1", port), 1).close()
        return True
    except OSError:
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--blender", type=Path, help="path to blender.exe")
    parser.add_argument("--open", type=Path, help="a .blend file to open")
    parser.add_argument("--port", type=int, default=9876)
    parser.add_argument("--profile", type=Path, default=Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "blender-mcp-profile")
    parser.add_argument("--behind", action="store_true", help="open a small window behind the others")
    args = parser.parse_args()
    blender = find_blender(args.blender)
    if args.open and not args.open.is_file():
        sys.exit(f"No file at {args.open}")
    if listening(args.port):
        sys.exit(f"Port {args.port} is in use: Blender with the add-on is probably open already.")
    env = dict(os.environ, BLENDER_USER_RESOURCES=str(args.profile.resolve()), DISABLE_TELEMETRY="true",
               BLENDERMCP_NO_UPDATE_CHECK="1", PYTHONUTF8="1")  # without UTF-8 the installer crashes on Windows
    addons = args.profile / "scripts/addons"
    if not (addons / "blender_mcp.py").exists():
        addons.mkdir(parents=True, exist_ok=True)
        subprocess.run(["uvx", f"mcp-for-blender@{VERSION}", "install-addon", "--addons-dir", str(addons)], env=env, check=True)
    start = args.profile / "start.py"
    start.write_text(SETUP.format(port=args.port), encoding="utf-8")
    command = [str(blender)] + ([str(args.open.resolve())] if args.open else [])
    command += ["--no-window-focus", "-p", "50", "50", "700", "500"] if args.behind else []
    log = args.profile / "blender.log"
    with log.open("w") as out:
        process = subprocess.Popen(command + ["--python", str(start)], env=env, stdout=out, stderr=subprocess.STDOUT)
    for second in range(1, 61):
        time.sleep(1)
        if process.poll() is not None:
            sys.exit(f"Blender closed by itself (code {process.returncode}). See {log}")
        if listening(args.port):
            return print(f"Ready after {second} s on port {args.port}. Blender process {process.pid}. Log: {log}")
    sys.exit(f"Blender is open, but the add-on didn't answer in 60 s. See {log}")


if __name__ == "__main__":
    main()
