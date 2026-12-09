#!/usr/bin/env python3
"""contrast.py: WCAG 2.x contrast ratio between colour pairs. Standard library only.

  python -I contrast.py "#9ca3af" "#ffffff"          # one pair
  python -I contrast.py "#9ca3af/#fff" "#b91c1c/#fff"  # several fg/bg pairs

Thresholds: 4.5:1 normal text, 3:1 large text (>= 24px, or >= 18.66px bold), 3:1 UI parts and icons.
Exit code 1 if any pair is below 3:1 (fails every category). Accepts #rgb, #rrggbb and rgb(r,g,b).
"""
import re
import sys


def parse(c: str) -> tuple[float, float, float]:
    c = c.strip()
    m = re.fullmatch(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*[\d.]+)?\s*\)", c)
    if m:
        return tuple(int(x) / 255 for x in m.groups())  # type: ignore[return-value]
    h = c.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"unrecognised colour: {c!r}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def luminance(rgb) -> float:
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(fg: str, bg: str) -> float:
    a, b = sorted((luminance(parse(fg)), luminance(parse(bg))), reverse=True)
    return (a + 0.05) / (b + 0.05)


def main(argv: list[str]) -> int:
    pairs = []
    if len(argv) == 2 and "/" not in argv[0]:
        pairs = [(argv[0], argv[1])]
    else:
        for arg in argv:
            fg, _, bg = arg.partition("/")
            pairs.append((fg, bg or "#ffffff"))
    if not pairs:
        print(__doc__)
        return 2
    worst = 99.0
    for fg, bg in pairs:
        r = ratio(fg, bg)
        worst = min(worst, r)
        verdict = ("PASS text+UI" if r >= 4.5 else "PASS large text + UI/icons only" if r >= 3
                   else "FAIL everything")
        print(f"{fg} on {bg}: {r:.2f}:1  {verdict}")
    return 1 if worst < 3 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
