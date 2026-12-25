---
name: craft-anything
description: "Use when the user wants their own version of an existing website, app or game, wants to know how closely a rebuilt page matches the original, or asks how a shipped program, app package, extension or web page works without its source. Also when the user names Craft Anything."
---

# Craft Anything

Studies a site or program, and scores a copy against the original. Early alpha: website checks work; app and game checks are only partly tested.

**First, always:** is it the user's own, or do they have permission? If you can't tell, ask. If it's another company's site, say no to an exact copy or anything that could pass for theirs, live or not. Offer a page of the user's own with the same kinds of sections, their logo, photos and words, and show it before it goes live.

## Rebuild a website (you are the builder)

This way uses no second AI, and works the same in Claude Code and OpenCode.

```
python <this skill>/scripts/site_check.py capture https://the-site.com captures/original
python <this skill>/scripts/site_check.py capture http://127.0.0.1:5173 captures/copy
python <this skill>/scripts/site_check.py compare captures/original captures/copy
```

1. Capture the original. It opens a private Edge window with no screen and saves pictures at 1440, 768 and 390 px plus `capture.json` (fonts, sizes, colours, text, positions).
2. Read `captures/original/README.md` and look at all three pictures.
3. Build in the project's own stack.
4. Capture the copy into a new folder, compare, fix what it lists, repeat.
5. Report the numbers together with the "blank page" column and the text share, then name the differences you can see.

**A high score alone means nothing.** An empty page scored 97% against example.com, because most of that page is empty.

- Stop when detail is about 95% or more at every width, well above the blank page, and the text share is near 100%.
- Then put in the user's own words and pictures. The numbers will drop; from there judge only the layout by eye.
- Look at both pictures yourself. The script misses see-through colours (grey text recorded as black), changed icons, and the end of long paragraphs.

It sees one state of one page. Menus, forms, logins and other pages need their own check in the browser.

## Its own builder

`craft-anything-cli rebuild <address> "<request>"` starts a separate Claude Code run that uses the user's plan. Ask before starting it. If OpenCode is chosen as the builder, don't open OpenCode during the build: it can pick up the same session and break it.

## Look inside a program

`craft-anything-cli --deep triage <file>` reads a program's code and files. Deep mode is for the user's own software or software they may examine. Without `--deep` it stays outside ("clean room"). `craft-anything-cli commands` lists every tool.

## Permission

- The script passes `--allow-run`, the tool's switch for "the user said yes to opening this". Use it only for addresses the user asked for.
- If a tool answers `consent_required`, tell the user what it would do and ask.
- Never use it to get past logins, payment, DRM or anti-cheat.

## Install

Installed here: `%LOCALAPPDATA%\Programs\craft-anything-0.7.0` (portable; its settings stay in that folder). On another computer:

1. Download `craft-anything-<version>-windows-x64-portable.zip` and `SHA256SUMS.txt` from github.com/storytold/craft-anything/releases (a stable release, not a nightly).
2. Check the SHA-256, then the signature: `Get-AuthenticodeSignature` must say Valid, signed by Learning Machines Inc.
3. Unzip, and set `CRAFT_ANYTHING_CLI` to the path of `craft-anything-cli.exe`.

To give the agent all its tools over MCP, show the user `craft-anything-cli setup --dry-run --client claude_code --client opencode` first, and apply it only after a yes.

Code is MIT or Apache-2.0.
