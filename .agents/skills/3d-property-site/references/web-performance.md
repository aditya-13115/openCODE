# The 3D page: speed, sharpness, loading, camera

React 19, three.js 0.188, @react-three/fiber 9, Vite 8, TypeScript. One canvas for towers, plans and walk (`web/src/scene/Stage.tsx`). The engine already does everything here. Use this list when you change it, and to find a fault.

## Drawing

- Draw only when something moves (`frameloop="demand"`; `invalidate()` or `wake()` asks for a picture). A still page costs nothing.
- React draws nothing while the view turns. Moving values live in plain objects, not in state.
- Baked light only: no live lamps, no shadow maps, no effects over the whole picture. AgX tone mapping.
- Compile materials before showing them (`compileAsync`), upload one picture per task (`initTexture`), free the decoded picture afterwards.
- Shader text is patched by search and replace. Each patch must stop loudly when its search text is missing, or a three.js update silently removes it.
- A lost graphics context gets a new canvas after 1.5 s.

## What each device gets

Decided from what the device can do (`scene/device.ts`), never from its name. Processor cores are no help: iPhones and iPads always say 2.

| | low | middle | high |
|---|---|---|---|
| Light pictures | 1024 | full | full |
| Surface pictures | 512 | full | full |
| Rooms kept besides those in sight | 3 | 6 | 8 touch, 15 mouse |
| Rooms with full-size light | 1 | 2 | 3 touch, 15 mouse |
| Dots while moving, at first / when still | 1.3 M / 2.6 M | 2.6 M / 8.4 M | 2.6 M / 8.4 M |

- A phone that runs out of memory throws the page away without a word. A mark in `sessionStorage` shows it, and the next start asks for one level less.
- Sharpness (`scene/quality.ts`): fewer dots while moving when frames take over 21 ms, never under 60%, full sharpness 140 ms after stopping. After three cuts without gain it goes back up: then the device holds the frame rate down, not the dots.

## Loading rooms

1. The room the visitor chose, alone, before anything else.
2. Rooms in sight from there, then rooms along the way. In sight comes from the walking map's doorways.
3. A room in sight is never dropped and never missing: until it is there, a plain empty room of the right shape stands in its place.
4. Nobody is put into a plain room. They stay where they are, see a share of the download after 0.3 s, and can look round.
5. Retries after 1, 3, 8 and 20 s, at once when the network returns. Downloads that stall are cut after 20 s. A failure is a sentence with "Try again", and the present picture stays.
6. A new design is prepared completely, then changed in one step.
7. Towers stay in memory only on computers.

First view: letters, 3D code and `project.json` are preloaded together; the opening screen is plain HTML so the page is never blank. Unpacking and picture decoding happen in a worker, with a way round for browsers that lack the option.

## Oldest browsers

`build.target` names `chrome111 edge111 firefox114 safari15.4 ios15.4`. Vite's own default stops at Safari 16.4, and many iPads cannot even read that page (ERR-044). `DecompressionStream` needs 16.4, so a small unpacker is loaded where it is missing. `createImageBitmap` options are tested, not assumed.

## Camera and gestures

- Field of view held between 46° and 94° sideways, so a phone held upright still sees the room.
- Nearest visible distance follows the zoom: `max(1, far / 50)` outside. A fixed near plane makes surfaces flicker from far away.
- The camera stays 10 m clear of the towers, however far people zoom.
- Walking 1.35 m/s, eyes at 1.55 m. Trips over 9 m fade across. Turning starts and ends gently, 1.9 rad/s at most.
- Glide after a swipe comes from the last 90 ms, in radians per second. None after 60 ms of rest, none for people who ask for less motion. The dots used to tell a tap from a drag are not added to the first movement (ERR-056).
- Step time comes from the browser's own clock (`document.timeline.currentTime`), so a late frame does not jump.

## Fault table

| You see | First suspect |
|---|---|
| Outdoors where the next room should be | Room not loaded, failed or dropped, and nothing drawn for it (ERR-027); a glass wall closed in the sight map (ERR-055); a sight table made with rays on one spiral (ERR-033) |
| Soft on an iPad | Touch screens capped like phones; sharpness lowered because the device itself limits frames (ERR-026) |
| "Assets dance" when zooming | Surfaces in one plane or 1 cm apart, a fixed near plane, the camera inside a tower (ERR-057). Measure by zooming in tiny steps and counting dots that change back and forth, not thin lines that only move |
| Building gone after coming back | React hid kept 3D objects while code loaded. State `visible` on objects you put back (ERR-059) |
| Never finishes opening | A missing file: the development server answers with a web page, which is no picture (ERR-017). Check the network list for HTML |
| Blank page on an old iPad | Build target (ERR-044) |
| Page reloads itself on a phone | Out of memory: check level, kept rooms, small pictures |
| Fine stripes or steps in plain walls | `evenLight` off on weak devices; otherwise the light file |
| Slow only the first time in a room | Materials compiled or pictures uploaded in the frame that shows them |

## Measuring

- `?stats` shows frames and draws, `?test` gives `window.walker`, `window.spots`, `window.site`, `window.wake`.
- Slow device: Edge with the processor slowed 4 and 6 times and 4G. This does not slow the graphics card: say so, a real cheap phone has the last word.
- Compare before and after on the same place and the same build kind. A production build, never the development server.
- First check that nothing else is using the card or the processor.
