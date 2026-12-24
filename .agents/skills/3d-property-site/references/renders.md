# Renders: from the brochure to packed rooms

Run everything from `blender/`. `<id>` is a floor plan. Two short forms used below:

- `guard` = `pwsh -NoProfile -File guard.ps1`
- `uvpy` = `uv run --no-project --python 3.12 --with numpy --with pillow --with openexr python`

## Commands, in order

| Step | Command |
|---|---|
| Map | `python fetch_osm.py <lat> <lon> 1300` |
| More free assets, only if needed | add to the lists in `fetch_assets.py`, run it, then `uvpy averages.py`: without its average a scan stops the build. Our own art and rugs: `make_patterns.py`, `make_quiet.py`, `make_more.py` |
| Bedding, once per project (writes `out/bedding.blend`) | `guard empty make_bedding.py` |
| Plan from the brochure's vectors | `uv run --no-project --python 3.12 --with pymupdf python -I plans/extract.py <brochure.pdf>` |
| Shapes for the 3D plans | `uv run --no-project --python 3.12 --with shapely python plans/shapes.py` |
| Check the plan, no Blender | `python check_plan.py <id>` |
| Build | `guard -NoCard empty build.py <id>` |
| Check shapes and walking | `guard -NoCard out/flat_<id>.blend check_faces.py`, the same with `walk.py <id>` |
| Light, trial then final | `sh bake.sh 8 .25 <id> <room>` ; `sh bake.sh 64 1 <id> [rooms]` |
| Pack | `uvpy prepare_web.py <id> [rooms]` ; after changing only colours `uvpy prepare_web.py <id> looks` (6 s) |
| Outside | `guard empty site_bake.py 64 1 model <tower ids> base near mid far city sky trees`. Name the pieces: without names it also draws the window views, at the wrong quality |
| Window views | `guard empty site_bake.py 32 1 views` (reads `web/src/flats/<id>.ts`; needs nothing lit before it; draws only views without a `.done` mark: move it aside after moving an eye) |
| 3D plans | `guard empty plan_bake.py 64` |
| Pack the outside | `uvpy prepare_site.py [site or plans]`, then `prepare_web.py` for each plan again (window views) |

Name the rooms for `bake.sh` when a plan has others than its built-in list. Steps to add a plan: new-building.md and the top of `flat/layouts/__init__.py`.
`prepare_site.py` skips what is not there without failing: read its output and look at the page.
`tower_model.py` newer than its light makes every finished outside piece count as old: do not save it without need.

## Shapes

- Take walls from the PDF's vector drawing, not from pictures. Compare every room with the printed size.
- Metres. State where north is and prove it with a road or neighbour on the map. North pointed **down** on the first brochure, and the first window showed the wrong view (ERR-004).
- Not in brochures, so assumed and written down: 3.0 m ceilings, 2.4 m doors, 3.2 m from floor to floor, window heights.
- Walls reach a few millimetres past each opening. A 2 mm slit shines as a dotted line in the light (ERR-049).
- Pieces lying in one plane or closer than 1 cm flicker from far away. `apart.py` moves them 1 cm apart (ERR-057).
- Name the texture layer `UVMap` (ERR-001). Join pieces before working out which way faces look; open sheets such as curtains state the side that is seen. Blender's stills draw both sides and hide the fault, the browser does not (ERR-006).
- Joined objects get a name nobody else has. Blender adds `.001` to a taken name, and 14 rooms exported the wrong curtain (ERR-030). Keep the check that refuses parts of another room.
- In scripts that select faces, switch to faces-only mode first (ERR-008).
- Furniture: leave a way in (two showers could not be entered). Pick standing places from the walking grid.
- Glass walls between two rooms are closed for walking but open for looking (ERR-055).

## Materials and designs

- Light and colour are stored apart. A design is a list of materials in `materials.py`, so extra designs cost no light.
- Scans carry their own strong colour. Set the colour you want with `level` (average linear colour) and let the script correct the scan (ERR-002). Look at a scan before using it: "boucle" was a tartan.
- Polished walls mirror every ceiling lamp. Honed (`rough` about .3) for walls, polished for floors.
- Art, rugs and textiles are drawn by our own scripts, so there is no licence to track. Record the licence of everything else.
- Believable cloth is simulated once and saved. Cut off hems that crumple.

## Light

What is stored: diffuse light only, direct and indirect, no colour. Walls and large furniture as pictures (1024 to 2048 by room size), cloth and plants and small parts per point, metals as reflections only, lamps unlit.

Settings that worked: 64 samples, detail 1, four separate batches, each cleaned with OIDN (white and flat as hints, memory limit 500 MB), then averaged. 512 samples are not needed.

- The room you see is lit by its neighbours: keep them in the scene, but leave out the lamps of far rooms.
- Glowing objects that are only background must not count as lamps. City haze made 1.4 million faces lamps and used up the samples: set `emission_sampling` to `NONE` (ERR-034).
- Lamps appear in reflections as small glowing balls of the lamp's real size (about 3.6 cm).
- Fill the gaps between patches with **cleaned** light, never with raw grain: that made stripes.
- Baths came out three times brighter than bedrooms at first. Compare rooms side by side.

The bake stops by itself, and must keep doing so, when: a map is black, a saved file differs from memory by more than 1%, a part belongs to another room, or marked and removed faces differ in number.

## A laptop that survives the night

`guard.ps1` runs Blender at low priority and ends it with itself. It starts at 78 °C or cooler and stops after 15 s at 87 °C, or below 2 GB of free memory. `bake.sh` waits for a cool card and 5 GB free (`NEED=4` lowers it), tries a room 20 times and gives up after 12 h.

- Work comes in bursts of about 5 s, each saved. Files are written under another name and then renamed, so none is half finished.
- `<room>.done` holds the quality, so a trial never passes for the final. Raise `LAYOUT` in `bake.py` after changing how parts are joined or unwrapped.
- Ask for the temperature seldom (30 to 90 s): each question wakes and warms the card (ERR-037).
- The processor shares the cooler. Previews drawn on it kept the card too hot to start (ERR-051).
- Large pictures are drawn in four overlapping strips (ERR-058).
- If a night run is planned, tell the owner once that the laptop must stay plugged in and awake.

## Packing

`prepare_web.py` and `prepare_site.py` do all of this. Keep it when changing them:

- Shapes: meshopt, positions 15 bit, texture coordinates 16 bit. Surface pictures WebP 512, 1024 to 2048 only for large floors and rugs, shared between plans by content, plus quarter-size copies for weak devices.
- Light pictures: WebP quality 90 with the peak stored per map. Higher quality does not remove colour steps; the page's `evenLight` does (ERR-046).
- Whole numbers that do not fit must stop the script. 16 bits wrapped round and put giant walls across the site (ERR-021).
- Importing these scripts runs them. Never import one to "try" it: it writes into `web/public`.

## Fault table

| You see | First suspect | Not the cause |
|---|---|---|
| Light map black | `use_persistent_data` kept a scene with the room hidden (ERR-005); then metal (has no diffuse light), points hidden under a neighbour (ERR-011) | the lamps |
| Picture in the browser darker or flatter than Blender | Metal not treated as matte while baking; lamps missing in reflections (ERR-010) | tone mapping alone |
| Darks too bright, room grey and flat | Saving switched to screen colours. Setting a Blender picture's file name or format resets its colour space (ERR-041). Test with a ramp of known values | exposure |
| Camouflage patches | Too few samples because something glowing counts as a lamp | the cleaner |
| Fine grain on plain doors | Batches averaged before cleaning; clean each, then average (ERR-042) | samples (more made it worse) |
| Faint pink and green steps | 8-bit light pictures (ERR-046) | WebP quality |
| White hairline between two pieces | A face of which only a sliver shows was set aside as hidden (ERR-043) | reflections |
| Half the cupboards grey | Reflection box of the neighbouring room (ERR-053) | material |
| Black slabs on a slid-out floor | False room backs left standing (ERR-028) | light |
| Outside grey and washed out | Guessed haze. Take its colour from the photographed sky (ERR-019) | sky brightness |
| Job ends without a reason | Only one of the two outputs was kept (ERR-013) | Blender |
| `STOPPED` at night | Heat or memory: run the same line again | lower quality |

## Looking at a room

Every named place, both directions through every doorway, each design: even walls, clean corners, no slits, right curtain, plants not black, lamps where the glow is, view on the correct side, things standing on the floor, nothing in the way of a person.
