"""Start a new 3D property project from the finished one: the engine, scripts and free assets, without the old project's data.

  python new_project.py "D:/CODIN PLAYGROUND/<new folder>" --name "Project name" --words "builder,project" [--from <folder>] [--code-only]

--words      names that must never be readable on the published site; the check in web/tests/locked.mjs looks for them
--from       the project to start from (default: D:/CODIN PLAYGROUND/Business 1). It is only read, never changed
--code-only  leave out the free assets (0.3 GB) and Blender (1.3 GB): enough for the page, but nothing can be built in Blender

Never copied: passcode, .env files, phone numbers, logs, business notes, brochure, map, baked light, packed rooms and towers.
Stops if the new folder already holds anything.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TEXT = {".py", ".ts", ".tsx", ".mjs", ".js", ".json", ".css", ".html", ".md", ".sh", ".ps1", ".toml", ".yaml", ".txt"}
PACKED = re.compile(r"^(web/public/(flat|site|plans)|\.claude)/")  # the old building, and its copy of this skill: the shared one is newer
ASSETS = ("models", "textures", "hdri", "patterns", "averages.json")  # not reference/ (the brochure) and not osm/ (its map)
LOG = "# {}\n\nAppend only, newest at the end. No passcodes, phone numbers or other private data.\n"
HANDOFF = """# Handoff

Read this first when picking the project up. Updated as work happens.

**Last updated:** not started

## Where we are
- Online now: nothing
- On this laptop: the engine only. No towers, plans or rooms yet

## To do, in order
1. Brochure in assets-src/reference/, then web/public/project.json

## Decisions (who, when)

## Not checked yet
- Real iPhone, iPad and Safari
"""


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dest", type=Path)
    p.add_argument("--name", required=True)
    p.add_argument("--words", required=True)
    p.add_argument("--from", dest="src", type=Path, default=Path("D:/CODIN PLAYGROUND/Business 1"))
    p.add_argument("--code-only", action="store_true")
    a = p.parse_args()
    src, dest = a.src.resolve(), a.dest.resolve()
    words = [w.strip().lower() for w in a.words.split(",") if w.strip()]
    if not (src / "web/lock.mjs").exists() or not (src / "blender/bake.py").exists():
        sys.exit(f"{src} is not the finished project: web/lock.mjs or blender/bake.py is missing")
    if dest == src or src in dest.parents:
        sys.exit("The new folder must lie outside the finished project")
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} already holds files. Nothing was copied")
    if not words:
        sys.exit("--words needs at least one name")

    text = (src / "web/tests/locked.mjs").read_text(encoding="utf-8")
    found = re.search(r'named: (\[[^\]]+\])\.filter', text)
    if not found:
        sys.exit("web/tests/locked.mjs no longer lists the names to look for. Nothing was copied")
    old = json.loads(found[1])

    # what git knows is free of secrets and build results; blender/ is not in git, so it is filtered here
    tracked = subprocess.run(["git", "-C", str(src), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0")
    for f in tracked:
        if f and not PACKED.match(f) and (src / f).is_file():
            copy(src / f, dest / f)
    for f in (src / "blender").rglob("*"):
        rel = f.relative_to(src)
        if f.is_file() and rel.parts[1] != "out" and "__pycache__" not in rel.parts and not (rel.parts[1] == "plans" and f.suffix == ".json"):
            copy(f, dest / rel)
    if not a.code_only:
        for name in ASSETS:
            f = src / "assets-src" / name
            if f.is_dir():
                shutil.copytree(f, dest / "assets-src" / name)
            elif f.exists():
                copy(f, dest / "assets-src" / name)
        shutil.copytree(src / ".tools", dest / ".tools")

    page = dest / "web/public/project.json"
    data = json.loads(page.read_text(encoding="utf-8"))
    data.update(name=a.name, place="", whatsapp="", walk=[])  # towers and types stay as a pattern until the new ones are typed in
    page.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    lock = dest / "web/tests/locked.mjs"
    lock.write_text(text.replace(found[1], json.dumps(sorted({*old, *words}))), encoding="utf-8", newline="\n")

    for empty in ("assets-src/reference", "assets-src/osm", "blender/out"):  # fetch_osm.py and make_bedding.py write here and do not make them
        (dest / empty).mkdir(parents=True, exist_ok=True)
    (dest / "docs/engineering").mkdir(parents=True, exist_ok=True)
    (dest / "docs/engineering/AGENT_WORK_LOG.md").write_text(LOG.format("Work log"), encoding="utf-8", newline="\n")
    (dest / "docs/engineering/AGENT_ERROR_LOG.md").write_text(LOG.format("Error log"), encoding="utf-8", newline="\n")
    (dest / "HANDOFF.md").write_text(HANDOFF, encoding="utf-8", newline="\n")

    # nothing private may have come along
    code = src / "web/.passcode"
    secret = code.read_text(encoding="utf-8").strip().lower() if code.exists() else ""
    phone = json.loads((src / "web/public/project.json").read_text(encoding="utf-8")).get("whatsapp", "")
    left, count = [], 0
    for f in dest.rglob("*"):
        if not f.is_file() or ".tools" in f.parts or "assets-src" in f.parts:
            continue
        count += 1
        if f.name == ".passcode" or f.name.startswith(".env"):
            sys.exit(f"STOP: {f} must not be here")
        if f.suffix in TEXT:
            t = f.read_text(encoding="utf-8", errors="replace").lower()
            if any(s and s in t for s in (secret, phone)):
                sys.exit(f"STOP: a passcode or phone number of the old project is in {f}")
            if f != lock and any(w in t for w in old):
                left.append(f.relative_to(dest).as_posix())
    print(f"{count} files in {dest}")
    print("The old project's name is still in (comments and examples, replace as you go):", *left or ["none"], sep="\n  ")
    print("Next: put the brochure in assets-src/reference/, then references/new-building.md in the skill")


main()
