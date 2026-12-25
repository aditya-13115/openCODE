---
name: sculta
description: "Use when a task needs a 3D part or simple object made from code, such as a printable bracket, enclosure, gear, thread, flange or prop, or when STL, STEP, 3MF, GLB or OBJ files must be converted, measured or checked before printing. Also when the user names Sculta or wants a 3D model without opening Blender."
---

# Sculta

Small 3D modeller that runs from one command. You write a short script; it returns exact sizes, files and a picture. Nothing to install: Node runs it. The first run downloads it.

## Make a part

1. Settle the sizes. If one is missing, choose it, and say so in the answer.
2. Write `part.sculta` (use a file; PowerShell has no `<` input):

```
units("mm")
bracket = box(60, 40, 5, z0=0)
  | cut(cyl(2.75, 20), at=[(-20, 0, 2.5), (20, 0, 2.5)])
  | mat("steel", color=(0.55, 0.68, 0.85), metallic=0.9, roughness=0.25)
features(bracket)
```

3. Build everything in one go:

```
npx -y sculta-3d@0.5.1 eval --strict --critique --profile print --scene --out part.stl,part.step,part.3mf,part.glb --render part.png --view quad --size 1024 part.sculta
```

4. Read the reply. Good is `OK`, `WT=ok NM=0 B=0` (closed, no bad edges) and the `size` you wanted. `features()` lists each hole: it must say `arc=360deg` and the right `d=`. **`OK` alone isn't enough**: a plate whose holes break out through its edge also says `OK` (`arc=265deg`, `wall_min=0.13`). Keep `wall_min` at 1.2 mm or more for printing.
5. Open the PNG and look at it. A closed shape can still be the wrong shape.

| Need | Use |
|---|---|
| Check or measure an existing file | `npx -y sculta-3d@0.5.1 inspect file.stl` (also 3MF, GLB, OBJ, PLY, FBX; **not STEP**) |
| Change an existing file | `a = load("file.stl")` in the script, with `--unit mm` |
| Dimensioned drawing | add `--draw part.svg` |
| All commands of the language | `npx -y sculta-3d@0.5.1 spec` |
| Detailed objects, limits, curves | `spec --topic patterns`, `limits`, `curves`, `deform`, `scene` |

## Easy to get wrong

- `cyl(radius, height)`: the first number is the radius.
- Shapes are centred on 0,0,0 unless `z0=` or `at=` is given. Z is up.
- Make a cutting shape taller than the part. Overlap joined parts by about 0.02.
- A screw needs a looser hole than its name: 5.5 mm for M5, 4.5 for M4, 3.4 for M3.
- Several parts: name each one, start helper names with `_`, and keep `--scene`. Without it only the last part is saved.
- Put a hole's centre at least twice the screw's diameter from an edge. Ask whether the screw head must sit flush (countersunk).
- Rounded upright corners: `| bevel(vertical, 3, segs=8)`.
- STL has no units: tell the slicer millimetres. GLB comes out in metres with Y up, ready for three.js and Blender.
- It writes STEP but can't read it. To check a part you also need as STEP, inspect the STL made in the same run, then search the STEP text for `.MILLI.` and `CYLINDRICAL_SURFACE` (true round holes). Its part name is always `sculta_part`, so give the file a clear name.
- `--strict` failing means the shape is broken. Fix the script; don't use `--no-strict`.
- For a real-looking object, a block model isn't finished. Read `spec --topic patterns`, then improve it two or three times from the picture.

## When something else fits better

- Rooms, light, realistic pictures: Blender (`mcp-for-blender`, `3d-property-site`).
- Moving parts, a push test, a stress estimate: `claude-3d-builds`. It opens Sculta's STEP and STL files.
- An object from a photo: `hunyuan3d`.

## Safety and licence

- Only from npm (`sculta-3d`) or github.com/wrong-nebula/sculta. The project says other download sites aren't theirs.
- For someone else's script, add `--no-fs` (native version) or read it first.
- The tool is GPL-3.0. Running it is fine; shipping its package inside our product is a licence question to raise first.
- It also has an MCP server. The commands above already work in Claude Code and OpenCode, so add it only if the user asks: `claude mcp add sculta -s project -- npx -y -p sculta-3d@0.5.1 sculta-mcp --root .`
