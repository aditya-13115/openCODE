#!/usr/bin/env python3
"""Give every downloaded candidate an Earshot reading and file it: accepted sounds move to <lib>/<type>/ and get a
row in <lib>/catalog.csv (the sorted-pack catalog Real SFX reads); the rest move to <lib>/_rejected/<type>/.
Every reading is kept in <lib>/earshot_readings.jsonl, and <lib>/CREDITS.md is rewritten from the accepted files.

Run it with the Python that has earshot installed (the uv tool), once per batch; models load once:
  "%APPDATA%/uv/tools/earshot/Scripts/python.exe" -I vet_with_earshot.py --lib "D:/Sounds/CC0-Library"

Accept rule (Earshot's own calibrated scales):
  match verdict 'strong' or 'plausible' (z >= 2.5) for the entry's description,
  the description wins the forced choice against the other types' descriptions (p_vs_alts >= 0.5),
  and realness is not 'likely code-synthesized'.
"""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

TYPE_WORDS = {
    "whoosh": "a fast whoosh of air passing by", "impact": "a heavy impact hit",
    "riser": "a rising swell that builds up tension", "click": "a small plastic button click",
    "typing": "typing on a computer keyboard", "pop": "a short pop sound", "chime": "a bright bell chime",
    "paper": "paper being handled", "glass": "a glass clinking", "foley": "a small object handled on a table",
    "water": "water dripping or splashing", "ambience": "a quiet steady room tone", "ui": "an interface notification",
}
Z_MIN, P_MIN = 2.5, 0.5
CAT_FIELDS = ["file", "type", "source", "earshot_match", "earshot_z", "earshot_p_vs_alts", "earshot_realness",
              "earshot_p_real", "duration_s", "license", "creator", "landing_url", "openverse_id"]


def read_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def write_credits(lib, rows):
    lines = ["# Credits for this sound library", "",
             "Collected through the Openverse API (https://openverse.org). CC BY sounds must be credited wherever the",
             "film is published; CC0 / public-domain sounds need no credit and are listed for traceability.", ""]
    for lic, title in (("by", "CC BY (attribution required)"), ("cc0", "CC0 (no attribution required)"),
                       ("pdm", "Public Domain Mark")):
        group = [r for r in rows if r["license"] == lic]
        if not group:
            continue
        lines += [f"## {title}", ""]
        for r in sorted(group, key=lambda r: r["file"]):
            lines.append(f"- `{r['file']}`: {r['attribution'] or r['source']} ({r['landing_url']})")
        lines.append("")
    (lib / "CREDITS.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lib", required=True)
    ap.add_argument("--limit", type=int, default=0, help="vet at most N pending files (0 = all)")
    a = ap.parse_args()
    lib = Path(a.lib)
    man_p = lib / "_incoming" / "manifest.jsonl"
    entries = read_jsonl(man_p)
    pending = [e for e in entries if e["status"] == "downloaded"]
    if a.limit:
        pending = pending[: a.limit]
    if not pending:
        print("nothing to vet")
        return
    from earshot import api          # imported late: --help works without the models
    readings_p = lib / "earshot_readings.jsonl"
    cat_p = lib / "catalog.csv"
    cat_rows = list(csv.DictReader(cat_p.open(encoding="utf-8"))) if cat_p.exists() else []
    counts = {"accepted": 0, "rejected": 0, "error": 0}
    for i, e in enumerate(pending, 1):
        src = lib / e["file"]
        alts = [w for t, w in TYPE_WORDS.items() if t != e["type"] and w != e["describe"]]
        try:
            m = api.match(str(src), e["describe"], alts=alts)
            r = api.realness(str(src))
        except Exception as ex:      # a broken download is recorded, never silently accepted
            e["status"], e["error"] = "error", str(ex)[:300]
            counts["error"] += 1
            print(f"[{i}/{len(pending)}] ERROR {e['file']}: {ex}", file=sys.stderr)
            continue
        ok = (m.get("z") or -9) >= Z_MIN and (m.get("p_vs_alts") or 0) >= P_MIN \
            and r.get("verdict") not in ("likely code-synthesized", "silent", "error")
        why = [] if ok else [x for x, bad in (
            (f"z {m.get('z')} < {Z_MIN}", (m.get("z") or -9) < Z_MIN),
            (f"p_vs_alts {m.get('p_vs_alts')} < {P_MIN}", (m.get("p_vs_alts") or 0) < P_MIN),
            (f"realness {r.get('verdict')}", r.get("verdict") in ("likely code-synthesized", "silent", "error")))
            if bad]
        dest_dir = lib / (e["type"] if ok else f"_rejected/{e['type']}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / src.name
        shutil.move(str(src), str(dest))
        rel = str(dest.relative_to(lib)).replace("\\", "/")
        reading = {"openverse_id": e["openverse_id"], "file": rel, "describe": e["describe"],
                   "match_verdict": m.get("verdict"), "z": m.get("z"), "p_vs_alts": m.get("p_vs_alts"),
                   "realness": r.get("verdict"), "p_real": r.get("p_real"), "accepted": ok, "why_rejected": why,
                   "match_summary": m.get("summary"), "realness_summary": r.get("summary")}
        with readings_p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reading, ensure_ascii=False) + "\n")
        e["status"], e["file"] = ("accepted" if ok else "rejected"), rel
        if ok:
            cat_rows.append({"file": rel, "type": e["type"],
                             "source": e.get("title") or src.stem, "earshot_match": m.get("verdict"),
                             "earshot_z": m.get("z"), "earshot_p_vs_alts": m.get("p_vs_alts"),
                             "earshot_realness": r.get("verdict"), "earshot_p_real": r.get("p_real"),
                             "duration_s": e.get("duration_s"), "license": e.get("license"),
                             "creator": e.get("creator"), "landing_url": e.get("landing_url"),
                             "openverse_id": e["openverse_id"]})
        counts["accepted" if ok else "rejected"] += 1
        print(f"[{i}/{len(pending)}] {'ACCEPT' if ok else 'reject'} {e['type']:8s} z {m.get('z'):+.2f} "
              f"p {m.get('p_vs_alts'):.2f} {r.get('verdict')} ({r.get('p_real')}) {src.name}"
              + ("" if ok else f"  <- {'; '.join(why)}"), flush=True)
        # write state after every file so an interrupted run loses nothing
        man_p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in entries), encoding="utf-8")
    with cat_p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAT_FIELDS)
        w.writeheader()
        w.writerows(cat_rows)
    accepted = [x for x in entries if x["status"] == "accepted"]
    write_credits(lib, [{"file": x["file"], "license": x.get("license"), "attribution": x.get("attribution"),
                         "source": x.get("title"), "landing_url": x.get("landing_url")} for x in accepted])
    print(f"done: {counts}; library holds {len(accepted)} accepted sounds; catalog {cat_p}")


if __name__ == "__main__":
    main()
