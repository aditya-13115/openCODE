"""Search and download free (CC0) textures, HDRIs and models from Poly Haven.

  python polyhaven.py search textures wood floor
  python polyhaven.py search hdris evening --limit 5
  python polyhaven.py get wood_floor_deck --out assets/floor
  python polyhaven.py get evening_field --out assets/sky
  python polyhaven.py get ArmChair_01 --out assets/chair

Defaults suit a phone: 1k size, JPG colour, normal and packed AO/roughness/metal maps, HDR for skies.
Each file is checked against Poly Haven's own checksum. Files that already exist are left alone.
"""
import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
AGENT = {"User-Agent": "polyhaven-asset-script/1.0"}  # Poly Haven asks for a name on every request


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as reply:
        return reply.read()


def search(kind: str, words: list[str], limit: int) -> None:
    found = []
    for name, info in json.loads(fetch(f"{API}/assets?type={kind}")).items():
        text = " ".join([name, info["name"], *info.get("tags", []), *info.get("categories", [])]).lower()
        if all(word.lower() in text for word in words):
            found.append((info.get("download_count", 0), name, info))
    for _, name, info in sorted(found, key=lambda f: (-f[0], f[1]))[:limit]:
        print(f"{name}  |  {', '.join(info.get('categories', [])[:5])}  |  https://polyhaven.com/a/{name}  |  preview {info['thumbnail_url'].split('?')[0]}?width=512")
    print(f"{len(found)} found, most downloaded first")


def save(item: dict, path: Path) -> int:
    if path.exists():
        print(f"kept    {path} (already there)")
        return 0
    data = fetch(item["url"])
    if hashlib.md5(data).hexdigest() != item["md5"]:
        sys.exit(f"{path.name} doesn't match Poly Haven's checksum. Nothing was saved for it; try again.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"saved   {path}  {len(data) / 1024:.0f} KB")
    return len(data)


def pick(options: dict, key: str, what: str) -> dict:
    if key not in options:
        sys.exit(f"No {what} '{key}'. Available: {', '.join(options)}")
    return options[key]


def get(asset: str, size: str, maps: list[str], image: str, background: bool, out: Path) -> None:
    try:
        name = urllib.parse.quote(asset, safe="")
        info = json.loads(fetch(f"{API}/info/{name}"))
        kind = info["type"]  # 0 HDRI, 1 texture, 2 model
        files = json.loads(fetch(f"{API}/files/{name}"))
    except urllib.error.HTTPError as error:
        sys.exit(f"Poly Haven has no asset '{asset}' ({error.code}). Use search first; names are case-sensitive.")
    total = 0
    if kind == 0:
        item = pick(pick(files["hdri"], size, "size"), "hdr", "format")
        total += save(item, out / Path(urllib.parse.urlparse(item["url"]).path).name)
        if background:
            total += save(files["tonemapped"], out / f"{asset}.jpg")
    elif kind == 1:
        for name in maps:
            item = pick(pick(pick(files, name, "map"), size, "size"), image, "format")
            total += save(item, out / Path(urllib.parse.urlparse(item["url"]).path).name)
    else:
        item = pick(pick(files["gltf"], size, "size"), "gltf", "format")
        total += save(item, out / Path(urllib.parse.urlparse(item["url"]).path).name)
        for name, part in item.get("include", {}).items():
            target = (out / name).resolve()
            if not target.is_relative_to(out.resolve()):
                sys.exit(f"Refused a file outside the folder: {name}")
            total += save(part, out / name)
    if info.get("dimensions"):
        print("size    " + " x ".join(f"{side / 1000:g}" for side in info["dimensions"]) + " m in real life")
    print(f"total   {total / 1024 / 1024:.1f} MB  |  CC0, no credit needed  |  https://polyhaven.com/a/{asset}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("search")
    one.add_argument("kind", choices=["textures", "hdris", "models"])
    one.add_argument("words", nargs="+")
    one.add_argument("--limit", type=int, default=12)
    two = commands.add_parser("get")
    two.add_argument("asset")
    two.add_argument("--out", type=Path, required=True)
    two.add_argument("--size", default="1k", help="1k, 2k, 4k, 8k")
    two.add_argument("--maps", default="Diffuse,nor_gl,arm", help="textures only")
    two.add_argument("--image", default="jpg", choices=["jpg", "png", "exr"], help="textures only")
    two.add_argument("--background", action="store_true", help="HDRIs only: also save the sky as a JPG picture")
    args = parser.parse_args()
    if args.command == "search":
        search(args.kind, args.words, args.limit)
    else:
        get(args.asset, args.size, args.maps.split(","), args.image, args.background, args.out)


if __name__ == "__main__":
    main()
