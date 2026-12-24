# Checking

## What to run

From `web/`. `npm run preview` serves the build at `http://127.0.0.1:4173/`.

| Check | Command | When |
|---|---|---|
| Types | `npx tsc --noEmit` | every change |
| Walking, camera, looks, packing, forms | `npm test` | every change |
| Eleven screen sizes, used like a visitor | `node tests/devices.mjs <address> <folder for pictures> [touch, mouse, use, states or sound]` | the matching group after a change, all five before release |
| The published version | `npm run build:locked`, then `node tests/locked.mjs <address> <folder>` | release, and again on the public address |
| The service | in `api/`: `uv run python -m pytest -q` | when `api/` or the form changes |
| Plan, shapes, walking | `check_plan.py`, `check_faces.py`, `walk.py` in `blender/` | every change of shape |

Types, unit tests and the service's tests are independent: run them side by side in one call. Run one group of `devices.mjs` at a time, and none while Blender runs.

First project, last run: unit 186, touch 35, mouse 30, use 74, states 39, sound 7, locked 14, service 31, all passed.

**A new project straight from `new_project.py`:** types, `npm run build` and the 31 service tests pass, and `build:locked` refuses without a passcode, as it should. `guide`, `rooms`, `walking` and `wear` cannot start, all ten tests in `site.test.ts` and one in `pages.test.ts` fail, because there are no rooms, towers or plans yet. Any other failure in the untouched copy is real. Do not switch these off. Several expect the old building's numbers and stay red, or turn red, with new data: new-building.md lists what to rewrite and how.

## Checks no command does

Do these by looking, and say in the report which you did.

- Each room from each named place, in each design, and both ways through every doorway. The gap check looks at hundreds of views for outdoors showing through; its dots are too coarse for a 2 mm slit.
- Towers: each side, by day and night, nearest and farthest zoom, a slid-out floor in each tower.
- Zoom slowly from end to end and watch for flicker.
- Leave a home and come back, on a computer and on a phone size: is the building still there? Phones load it anew, computers keep it, and only one of them had the fault.
- Turn the phone while a panel is open. Tap the lowest and highest floor of the lift.
- A download that fails, a slow one, and one that returns.
- Contrast against the real picture.

## Writing a check

- It must fail on the broken version first. Put the fault back once and see it caught.
- Use the real event: `page.tap` on a touch context for touch faults, a mouse for mouse faults. A fault on phones only does not show with a mouse.
- Wait for `main.ready`, not for a number of seconds.
- Leave out elements that are not drawn: a hidden button measures 0 by 0 at the corner (ERR-062). Then check that exactly one visible one is there.
- Playwright's `evaluate` counts as a visitor's touch. For "does the sound wait for a touch" let the page report by itself.
- Use the limit the visitor has: walls, noise and thin lines that only move are not flicker. A wrong measure cost more time than the fault (ERR-057).
- Walk paths are checked in steps of 3 cm, so allow 3 cm at corners.
- Both ends of an agreement in one test: page and service, Blender's file and the page's reader.
- A check that takes longer than about a minute is split by group, room or view.
- Never loosen a check to get a pass. If it is wrong, say why in the log.

## Browser

Edge, quiet and private, as set in `tests/edge.mjs`. Close every browser and server you started, by its own id. Do not touch the owner's Edge windows.

## Reporting

PASS with the count, FAIL with the output, NOT RUN with the reason. Always NOT RUN so far: a real iPhone, a real iPad, Safari, a truly slow graphics card. Emulated sizes do not show Safari's memory limits. Ask the owner to try the Wi-Fi link when it suits them, and go on without waiting.

## Logs

- `HANDOFF.md`: where things stand, the next command, decisions with date. For whoever comes next.
- `AGENT_WORK_LOG.md`: request, start, changes, checks with results, what is left. Times from the clock.
- `AGENT_ERROR_LOG.md`: number, expected, seen, cause ("not confirmed" if so), fix, proof, status. Wrong guesses stay in: they save the next person the same detour.
- Append with an editor. Never overwrite or shorten.
