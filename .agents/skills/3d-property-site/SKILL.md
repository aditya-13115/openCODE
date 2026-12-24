---
name: 3d-property-site
description: "Use when building, extending or fixing an interactive 3D site for a building, flat, villa or interior: a new builder brochure or floor plans to turn into towers, 3D plans and walk-through rooms, Blender light baking for the browser, three.js scenes that must run on phones and iPads. Also for black, blotchy or grainy light maps, the outdoors showing through a doorway, a soft, flickering or slow picture, pages killed for memory, or renders stopped by heat or low memory."
---

# 3D property site

## Overview

A working project already exists. A new site is that engine plus new data: start from it, never from zero.
Three rules carry the rest:

1. **Finish one room completely before lighting the others.** Everything after it repeats that room.
2. **Take the settled default and go on.** Ask only at the three moments below.
3. **Look at the pictures.** Several faults passed every automatic check and were found only by eye.

Finished project, only to read: `D:/CODIN PLAYGROUND/Business 1`. Read its `HANDOFF.md` and search its `docs/engineering/AGENT_ERROR_LOG.md` for a symptom before trying a fix of your own (`ERR-…` below points there).
**REQUIRED BACKGROUND:** the `lessons-learned` skill (working with this owner, Windows, Render, testing).

| Read this | Before |
|---|---|
| [references/new-building.md](references/new-building.md) | typing in a new project: names, `project.json`, surroundings, tests |
| [references/renders.md](references/renders.md) | touching Blender: plans, shapes, materials, light, heat, packing |
| [references/web-performance.md](references/web-performance.md) | touching the 3D page: loading, speed, sharpness, camera |
| [references/ui-ux.md](references/ui-ux.md) | touching anything over the picture, gestures, words, sound, forms |
| [references/security-release.md](references/security-release.md) | sharing on Wi-Fi, committing, pushing, going online, storing anything |
| [references/testing.md](references/testing.md) | saying that anything works |

## When to involve the owner

Three moments. Between them, decide, write the choice in the work log and continue.

| Moment | What to send | While waiting |
|---|---|---|
| **Start**, after reading the whole brochure | One message: only facts nobody can work out (contradicting sizes, unreadable pages, the sales WhatsApp number), each with the default you will use | Go on with the defaults |
| **First finished room**, in final light | Pictures of it, "this is the quality of all rooms" | Go on lighting: light is stored without colour, so a change of colours costs no render |
| **Before going online** | One question naming repository, hosting site and what becomes reachable | Do not push |

Always ask first, each time, whatever was approved before: a push to a branch that deploys by itself, spending money, deleting or overwriting what you did not make, storing names or phone numbers, showing or sending the site to anyone, account, permission or firewall changes, closing the owner's programs. A yes for one push or one project is not a yes for the next, and "keep going, don't ask" is not a yes for these.
"Put it online when it is done", said at the start, still gets the one question at the end: only then can the owner see what becomes reachable.
"Send the link to the builder", said about the finished site, is a yes for that one act. Write the message for the owner to send, with the link without the passcode, and say that anyone who gets the passcode can keep the files.

## Settled, do not ask again

| Topic | Default |
|---|---|
| Tools | Free and open source only. Blender portable in `.tools/`, CC0 scans (Poly Haven, ambientCG), OpenStreetMap, OFL fonts, sounds made with earshot |
| Accounts | The owner's personal GitHub and Render, checked before every push. Private repository |
| Privacy | Site locked with a passcode, unlisted, neutral page title, no builder logo until the builder agrees |
| Look | "Open": thin white Jost letters and large numbers straight on the picture over a soft shade, almost no boxes, one white button |
| Picking a floor | The lift |
| Interiors | Four designs per floor plan, sharing one light. Shown first by floor: 1, 2, 3, 4, then 1 again |
| Outside | Real neighbours from OpenStreetMap, day and night. Map credit on the opening screen and in the share sheet, never over the picture |
| Sound | Quiet piano, on by default, mute button remembered. No birdsong |
| Going back | Esc and Backspace go one page back and never leave the site |
| Enquiries | A WhatsApp message naming the flat. Nothing is stored |
| Honest words | Availability "sample"; furniture, finishes and views "indicative"; never "first" or "only" |
| Devices | One website for phones, iPads, laptops and 4K. No store apps |
| Browser for checks | Microsoft Edge |

If the owner asks for a different look, build three live variants with real data, let them pick, then keep only that one. What ui-ux.md lists as "not used" stays out of the variants, unless the owner names it.

## Build order

Do not start a step before the one above meets its "done when". Update `HANDOFF.md` and the work log after each.

| # | Step | Done when |
|---|---|---|
| 0 | `python scripts/new_project.py "D:/CODIN PLAYGROUND/<folder>" --name "<project>" --words "<builder>,<project>"` (path from this skill's folder), then `git init` and `npm ci` in `web/` | `npx tsc --noEmit` passes, `guard.ps1` runs `make_bedding.py` |
| 1 | **Facts and plans.** Brochure into `assets-src/reference/`. Names and ids, `extract.py`, `project.json` | Every flat number of every floor finds its plan. `looks` and `pages` tests rewritten; in these two only the missing 3D plan files are still red |
| 2 | **Shapes and surroundings.** All floor plans, the map, the towers, north | `check_plan.py` clean, `check_faces.py` and `walk.py` pass for each plan, the whole model looked at (`site_bake.py … look`) |
| 3 | **One room, final quality.** `flats/<id>.ts`, window views, trial light for the rooms in sight of it, then `64 1` for this one. Put the plan in `walk` on this laptop only | It holds up beside the finished project's rooms on phone, iPad and laptop sizes. Show the owner |
| 4 | **All rooms** of all plans, one job at a time, unattended | Every room packed and looked at from each named place |
| 5 | **Outside, final light**: towers, ground, city, sky, 3D plans, window views of the other plans | Day and night looked at, each window shows its own side |
| 6 | **Page**: camera positions, tour, words, device tests rewritten for this building | All groups of `devices.mjs` pass |
| 7 | **Release check** (security-release.md), then ask | Locked build passes `locked.mjs` from a fresh copy |
| 8 | **Online**, after the yes | Same checks pass on the public address, and the owner has the link |

`walk` in `project.json` lists the plans people may walk through. In anything the owner or a visitor opens, it holds only plans whose rooms were all looked at in final light.

**REQUIRED for steps 1 to 6:** [references/new-building.md](references/new-building.md) lists every value and test tied to the old building. The rest is engine: leave it alone. Two traps to know at once: no floor plan may have the id `c`, and rooms lit before the surroundings are right must be lit again.

## Numbers

| | Agreed limit | Measured on the first project: do not get worse |
|---|---|---|
| Download before the first step in a flat | 25 MB | 7 to 10 MB |
| One floor plan, all rooms, without the shared surface pictures | none | 10 to 13 MB |
| Building visible, 4G | 5 s | 4.6 s phone, 5.0 s iPad (processor slowed 4 times) |
| First room, 4G, phone | none | 6 to 8.5 s |
| Frames, mid-range phone and iPad | 30 a second | real devices not measured |
| Light, final: `64 1` | none | about 2 h per floor plan, RTX 3060 laptop |
| Light, trial: rooms `8 .25`, outside `8 .5` | never shown as the result | minutes per room |

## Working unattended

- Long jobs run in the background through `bake.sh` or `guard.ps1`, never Blender by itself. They save every few seconds, skip finished parts and wait for a cool card and free memory. After any stop, **run the same line again**.
- One heavy job at a time. While Blender runs: no browser checks, test suites, preview renders or development servers. That pairing stopped lighting jobs again and again (ERR-050, 051, 058).
- Meanwhile do light work: data files, words, code, logs.
- A room that fails twice for the same reason that is not heat or memory is a fault in the scene. Read its log, do not start it a third time.
- Never close another program to make room. Wait; if it lasts for hours, tell the owner what holds the card or the memory.
- If a check cannot wait, stop `bake.sh` (every burst is saved), run the check, start the same line again. Never both at once.
- Helpers in parallel: give each its own files (shapes, light, outside, speed, screens). One lead owns the graphics card, repeats the key measurements and looks at the pictures. A helper's "done" is a claim until then.
- Write state to `HANDOFF.md` as it changes. The owner pauses and resumes often, and the next session starts from that file.

## Common mistakes

| Mistake | Instead |
|---|---|
| Showing trial light to get early feedback | It was called "not polished". Show one final room |
| Lighting everything, then fixing shapes | A changed shape means lighting it again. Shapes, then the method, then one final run |
| More samples against grain or colour steps | Clean four batches apart and average them; steps come from 8 bits. See renders.md |
| Reading standing places, window direction or north off the page by eye | Work them out from the walking grid and the map |
| Hiding what has not loaded | Draw a plain room in its place, and keep whatever is in sight |
| Repeating a fix that did not work | Measure first: record events, save a ramp of known values, count changed dots |
| "Tests pass, so it is done" | Open each page and room and look. Say what was NOT RUN: a real iPhone or iPad and Safari have never been automated |

## Finished means

Every step's "done when" was seen in this session's output, pictures were looked at, both logs and `HANDOFF.md` are current, your servers and Wi-Fi sharing are stopped, and the report separates PASS, FAIL and NOT RUN. New verified lessons go to this skill if they are about 3D sites, otherwise to `lessons-learned`. No names of builders, passcodes, numbers of people or addresses in either: openCODE is a public repository.

This skill lives in `openCODE/.agents/skills/3d-property-site/`: change it there. The finished project carries a copy in `.claude/skills/3d-property-site/`; copy the folder over after a change.
