---
name: video-sound-design
description: The user's own sound-design workflow for their videos, tying together three free tools - real-sfx (places real recorded sounds from the user's library on the exact frame), Earshot (listens for the agent - compare, timing, fit) and the Openverse audio API (CC0 / CC-BY search to grow the library). Use whenever the user wants a video, animation, promo, walkthrough, logo sting or motion graphic made or sound-designed, wants music chosen or timed to picture, or wants to grow, search or check their sound library. Asks for the music track and the video's use case before building anything, cuts animation and effects to the track's beat, never states how a sound sounds without an Earshot reading, and always delivers the final MP4, a separate SFX WAV and a report of which sound went where.
---

# video-sound-design

This is the user's standing workflow. It sits on top of three skills/tools and does not replace them:
`real-sfx` (placing and mixing real sounds; read its SKILL.md for every flag), `earshot` (listening) and
`real-sound` (licence checks, credits, music edits at bar lines). Paths on this machine:

| what | where |
|---|---|
| Sound library (CC0 / CC-BY, vetted) | `D:/Sounds/CC0-Library` (type folders, `catalog.csv`, `CREDITS.md`, `earshot_readings.jsonl`) |
| real-sfx skill folder (run its scripts from here) | `~/.claude/skills/real-sfx` (junction into `D:/CODIN PLAYGROUND/openCODE/.agents/skills/real-sfx`) |
| Python for real-sfx | `python` (uv-managed 3.12 in `~/.local/bin`); its heavy scripts re-run themselves in `real-sfx/vendor/venv` |
| Earshot CLI / MCP | `earshot ...` on PATH; MCP server `earshot` in Claude Code and OpenCode |
| Python with earshot importable | `%APPDATA%/uv/tools/earshot/Scripts/python.exe` |
| This skill's scripts | `scripts/openverse_fetch.py` (standard library), `scripts/vet_with_earshot.py` (earshot Python) |

## Rules that are never skipped

1. **Ask before building.** Before any animation or sound work, ask the user (a) which music track: their own file,
   or a search on Openverse that you then present as 2-3 candidates with Earshot readings, and (b) the video's use
   case: type (promo, UI walkthrough, logo sting, kinetic type, other), length, aspect, the text/product it shows.
   Do not pick for them. Wait for the answer.
2. **Cut to the beat.** Measure the chosen track first: `earshot measure TRACK --music` (tempo, beats, key) and
   `python scripts/beats.py TRACK --out work/beats.json --plot work/beats.png` from the real-sfx folder (it checks the
   grid against the kick; trust it only with `usable: true` and marks on the lines). Put cuts, entrances and the hero
   reveal on beats and downbeats, the biggest moment on the track's drop or a bar line. Write the timing down
   (`work/beat_plan.json`: bar, beat, time, what happens) before animating, and build the animation from it.
3. **No claims without an Earshot reading.** Never say how a sound, the music or the mix sounds, fits or is timed
   unless an Earshot call says so, and quote the reading (verdict, z, p, the summary line). For a single sound:
   `earshot match FILE "words" --alts ...` and `earshot realness FILE`; for choosing: `earshot rank` / `earshot ab` /
   `earshot compare FILE --refs FOLDER`; for timing and the mix: `earshot timeline FILM.mp4` and
   `earshot sheet FILM.mp4`. Earshot is a model, not ears: still hand the user real-sfx's listen list.
4. **Deliver three things.** The final MP4, the SFX as a separate WAV (`*_sfx_track.wav` from real-sfx `mix.py`), and
   a report of which sound went where: time, cue/role, file, library, licence and creator, the Earshot reading that
   justified it, plus the critique scores and the five listen-list moments. Credit every CC BY sound (the library's
   `CREDITS.md` has the lines) and the music's licence.
5. **Real sounds only.** Picks come from the library (real-sfx `--ui library`); no synthesized effects unless the user
   asks. A moment with no fitting sound stays quiet and goes in the report.

## Making a video

1. Ask (rule 1). Get the track; if it comes from Openverse, keep its licence fields (see "Finding music").
2. Measure the beat (rule 2) and write `work/beat_plan.json`.
3. Build the animation timed to that plan (HyperFrames, or Remotion if the project already uses it or the user says yes: see `saved-for-later`). Keep a
   cue list as you build (`docs/cues.json`: `{"t": 2.000, "type": "whoosh"}` ...; kinds in real-sfx
   `references/typed-cues.md`), so real-sfx does not have to guess moments from pixels.
4. Render with the music, then follow real-sfx's quick path from its folder: `setup.py check`, `look.py`,
   `from_cues.py PROJECT --video RENDER.mp4 --out work/cues.json --ui library`, `mix.py ... --plan`, then
   `mix.py ... --duck --snap-beats`, `verify.py`, `critique.py` (3 rounds, all axes 8+), `levels.py`.
5. Earshot pass on the result (rule 3): `earshot timeline result/FILM.mp4` (events vs beats, loudness) and
   `earshot match` on any pick you want to name in the report.
6. Deliver (rule 4). Offer to delete round renders (`rounds/`, `_work/`) afterwards.

## Growing the library

```
cd <this skill>
python -I scripts/openverse_fetch.py --lib "D:/Sounds/CC0-Library" --plan library_plan.json --dry   # see first
python -I scripts/openverse_fetch.py --lib "D:/Sounds/CC0-Library" --plan library_plan.json
python -I scripts/openverse_fetch.py --lib "D:/Sounds/CC0-Library" --query "camera shutter" --type foley \
       --describe "a camera shutter click" --max-dur 2 --take 6                                        # one query
"%APPDATA%/uv/tools/earshot/Scripts/python.exe" -I scripts/vet_with_earshot.py --lib "D:/Sounds/CC0-Library"
# then, from the real-sfx folder, so the picker sees the new files:
python scripts/build_index.py && python scripts/listen.py tag-index
```

- Licences: only `cc0`, `pdm` and `by` are taken (no NC, ND or SA). CC BY needs credit in the published film.
- Openverse serves Freesound items as 128 kbps HQ MP3 previews; the original WAV/FLAC needs the user's Freesound
  login. Good for work; for a final master of a key sound, offer to fetch the original from its landing page.
- Files stay in `_incoming` until vetted; rejects go to `_rejected/<type>` with their reading (never deleted
  silently). Anonymous API limits: 100 requests/min, 1000/day.
- Openverse's `category` filter returns nothing for audio here; search by words instead.

## Finding music

Openverse search (no `category`): `https://api.openverse.org/v1/audio/?q=WORDS&license=cc0,by&page_size=20`.
Freesound has CC0/BY loops and short beds; Wikimedia Commons (`source=wikimedia_audio`) has longer CC BY tracks;
Jamendo has none under CC0/BY. Download 2-3 candidates into the project's `music/` folder (never into the SFX
library), read each with `earshot measure --music` and `earshot describe`, and let the user choose. Record title,
creator, licence and landing URL for the credits.
