"""Fetch one brand's DESIGN.md from VoltAgent/awesome-design-md (MIT), at a fixed, reviewed commit.

  python get_design.py apple                      saves ./DESIGN.md
  python get_design.py linear.app --out docs/DESIGN.md

Brand names are the first column of references/brands.md. It never overwrites a file.
"""
import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

COMMIT = "990a5dcc995de6690a4af28ad65c2cad0b2eb475"  # 2026-12-21
BASE = f"https://raw.githubusercontent.com/VoltAgent/awesome-design-md/{COMMIT}/design-md"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("brand")
    parser.add_argument("--out", type=Path, default=Path("DESIGN.md"))
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", args.brand):
        sys.exit("Use the brand's folder name from references/brands.md, such as apple or linear.app.")
    if args.out.exists():
        sys.exit(f"{args.out} already exists. Pick another name with --out; don't replace the project's own design file.")
    try:
        with urllib.request.urlopen(f"{BASE}/{args.brand}/DESIGN.md", timeout=30) as reply:
            text = reply.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        sys.exit(f"No file for '{args.brand}' ({error.code}). Look the name up in references/brands.md.")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    credit = f"\n<!-- From github.com/VoltAgent/awesome-design-md, {args.brand}, commit {COMMIT[:8]}. MIT License, Copyright (c) VoltAgent. -->\n"
    args.out.write_text(text.rstrip() + "\n" + credit, encoding="utf-8", newline="\n")
    print(f"Saved {args.out} ({len(text) // 1024} KB)")
    without_sans = re.sub(r"sans[- ]serif", "", text, flags=re.I)
    for word in ("serif", "italic"):
        lines = [n for n, line in enumerate(without_sans.splitlines(), 1) if re.search(word, line, re.I)]
        if lines:
            print(f"Check: '{word}' on lines {', '.join(map(str, lines[:8]))}. This owner wants no serif or italic text.")
    fonts = dict.fromkeys(f.split(",")[0].strip(" \"'") for f in re.findall(r'fontFamily:\s*"([^"]+)"', text))
    if fonts:
        print("Fonts named: " + ", ".join(fonts) + ". Brand fonts usually need a licence; use the file's substitute.")


if __name__ == "__main__":
    main()
