# A new building: what to type in, what to rewrite

Everything not named here is engine. Leave it alone.

## Names, decided once

| | Rule | Why |
|---|---|---|
| Tower id | One small letter, the same in `project.json`, `tower_model.py` (`BLOCKS`), `prepare_site.py`, `site_bake.py`, `web/src/site/loadSite.ts` (`PICTURES`) | `route.ts` reads only one letter: with another id, links and reloads break |
| Floor plan id | Letters and digits, starting with a letter: `t1`, `t2` … It is a Python file, a TypeScript name and a folder | |
| **Never `c`** as a plan id | `build.py`, `flat/rooms.py`, `prepare_web.py` and `site_bake.py` treat it as the first project's own flat, with light in `out/warm` | A tower may be called C: its id is `c`, its plan is not |
| `NAMES` in `flat/layouts/__init__.py` | Every new id, and `c` and the other old ones taken out. Keep the old files: others import from them | A missing id is silently built as a style of plan `c` |
| Balcony | `balcony` always belongs to `bed3`. For any other room use another name, such as `terrace` | Built into `bake.py`, `walk.py`, `openings.ts` |
| Every plan has a part called `living` | `build.py` and `walk.py` start there | |

Two flats of one type on a floor: the second gets `dx`, metres along the tower. A mirrored or turned flat has other light and another north: give it its own id.
One type in several towers gets the window view of the first tower that uses it. Give it its own id where the difference would mislead.

## `web/public/project.json`

Replace the old towers and types; types are in `web/src/project/types.ts`.

- `floors`: first and last, `[2, 18]`. They must fit `tower_model.py` (`FIRST, LAST`: the lowest and highest storey **drawn**, 3 and 22 for homes on 4 to 22), `site_view.py` (`FLOOR` looked out of, `TOP`), and `site_bake.py` (`tm.level(14)`, the floor the window views are taken from, and floor 12, the lit one). `DECK = level(3)` and `top = level(4)` in `podium()` put the garden there: change both when homes start lower.
- `types.<id>.rooms`: `[name, size, x, y]`. Size as `12'0" × 14'0"` with the sign ×, not the letter x. x and y are the middle of the room in plan metres, so fill them in **after** `extract.py` has its scale and origin. Bedroom names contain "edroom". Each name also stands in `ROOM` in `check_plan.py`.
- `whatsapp`: country code first, digits only, or empty. `walk`: see the build order.

**Printed size and drawing differ:** build as drawn, show the size as printed, write the reason in `KNOWN` in the layout file so `check_plan.py` accepts it, and tell the owner in the next message. First make sure that the scale is right: then only single rooms differ, not all.

## Plans from the brochure

`plans/extract.py`: `TYPES` (page and part of the page), `SCALE`, `ORIGIN`, and `GREY`, the fill colours of walls and floors **in that brochure**. Print the fills that occur first; with wrong ones `shapes.py` ends with `KeyError: 'wall'`.
`plans/shapes.py`: `HOME`, the rectangles that hold each home without lift and stairs. Its keys are the plans it works through, so the old ids must go.
If the plans are pictures and not vectors, there is nothing to extract: measure walls from the printed sizes and write the layout by hand. `shapes.py` and `prepare_web.py` still need `plans/<id>.json`: write it in the form `extract.py` gives, at least walls and white floor. Say in the first message to the owner that a CAD file or vector PDF would be exact.

A layout file (`flat/layouts/<id>.py`) follows the list at the top of `flat/layouts/__init__.py`. Copy the nearest old one. `ab1.py` is the ordinary case; `c.py` builds its living room in a special way (`LIVING`).
A room is built by a function in `BUILD` (`build.py`) or by one named in the plan's `DESIGNS`. **A room with neither is left out without a word**: compare the parts in the "BUILT" line with your list.

## Surroundings, before any room is lit

`build.py` puts our own building, the towers opposite, the map and the sun into every flat's scene. With the old ones in place all rooms get the wrong light.

| File | What |
|---|---|
| `fetch_osm.py <lat> <lon> 1300` | The map. Roads are fetched to 0.6 of the radius, and the far ground picture reaches 1300 m |
| `site_map.py` | `TILT` (north), `PX` and the zero point in `plan()`, where the map pin lies in `from_map()`, `WALLS`, `ROADS`, `PATHS`, the box in `mapped()` that leaves out our own site |
| `site_view.py` | What lights the **rooms**: floor height, `FLOOR`, `TOP`, towers opposite, `courtyard()`, our own block and the tree areas in `outside()`, sun |
| `tower_model.py` | What people **see**: `BLOCKS`, floors, `module()`, `crown()`, `LOBBY`, `ROOF`, garden (`POD`, `DECK`, `GARDEN`, `podium()`, `beds()`, `trees()`), `WALLS` once more |
| `site_bake.py` | Lists of towers (one missing in `main()` is skipped without a word), middle of the ground pictures (`NEAR`, `MID`, `FAR`), `DECKS`, road lines, areas for trees, lamps, middle of the city, cameras, `SUN` |
| `surroundings.py` | The old main road, which it leaves dark: `OURS` and the test beside it |
| `prepare_site.py`, `plan_bake.py`, `bake.py` (`WIDTHS`, exception for `ab1`), `bake.sh` | Lists only |

Check it before lighting with `pwsh -NoProfile -File guard.ps1 empty site_bake.py 8 .5 look`, a quick picture of the whole model: our site in the gap, roads where the map has them, north right, neighbours not inside our walls.
That picture does **not** show `site_view.py`. So also open a built `out/flat_<id>.blend` from above (`preview.py`, or a camera of your own): the flat in its tower, the towers opposite in the right place, the sun from the right side.

**What counts as out of date:** rooms compare only with their `.blend` file, outside pieces and window views only with `tower_model.py`. After a change in `site_map.py`, `site_view.py` or the map, build the flats again. After a change there, in `site_bake.py` or of an `eye` in `flats/<id>.ts`, move the `.done` marks of the pieces it touches aside, or the old picture stays.

## Page

- `web/src/flats/<id>.ts` for each plan before its rooms are lit, named in `flats/index.ts`: places to stand (from the walking grid), `outside` with the point each window view is taken from. `site_bake.py views` reads this file, so it comes **before** the window views. The page waits for every picture named in `outside`: leave the list empty until they exist.
- `web/src/site/SiteWorld.tsx`: `roam` (where the camera may look), `shot()` (how each tower is seen), which towers face north. `loadSite.ts`: `PICTURES`.
- The page needs an entry in `flat.json` for every room in sight. With one room packed it stops with an error: light the rooms in sight of it at trial quality first.
- Until step 5 the start page has no towers to show: open `#v=<tower>/<flat>/walk` directly.

## Tests written for the old building

They do not turn green by themselves. Rewrite the expected values from the new `project.json` and plans, worked out by hand, never by copying what the code answers. The rule each test checks stays.

| File in `web/tests/` | Tied to |
|---|---|
| `looks.test.ts` | Tower letters, 133 homes, first floor 4, home C 1401. Passes in the fresh copy and fails when the new towers are typed in |
| `pages.test.ts` | Home C 1401, numbers of floors |
| `site.test.ts` | Kinds of tower, the camera's box, how many pictures are loaded (12, 22, 24, 21) |
| `rooms`, `guide`, `walking` | Rooms and places of the first plan |
| `devices.mjs` | Addresses at the top (`PAGES`), tower names, floors and flat numbers further down, at least 9 plan labels |
| `locked.mjs` | The address of a home, and the **list of private files** it tries to read. With names that do not exist it passes and proves nothing. It also cannot recognise `project.json` and `.bin` files. Put in real names, and list the build as in security-release.md |
