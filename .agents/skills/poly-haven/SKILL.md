---
name: poly-haven
description: "Use when a 3D scene, game, render or website needs a free texture, material, HDRI, sky, environment light or ready-made model such as wood, stone, fabric or furniture, or when the user names Poly Haven."
---

# Poly Haven

About 900 textures, 1,000 HDRIs and many models, all CC0: free for client work, no credit needed, no account.

```
python <this skill>/scripts/polyhaven.py search textures wood floor
python <this skill>/scripts/polyhaven.py get wood_floor_deck --out assets/floor
python <this skill>/scripts/polyhaven.py search hdris evening
python <this skill>/scripts/polyhaven.py get golden_bay --out assets/sky
python <this skill>/scripts/polyhaven.py get sofa_02 --out assets/sofa
```

1. Search the project for assets it already has.
2. Search, open the preview pictures it prints, then give the user two to four links to choose from. Tags mislead: night skies also match "overcast". The look is their decision.
3. Get the smallest size that looks right. The default is 1k; add `--size 2k` for something seen up close.

## Use the files

| File | Meaning | three.js |
|---|---|---|
| `_diff_` | colour | `map`, with `colorSpace = SRGBColorSpace` |
| `_nor_gl_` | surface bumps | `normalMap`, no colour space |
| `_arm_` | shadow, roughness and metal in one picture | same file for `aoMap`, `roughnessMap`, `metalnessMap`, no colour space. For metal also set `metalness: 1` |
| `.hdr` | light and sky | `HDRLoader` (`RGBELoader` before r180), `EquirectangularReflectionMapping`, then `scene.environment` |

- `nor_gl` suits three.js and Blender. `nor_dx` is for Unreal and DirectX.
- Set `RepeatWrapping` on every map, and match the repeat to the real size, which `get` prints.
- A light map or baked light already holds the light. Adding an HDRI on top makes the scene too bright.

## Phones

A 1k texture set is about 1.5 to 2.2 MB and a 1k HDRI about 1.5 MB. Shrink them with FFmpeg:

```
ffmpeg -i wood_diff_1k.jpg -quality 80 wood_diff.webp
ffmpeg -i sky_1k.hdr -vf scale=512:256 light.hdr
ffmpeg -i sky.jpg -vf scale=2048:-1 -quality 75 sky.webp
```

Use the small HDR for light only. For a sky people see, add `--background` to `get`: it saves the full picture as JPG (large, so always shrink it). Check the download size and speed in Edge's phone view, then on a real phone.

## Rules

- Copy files into the project. Don't load them from Poly Haven's servers on a live page.
- An app that calls their API for its users must show a "Powered by Poly Haven" credit. Files you downloaded need none.
- Asset names are case-sensitive.
