---
name: claude-3d-builds
description: "Use when the user mentions Claude 3D Builds, or wants a physical object they can print or build (3D printer, wood or cardboard), with moving parts, a push test in simulated physics, a stress estimate, a parts list or assembly steps. Also when an STL, STEP or 3MF file has to go into or come out of a Claude chat."
---

# Claude 3D Builds

A Claude feature (beta since 21 December 2026) for designing objects to print or build. **It runs only in the Claude app: web, desktop or phone.** Claude Code and OpenCode can't start it. Say so at once, then do your part: prepare the request and any file, and check what comes back.

## 1. Write the request for the user to paste

Ask only for what is missing: what it's for, the sizes it must fit, how it will be made, printer and material. If the user has no preference, write a home printer with a 220 x 220 mm bed and PETG, and say so.

```
Use 3D Builds to design <object> for <purpose>.
It must fit <measurements, in mm>.
I'll make it with <printer and material, or tools and wood>.
It has to <hold 400 g / move when pushed / come apart>.
Add a separate stress test for each part that carries load: <part, load>. Add assembly steps.
```

A photo, a sketch or a CAD file can go in with the request. **No 3D printer?** Name the tools and material instead ("I have a saw and a drill, wood from the hardware store") and ask for a shopping list, or for templates to print on paper and cut from cardboard.

## 2. Tell the user where

1. Open https://claude.ai/new/3d-builds, on a Pro, Max or Ultra plan.
2. Settings > Capabilities: turn on "Cloud code execution and file creation" (also shown as "Create and edit files").
3. Paste the request, or in any chat start with "Use 3D Builds to ...". The first design takes several minutes and uses more of the plan than a normal chat.
4. To change it: ask in the chat, comment on the spot in the design, or adjust the sizes. Every earlier version can be brought back. Push, pull and stress-test it there before making it.

To start from an existing part, make it with the `sculta` skill and have the user attach the STEP file with "Open this in a 3D Builds artifact". It takes STEP (up to 400 MB), STL, 3MF and OBJ, and DXF or SVG in the chat.

## 3. Check the file that comes back

Share > Export gives STL, 3MF or STEP. Designs made of free-form mesh can't become STEP. It doesn't export DXF, so there's no direct file for a laser cutter.

```
npx -y sculta-3d@0.5.1 inspect hook.stl
```

Compare the size with the request, and look for `WT=ok NM=0 B=0`. Sculta reads STL and 3MF, not STEP, so ask for one of those too.

To print, the user opens the 3MF or STL in their printer's slicer program. Then they test it with the real weight.

## Say this plainly

- The stress test is an estimate. It checks one part at a time and leaves out joints, tipping and sudden knocks, and may not count how full the print is inside. Test anything that holds weight for real; if a failure could hurt someone, a qualified person must check it.
- A STEP file can still hold data from deleted parts. Send STL or 3MF if that matters.
- It declines weapons, including props, and copyrighted characters.
- Never present something you made with another tool as a 3D Builds result.

Sources: https://claude.com/resources/articles/claude-3d-builds and https://support.claude.com/en/articles/19151300 (read 25 December 2026; check them again if something doesn't match).
