#!/usr/bin/env python3
"""Search the Openverse audio API (https://api.openverse.org, no key) for CC0 / CC-BY sounds and download candidates
into a library's _incoming folder, with full licence and attribution data in _incoming/manifest.jsonl.

  python -I openverse_fetch.py --lib "D:/Sounds/CC0-Library" --plan plan.json
  python -I openverse_fetch.py --lib "D:/Sounds/CC0-Library" --query "whoosh" --type whoosh --max-dur 2.5 --take 8

Nothing is accepted here: candidates wait in _incoming until vet_with_earshot.py has an Earshot reading for each
one and files it under its type folder (or _rejected). Standard library only. Anonymous Openverse limits are
100 requests/min and 1000/day; this script makes one search request per query and sleeps between them.

A plan is a JSON list of {"query", "type", "describe", "max_dur", "take"[, "min_dur", "licenses", "sources"]}:
"type" is the Real SFX catalog type (whoosh, impact, riser, click, typing, pop, chime, paper, glass, foley,
water, ambience, ui), "describe" is the plain-words description Earshot will score the sound against.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/audio/"
UA = "sfx-library-builder/1.0 (Openverse audio client)"
OK_EXT = {"mp3", "wav", "ogg", "oga", "flac", "aif", "aiff", "m4a", "opus"}
OK_LICENSES = {"cc0", "pdm", "by"}       # public domain, public-domain mark, attribution only
MAX_BYTES = 30 * 1024 * 1024


def slug(text, n):
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")
    return (s[:n].strip("-")) or "x"


def get_json(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1:
                wait = int(e.headers.get("Retry-After") or 30)
                print(f"  rate limited, waiting {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except urllib.error.URLError:
            if i < tries - 1:
                time.sleep(3 * (i + 1))
                continue
            raise


def download(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file larger than 30 MB")
    if len(data) < 1024:
        raise ValueError("file smaller than 1 kB")
    dst.write_bytes(data)
    return len(data)


def known_ids(lib):
    ids = set()
    man = lib / "_incoming" / "manifest.jsonl"
    if man.exists():
        for line in man.read_text(encoding="utf-8").splitlines():
            if line.strip():
                ids.add(json.loads(line)["openverse_id"])
    return ids


def run_query(lib, item, seen, dry):
    licenses = item.get("licenses", "cc0,by")
    params = {"q": item["query"], "license": licenses, "page_size": 20, "mature": "false"}
    if item.get("sources"):
        params["source"] = item["sources"]
    data = get_json(API + "?" + urllib.parse.urlencode(params))
    lo, hi = float(item.get("min_dur", 0.05)), float(item["max_dur"])
    took, skipped = 0, {"duration": 0, "licence": 0, "seen": 0, "format": 0, "sensitive": 0}
    inc = lib / "_incoming" / item["type"]
    inc.mkdir(parents=True, exist_ok=True)
    man = lib / "_incoming" / "manifest.jsonl"
    for r in data.get("results", []):
        if took >= int(item["take"]):
            break
        dur = (r.get("duration") or 0) / 1000.0
        ext = str(r.get("filetype") or Path(urllib.parse.urlparse(r.get("url", "")).path).suffix.lstrip(".")).lower()
        if r["id"] in seen:
            skipped["seen"] += 1; continue
        if str(r.get("license", "")).lower() not in OK_LICENSES:
            skipped["licence"] += 1; continue
        if not (lo <= dur <= hi):
            skipped["duration"] += 1; continue
        if ext not in OK_EXT or not str(r.get("url", "")).startswith("https://"):
            skipped["format"] += 1; continue
        if r.get("mature") or r.get("unstable__sensitivity"):
            skipped["sensitive"] += 1; continue
        name = f"{slug(r.get('title'), 40)}__{slug(r.get('creator'), 20)}__{r['id'][:8]}.{ext}"
        dst = inc / name
        entry = {
            "openverse_id": r["id"], "type": item["type"], "query": item["query"], "describe": item["describe"],
            "file": str(dst.relative_to(lib)).replace("\\", "/"), "title": r.get("title"), "creator": r.get("creator"),
            "creator_url": r.get("creator_url"), "license": r.get("license"), "license_version": r.get("license_version"),
            "license_url": r.get("license_url"), "landing_url": r.get("foreign_landing_url"), "source": r.get("source"),
            "provider": r.get("provider"), "file_url": r.get("url"), "duration_s": round(dur, 3),
            "attribution": r.get("attribution"), "status": "downloaded",
        }
        if dry:
            print(f"  would take {name} ({dur:.2f}s, {r.get('license')})")
        else:
            try:
                size = download(r["url"], dst)
            except Exception as e:      # one bad file must not stop the run; it is reported, not hidden
                print(f"  FAILED {r['id'][:8]} {r.get('title')!r}: {e}", file=sys.stderr)
                continue
            entry["bytes"] = size
            with man.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        seen.add(r["id"])
        took += 1
    print(f"{item['type']:9s} {item['query']!r}: {data.get('result_count', 0)} found, took {took}; skipped "
          + ", ".join(f"{k} {v}" for k, v in skipped.items() if v))
    return took


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lib", required=True, help="library root (created if missing)")
    ap.add_argument("--plan", help="JSON plan file (list of queries)")
    ap.add_argument("--query"); ap.add_argument("--type"); ap.add_argument("--describe")
    ap.add_argument("--max-dur", type=float, default=3.0); ap.add_argument("--min-dur", type=float, default=0.05)
    ap.add_argument("--take", type=int, default=8)
    ap.add_argument("--licenses", default="cc0,by", help="Openverse licence filter (default cc0,by)")
    ap.add_argument("--dry", action="store_true", help="search only, download nothing")
    a = ap.parse_args()
    lib = Path(a.lib)
    if a.plan:
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8-sig"))
    elif a.query and a.type:
        plan = [{"query": a.query, "type": a.type, "describe": a.describe or a.query, "max_dur": a.max_dur,
                 "min_dur": a.min_dur, "take": a.take, "licenses": a.licenses}]
    else:
        ap.error("give --plan, or --query and --type")
    seen = known_ids(lib)
    total = 0
    for i, item in enumerate(plan):
        if i:
            time.sleep(1.5)
        total += run_query(lib, item, seen, a.dry)
    print(f"total {'candidates' if a.dry else 'downloaded'}: {total} -> {lib / '_incoming'}")


if __name__ == "__main__":
    main()
