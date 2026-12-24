# Privacy, security, going online

## What may leave the laptop

| Goes to the private repository | Stays on the laptop (`.gitignore`) |
|---|---|
| `web/`, `api/`, `README.md` | `blender/`, `docs/`, `HANDOFF.md`, `BUSINESS_LOG.md`, `assets-src/` with the brochure, `.tools/`, `.passcode`, `.env*`, build folders |

`blender/` is in no repository. Remind the owner once per project to back that folder up.
Commit messages, pull requests and pages carry no AI attribution.

## The lock

A static site cannot refuse a download, so the files themselves are encrypted (`web/lock.mjs`, `npm run build:locked`). This is real protection as long as the passcode is strong, not only a curtain.

- AES-256-GCM, a new nonce for each file, key from the passcode by PBKDF2-SHA256 with 600,000 rounds. Compress first, then encrypt.
- The build stops without a passcode of at least 10 letters and digits, so the site cannot go out unlocked. Make a long random one, write it to `web/.passcode`, and tell the owner where it is, not what it is.
- Readable without it: icons, manifest and the code. So the project's and builder's names appear nowhere in the code; they come from the encrypted `project.json`. `locked.mjs` searches for the words given to `new_project.py`.
- A link may carry the passcode after `#k=`; the page removes it from the address bar at once. Links made with Share do not carry it.
- Anyone with the passcode can keep the files. To shut people out, change it and deploy again.

## Page

Content policy: own files only, `connect-src` also the enquiry service if there is one. No inline scripts, no outside fonts, no trackers. `no-referrer`, `noindex`, title "Private project". `npm audit --omit=dev` clean on release day.

## Trying it on phones over Wi-Fi

`npm run build`, then `npm run share`: serves only the finished files, only to the same Wi-Fi, checks the `Host`, changes no firewall rule. A new kind of file must be added to `TYPES`, or it is not served (ERR-061). Start it when the owner asks, stop it when they are done, and not while light is being rendered.

## The enquiry service (`api/`)

Off by default: it would store names and phone numbers, and that needs the owner's own yes, a privacy line in the form and a way to delete. If it is approved:

- One file per endpoint. Requests at most 16 KB, 5 per visitor and 120 in total in 10 minutes, POST only from our own address, no public documentation pages.
- `[0-9]` in patterns: `\d` takes digits of every script. A blank setting counts as not set. Without an admin key the list is closed; keys are compared in constant time.
- The same person, day and time is one request. Answers are never cached. Logs hold no names or numbers.
- Page and service are tested **together**: each passed alone, and every real request would have been refused (ERR-022).

## Before asking to go online

Run all of it, then ask one question that names the repository, the hosting site and the branch that deploys by itself.

1. `git config user.email`, the account git pushes with (`git credential-manager github list`; `gh` may not be signed in) and the Render workspace are the **personal** ones. The repository is private: its GitHub address answers 404 without a login.
2. Every file to be committed looked through: no passcode, phone number, private note, brochure or Blender file. `*.bin`, `*.woff2`, `*.webp` and `*.glb` marked binary in `.gitattributes`.
3. Built from a fresh copy with the host's own commands (`npm ci --include=dev && npm run build:locked`).
4. `npm run test:locked` passes against that build: wrong passcode, right one, shared link, later visit, nothing readable without it. Its list of private files names files that exist in **this** build, or that last check proves nothing.
   Then list everything readable: `find dist-locked -type f ! -name "*.lock"`. Only `index.html`, `assets/` (code, letters), icons, `manifest.json` and `lock.json` may appear.
5. No old builder's name, number or building anywhere in the build. Leave old floor plans out of `flats/index.ts`.
6. Licences: CC0 list kept, OFL text beside the font, "© OpenStreetMap contributors" on the opening screen and in the share sheet.
7. Words: "sample", "indicative", no logo without consent.

## Render

- Static site, root `web`, build `npm ci --include=dev && npm run build:locked`, publish `dist-locked`, variable `ROOM_PASSCODE`. Without `--include=dev` the build tools are missing.
- For a private repository the owner first allows Render on GitHub for that one repository (ERR-012). Only they can do this: ask for it together with the go-live question.
- Free plan had 5 GB a month. At 10 MB a visit that is about 500 visits: check the present limit, and tell the owner before the site is shown widely.
- Watch the deploy until it is live. Then on the public address: `test:locked`, one visit on a phone size and one on a laptop size (passcode link, tower, floor, plan, walk, WhatsApp), and look at the pictures.
- To go back: deploy the previous commit from Render's list.
- Every later push goes live by itself and needs its own yes.
