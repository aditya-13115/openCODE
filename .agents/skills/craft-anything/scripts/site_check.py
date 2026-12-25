"""Photograph a website with Craft Anything, and score a copy of it against the original.

  python site_check.py capture https://example.com captures/original
  python site_check.py capture http://127.0.0.1:5173 captures/copy
  python site_check.py compare captures/original captures/copy

Clean room only: it records what a visitor sees, never the page's code. Capturing opens the address in a private
Edge window without a screen, so run it only on sites the user agreed to. The output folder must not exist yet.

Read "compare" against its "blank page" column: an empty page already scores high when the original has much free space.
"""
import argparse
import json
import os
import queue
import shutil
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from pathlib import Path

DEFAULT = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/craft-anything-0.7.0/craft-anything-cli.exe"


def find_cli() -> str:
    for path in (os.environ.get("CRAFT_ANYTHING_CLI"), shutil.which("craft-anything-cli"), str(DEFAULT)):
        if path and Path(path).is_file():
            return path
    sys.exit("Craft Anything isn't installed. See 'Install' in the craft-anything skill.")


class Session:
    """One MCP session: the browser it opens lives only as long as the session does."""

    def __init__(self, cli: str) -> None:
        self.process = subprocess.Popen([cli, "--clean-room", "--allow-run", "mcp"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=lambda: [self.lines.put(line) for line in self.process.stdout], daemon=True).start()
        self.last = 0
        self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "site-check", "version": "1"}}, 30)
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, message: dict) -> None:
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def ask(self, method: str, params: dict, seconds: int) -> dict:
        self.last += 1
        self.send({"jsonrpc": "2.0", "id": self.last, "method": method, "params": params})
        end = time.time() + seconds
        while time.time() < end:
            try:
                answer = json.loads(self.lines.get(timeout=1))
            except queue.Empty:
                if self.process.poll() is not None:
                    sys.exit("Craft Anything stopped unexpectedly.")
                continue
            if answer.get("id") == self.last and "method" not in answer:
                if "error" in answer:
                    sys.exit(f"{method} failed: {answer['error'].get('message')}")
                return answer["result"]
        sys.exit(f"No answer to {method} after {seconds} seconds.")

    def tool(self, name: str, arguments: dict, seconds: int) -> None:
        result = self.ask("tools/call", {"name": name, "arguments": arguments}, seconds)
        if result.get("isError"):
            sys.exit(f"{name} failed: {result['content'][0]['text'][:600]}")

    def close(self) -> None:
        self.process.stdin.close()
        try:
            self.process.wait(10)
        except subprocess.TimeoutExpired:
            self.process.terminate()


def capture(url: str, folder: Path, widths: list[int]) -> None:
    if folder.exists():
        sys.exit(f"{folder} already exists. Choose a new folder.")
    folder.parent.mkdir(parents=True, exist_ok=True)
    session = Session(find_cli())
    try:
        session.tool("web_site_open", {"url": url}, 60)
        session.tool("web_site_capture", {"output_directory": str(folder.resolve()), "widths": widths}, 120)
        session.tool("web_site_close", {}, 20)
    finally:
        session.close()
    print(f"Saved {folder}: " + ", ".join(sorted(p.name for p in folder.iterdir())))


def blank_png(like: Path, colour: str, folder: Path) -> Path:
    """An empty page the size of the original, in its main background colour."""
    width, height = struct.unpack(">II", like.read_bytes()[16:24])
    row = b"\0" + bytes.fromhex(colour.lstrip("#")[:6]) * width
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path = folder / like.name
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))
    return path


def likeness(cli: str, before: Path, after: Path) -> dict:
    ask = {"before": {"path": str(before.resolve())}, "after": {"path": str(after.resolve())}, "common_area": True, "tolerance": 8}
    run = subprocess.run([cli, "web-pixels-compare", "--json", json.dumps(ask)], capture_output=True, text=True,
                         encoding="utf-8", timeout=60)
    answer = json.loads(run.stdout)
    if "error" in answer:
        sys.exit(f"{before.name}: {answer['error']['message']}")
    return answer["result"]


def words(page: dict) -> list[str]:
    return re.findall(r"\w+", " ".join(item.get("text") or "" for item in page.get("outline", [])).lower())


def compare(original: Path, copy: Path) -> None:
    cli = find_cli()
    names = sorted({p.name for p in original.glob("screenshot-*.png")} & {p.name for p in copy.glob("screenshot-*.png")},
                   key=lambda name: -int(name[11:-4]))
    if not names:
        sys.exit("The two folders have no screenshot width in common.")
    a, b = (json.loads((folder / "capture.json").read_text(encoding="utf-8")) for folder in (original, copy))
    colour = next((c["value"] for c in a["design"].get("backgrounds", []) if re.fullmatch(r"#[0-9a-f]{6}", c["value"])), "#ffffff")
    print("        this copy        blank page      page height")
    print("width   layout  detail   layout  detail  original / copy")
    with tempfile.TemporaryDirectory() as folder:
        for name in names:
            r = likeness(cli, original / name, copy / name)
            empty = likeness(cli, original / name, blank_png(original / name, colour, Path(folder)))
            print(f"{name[11:-4]:>5}   {r['layout_similarity']:6.0%}  {r['perceptual_similarity']:6.0%}   "
                  f"{empty['layout_similarity']:6.0%}  {empty['perceptual_similarity']:6.0%}  "
                  f"{r['sizes']['before']['height']} / {r['sizes']['after']['height']}")
    want, have = words(a), set(words(b))
    if want:
        print(f"text: {sum(word in have for word in want) / len(want):.0%} of the original's words are in the copy")
    for key in ("fonts", "font_sizes", "font_weights", "text_colors", "backgrounds", "radii", "max_widths"):
        want, have = ({item["value"] for item in d["design"].get(key, [])} for d in (a, b))
        if want != have:
            print(f"{key}: missing {sorted(want - have) or '-'} | extra {sorted(have - want) or '-'}")
    want, have = ([h.get("text") for h in d.get("headings", [])] for d in (a, b))
    if want != have:
        print(f"headings: original {want} | copy {have}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("capture")
    one.add_argument("url")
    one.add_argument("folder", type=Path)
    one.add_argument("--widths", default="1440,768,390", help="up to four page widths")
    two = commands.add_parser("compare")
    two.add_argument("original", type=Path)
    two.add_argument("copy", type=Path)
    args = parser.parse_args()
    if args.command == "capture":
        capture(args.url, args.folder, [int(w) for w in args.widths.split(",")])
    else:
        compare(args.original, args.copy)


if __name__ == "__main__":
    main()
