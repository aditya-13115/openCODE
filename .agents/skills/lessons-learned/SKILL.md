---
name: lessons-learned
description: Fixes, conventions and decisions this user and the agent have verified and agreed on across all projects and sessions - UI/UX (themed dropdowns, hover descriptions, phone/iPad, sidebars, theming), modular backends (one file per endpoint), FastAPI/Postgres/SQLite, background jobs, third-party APIs and rate limits (Meta, Google, Apify), imports/exports, Render deploys, testing, and Windows tooling. Read it before planning, building or reviewing work in any of these areas so a fixed mistake is not repeated, and add to it whenever a new fix is verified and the user agrees.
---

# Lessons learned (fixed and agreed)

Every entry here went wrong once (or was decided), was fixed, was checked by a real test, build, live check or screenshot, and the user agreed with the result. Nothing here is a guess or an open issue.

## How to use it

1. Read **Working with this user** and **Code structure** for every task. Then read the sections for the areas you will touch.
2. Apply the rule. If the current project or the user says otherwise, they win; ask when it matters.
3. A tag such as `curation ERR-044` points to the detailed entry in that project's `docs/engineering/AGENT_ERROR_LOG.md` (or `AGENT_WORK_LOG.md` when it names a date). Project tags:

| Tag | Project folder (under `D:/CODIN PLAYGROUND`) |
|---|---|
| curation | `Monk-E/creatorCurration_monkE` |
| campaigns | `Monk-E/monkE-CampaignDashboard` |
| eac | `Monk-E/Engagement Authenticity Calculator` |
| radar | `Monk-E/Keyword Radar` |
| mela | `Monk-E/Market Mela` |
| obs | `Monk-E/monke-observability` |
| opencode | `openCODE` |
| ringwatch | `ML-AI/RingWatch` |
| resolveiq | `ML-AI/ResolveIQ` |
| lucida | `D:/DOWNLOAD/lucida-batch-downloader` (full path) |
| flats | `Business 1` |

## How to add a lesson (every session, every project)

Add one only when all three hold:

1. Something was fixed or decided in this session.
2. The fix was proved by an observed check, not just edited.
3. The user agreed: they approved the approach, chose the option, or confirmed it works. Leave out anything they have not seen or disputed.

Rules for the entry:

- Write it as `- **The rule, in one line.** Why: the failure it prevents. _tag ERR-id or date_`.
- Put it in the matching section. If a lesson already covers it, sharpen that one instead of adding a duplicate. If a later fix proves a lesson wrong, correct or delete it.
- Keep it general enough to help another project. Leave out file names, ports and IDs unless they change how future work is done.
- Never add secrets, tokens, personal data, customer or brand names, creator handles, or people's names. Assume this repository can be read by others.
- New project? Add its tag to the table.
- Edit this file with the Edit tool (never a shell redirect) and keep its LF line endings. Keep it under about 400 lines; merge lessons when a section grows.
- In the final report, say which lessons you added. The file is live for Claude Code (junction) and OpenCode as soon as it is saved. Commit and push the openCODE repository only when the user asks, with no AI attribution.

## Working with this user (agreed)

- **For any visible UI/UX change, show options first: a small lab page that renders 3-5 live variants with the app's real CSS, then build only the one the user picks.** Why: the user chooses the look; one guessed design gets redone. _curation 2026-12-01, 2026-12-02_
- **Never delete or bulk-change user data automatically.** Show a reviewable list with the reason (e.g. the provider's message), a tick per row, "select page", "select all N", and a confirmation that names what goes and what it removes. _curation 2026-12-02 (Not on Meta list)_
- **Phone and iPad fixes must not change laptops and desktops.** Scope them with `@media (pointer: coarse)` or touch-only code, and check the desktop is unchanged. _curation 2026-12-02_
- **When a speed-up can lose data or let one failure take others down, explain it in plain words and let the user choose.** Example: bundling API requests ("if one fails, all fail"). _curation ERR-044_
- **Declutter: show only what matters on the page and move explanations into hover/tap tips.** The user asked for less copy more than once. _curation 2026-12-01_
- **Reports for the team: plain words, before → after with units, estimates marked as estimates, open items listed.** _curation 2026-12-02_
- **Material for outsiders hides internal details by default** (costs, suppliers, scoring weights, failure reasons). Add a field only through an allowlist the user approved. _eac outsider reports 2026-11-06_
- **Check a data source's terms before showing its data publicly.** Licence-limited data stays internal; rebuild public figures from primary sources. _mela 2026-11-25_
- **Never run UI checks against a live system where viewing triggers paid or rate-limited work.** Use a throwaway backend (scratch SQLite, demo provider, provider keys blank, auth off), and stop and delete it afterwards. _campaigns 2026-11-05, curation 2026-12-02_
- **Never restart or kill the user's own dev servers.** Use your own ports. Check what is listening first (another project may hold the usual ports); if the dev proxy hard-codes the API port, add an environment override that keeps the old default. _campaigns 2026-11-05, resolveiq 2026-12-05_
- **No italic display or serif text: the owner called it "AI slop".** Use upright styles everywhere and mark emphasis (e.g. the "IQ" in a wordmark) with colour and weight. Check with a page scan: zero elements with a computed italic `font-style`. _resolveiq 2026-12-05_
- **Controls over a picture, map or 3D view: words and numbers stand straight on the picture over a soft shade, with one filled button for the main action.** Use one thin typeface, large light numbers, and weight or a line for what is chosen. Why: the owner said the same dark, see-through, rounded, thin-outlined box round every control, with gold buttons, "looks AI"; of three premium looks they picked the one with almost no boxes. _flats 2026-12-24_

## Code structure (agreed)

- **Backend: one Python file per API endpoint.** Put each endpoint in `api/routes/<endpoint>.py` with its own `APIRouter` and a docstring naming the method and path. Shared helpers (state, auth, `require_*`) go in `api/deps.py`, and `main.py` only builds the app and includes the routers from one list of module names. Why: the user wants problems easy to find and maintain. _mela 2026-11-25 (36 route files)_
- **Frontend: small components and hooks, one job each.** Design tokens live in one tokens file; never hard-code colours in components. _mela 2026-11-25_
- **Splitting an existing monolith is a refactor: ask first.** Do it with zero behaviour change, and prove it (no original line missing; the same build output). _campaigns 2026-10-26_
- **Keep dependencies one-way between modules.** A circular import (`api.ts` ↔ `format.ts`) crashed a page in Vite. _curation ERR-019_
- **Enforce safety rules in the shared pipeline, not inside one client.** Citation filtering placed in one LLM client was bypassed by the others. _eac ERR-005_

## UI and UX

### Components and conventions

- **Each dropdown's open list is exactly as wide as its own button, and each button is sized to its own longest option (invisible copies of every option inside the button), so nothing is cut.** Buttons differ from dropdown to dropdown; the owner does NOT want one size for all (a forced 240 px for every dropdown was rejected). Do it in the shared trigger/list (`sizeTo` labels; list width = the trigger-width variable), and verify by opening every dropdown on every page and comparing list width to its button: checking only closed buttons missed lists that grew to fit their options. Getting this wrong frustrated the owner three times. _radar 2026-12-03_
- **One themed dropdown for the whole app, never native `<select>`.** It's a listbox with `aria-activedescendant`, arrows/Home/End/Enter/Space/Escape and type-to-jump. The list is portalled to the open `<dialog>` (or `body`) with fixed positioning, flips up near the bottom of the screen, is exactly as wide as its button, and keeps options on one line. Escape closes only the list. With Radix Select, set `position="popper"` (the shadcn default `item-aligned` lays the list over the button and never flips), `min-w-(--radix-select-trigger-width) w-max` and `whitespace-nowrap` items; give selects, ⋯ menus and the command palette one shared surface/item style. _curation 2026-12-01 (17 selects replaced), radar 2026-12-03_
- **Native/base-select dropdowns are fragile.** In Chromium, `appearance: base-select` can look right in computed styles while rendering wrong (check by screenshot). A later `background:` shorthand wipes the arrow image, and the default `position-try-order` opens lists upward. _campaigns ERR-020/021/022_
- **Descriptions go in an ⓘ tip (hover, focus and tap), not in body text.** Tips get their own text style (body font, small size, normal weight and spacing), or they inherit the heading's font. Hidden tips are `display: none`, and visible ones are clamped to the screen. Radix `Tooltip` never opens on touch: control `open` and toggle it on click (checked on iPhone emulation). This is for screens only. Printed reports and PDFs carry no ⓘ icons and no "What this shows / Source" caption under each chart. The owner asked for those captions, then had every one removed as clutter. Say what a chart shows in its heading or legend. _curation 2026-12-01, ERR-031, radar 2026-12-02, eac 2026-12-04_
- **Use one type scale.** Collapse ad-hoc font sizes into a token scale; there were 23 sizes before. _curation 2026-12-01_
- **Self-host the web fonts the owner picks; no runtime request to Google.** Fetch woff2 latin + latin-ext subsets (only the styles and weight range the CSS uses), keep each family's OFL licence beside them in `public/fonts`, write `@font-face` with `unicode-range` and `font-display: swap`, preload the two main faces, and keep system fonts as fallbacks in the tokens. Verify with `document.fonts` (status `loaded`). _resolveiq 2026-12-05 (owner chose self-hosting)_
- **A logo is a small hand-written SVG used for both the header and the tab icon,** not a traced raster or path dump (about 1 KB instead of 1 MB, sharp at 16 px). Show candidates at 64/32/16 px on light and dark before building. _resolveiq 2026-12-05_
- **Theme: one button that cycles; save only an explicit pick; otherwise follow `prefers-color-scheme` live.** Saving on mount pinned the system theme forever; bump the storage key when fixing it. Some owners want Light/Dark only (no System choice): the first visit still follows the device until they pick, and the browser bar colour (`theme-color`) follows the pick, not the device. _curation ERR-029, radar 2026-12-03_
- **Collapsible sidebar: CSS hides the labels, the markup keeps them, and the content column moves in one step by default.** Animating the content's margin re-laid out the page every frame and stuttered charts. Removing the text in JSX broke the mobile drawer. If the owner wants the page to spring with the menu, give the column the rail's exact curve and duration (they move together, no gap) and measure frames first: on radar's densest table the worst frame was 14 ms. _campaigns ERR-012, eac ERR-027, radar 2026-12-03_
- **The chosen sidebar motion is a spring plus a peek.** It's a CSS `linear()` spring (~5% overshoot, settles in ~620 ms) with labels fading. Peek opens on hover over the rail (gated by `(hover: hover) and (pointer: fine)`, 180 ms delay), on keyboard focus, or on tap on iPad. _curation 2026-12-02_
- **A scroller with `overflow-y: auto` also scrolls sideways.** Set `overflow-x: hidden` where content animates wider (the spring overshoot flashed a horizontal scrollbar). _curation 2026-12-02_
- **Sticky table columns can make the whole page scroll sideways: put `contain: paint` on the scroller.** _curation ERR-031_
- **Absolutely positioned children escape scroll panes unless the pane is `position: relative`.** _eac ERR-028_
- **Charts: measure width with ResizeObserver and keep a fixed height** so SVG text doesn't scale. Theme tokens can make a series invisible (shadcn neutral `--chart-1` is near-white). Build labels from a word map, not string suffixes ("dayly"). _curation 2026-12-02, radar ERR-009_
- **Broken images fall back to initials with `alt=""`** (the image is decorative), so alt text can't spill over the layout. _curation ERR-004_
- **Long unbroken text in table cells: `white-space: normal` plus `overflow-wrap: anywhere` (or `break-all`) with min/max widths.** A shared `nowrap` cell pushed buttons off-screen. _radar ERR-038/039, curation 2026-12-02_
- **An async error gets its own state,** or a later load's `setError('')` wipes it before it shows. _curation ERR-002_
- **A page built from several slow provider calls shows the fast part first, then the rest one after another, with placeholders in place.** Each part gets its own error line, so one failure never hides the rest. Why: one blocking response waited 20-45 s for six paced Google requests. _radar ERR-070, 2026-12-03 (owner picked placeholders)_
- **Every step of a long job that takes real time reports each item as it starts and ends, under its own phase name.** Why: a check-and-tag step that sent nothing until its end left a 358-song meter at 90% saying "Downloading" for minutes, which looked like a bug. Test it in the browser by recording every phase and count the page shows, because a short step is easy to miss with a single poll. _lucida ERR-025_
- **When a provider's live data is missing or refused, show the closest stored data at once as a labelled stand-in, plus a button to fetch the real thing.** The real data replaces the stand-in when it arrives. Say in an ⓘ tip that it is a different measure. Example: a trend's state lists stood in for Google's state interest map. Why: a dead-end "rate-limited" error left the panel empty. _radar ERR-081, 2026-12-05 (owner: "use both", table look)_
- **The API client turns every error body into readable text.** FastAPI 422 `detail` is a list (show "field: msg", never "[object Object]"), and a non-JSON body (a proxy's HTML page) becomes an error with its status, not a raw parse error. _radar ERR-045_
- **Give controls explicit accessible names** when visible text runs together ("RetryFAILED1"). _eac ERR-026/033_
- **A form that takes a value copied from a browser or console accepts it however it was pasted: strip the name, quotes and neighbouring values in code, fill in what the page can read itself (`navigator.userAgent`), and refuse text that can't be right with a message naming the field.** Why: the owner wanted to paste the whole text, but a name pasted with its value was sent twice, which can never be accepted. _lucida ERR-011_
- **Heavy visuals (WebGL scenes, chart libraries) are lazy-loaded; keep the main chunk small.** Respect reduced motion (show a still frame), pause when the tab is hidden, and show no private data before sign-in. _eac ERR-008, curation 2026-12-02_
- **On a busy background, give the foreground its own ground layer** (e.g. a dark landmass under map dots, drawn once per layout). _curation 2026-12-02_

- **Background sound on a site: quiet, from the visitor's first tap (browsers refuse it earlier), with a mute button that is remembered, and stopped while the page is out of sight. Offer three live choices, because taste cannot be measured.** The owner chose a soft piano and did not want birdsong. For a loop without a gap, let the file run on into its own beginning and loop between two inner points. _flats 2026-12-24_

### CSS pitfalls

- **A later-loaded rule of equal specificity wins.** It showed mobile-only buttons on desktop and cut a column short; raise specificity or fix the load order. _curation ERR-003, campaigns ERR-031_
- **Tailwind v4: unlayered CSS beats layered utilities.** Put element rules in `@layer base` and class rules in `@layer components`. Preflight's `margin: 0` breaks `<dialog>` centring; add `margin: auto`. _eac ERR-022/023_
- **`display: flex; flex-direction: column` on a text container turns inline code into full-width rows.** Use block layout. In a column flexbox, `flex-basis` becomes a height. _curation ERR-030, campaigns ERR-005_
- **Grids and forms on phones: use `minmax(0, 1fr)` tracks and `width: 100%; min-width: 0` inputs.** _eac ERR-015, mela ERR-011_
- **A global `font-feature-settings: "tnum"` widens punctuation in some fonts.** _eac ERR-012_
- **Print: reset dark-theme tokens under `@media print` and cover `html, body`.** _eac ERR-030/049_

### Phones and iPads

- **Back closes the top dialog, menu or search first** (history state per open layer), and otherwise goes back one page, never out of the site. _curation 2026-12-02_
- **Touch polish: 44 px targets, 16 px inputs (so iOS doesn't zoom), bottom-sheet dialogs, safe-area padding, and data tables as cards (header text copied to `data-label`).** _curation 2026-12-01/02_
- **PWA: serve the manifest as `manifest.json`.** A `.webmanifest` was served as octet-stream, which phones reject. In standalone mode, show an in-app back button. _curation 2026-12-02_
- **Check phone widths with real device emulation, not a narrow headless window.** Headless Chrome lays out at 500 px or more and crops. Assert `document.documentElement.scrollWidth <= innerWidth`. _eac ERR-014_

### React and DOM traps

- **`useEffect` must not return a value.** `() => window.scrollTo(0, 0)` returns a Promise in current Chrome, and React called it as cleanup: blank app. _eac ERR-011_
- **StrictMode runs effects twice.** Read a one-time OAuth code once per page load and share one exchange request. _curation ERR-024_
- **TanStack Query v5: `refetch()` during a retry wait (no data yet) only joins that wait.** For a "try now" button, `cancelQueries` first, then `refetchQueries`. Without the cancel, the click sent nothing. _radar ERR-081_
- **`replaceChildren(null)` inserts the text "null".** Filter falsy children first. _mela ERR-003_
- **When changing how a value renders, find every render site by usage, not by class-name pattern.** _campaigns ERR-029_
- **When you remove a kind, status or event type, every reader of stored data still needs a fallback for it, with a test that feeds it an old record.** TypeScript can't help: the type says the old kind no longer exists. Why: a release dropped one event kind, the saved event log still held it, and one such row crashed the render and blanked the whole page after sign-in. _mela ERR-048_

## Backend, database and jobs

- **Dashboards count and aggregate in SQL; never load all rows into Python.** Cache heavy summaries briefly (about 10 min) and skip a poll while the previous one is running. Key the cache on a cheap data fingerprint (last finished writer job id plus newest row id), so new data shows at once and the time limit is only a safety net (1.4 s to 7 ms per repeat view). Loading every creator twice ran a 2 GB server out of memory. A summary too slow to count on a request (8.5 s at live size) is counted on a schedule (00:00 and 12:00), stored in the database and served from there; a missed count runs in the background while the stored copy answers, and cheap live figures stay live. An in-memory cache made the first visitor after every restart or deploy wait. _curation ERR-036/052, radar ERR-068_
- **Big rankings run in batches (about 200) and reply with the top N; avoid quadratic scans** (use a sorted pool plus binary search). _curation ERR-038_
- **Exports stream in batches, so memory stays flat at any size.** Guard cells against formula injection (`=`, `+`, `-`, `@`) and respect Excel's row limit. _curation ERR-040_
- **Ordering always ends with a unique tie-break (`id`); put nulls last for "recent".** Without one, rows repeat or skip across pages. _curation ERR-039_
- **A "recent jobs" list sorts by each job's latest activity (finished, started), not by when it was queued.** The worker runs the oldest-queued first, so after a mass import the newest-queued rows never changed and the app looked stuck while hundreds of jobs finished an hour. _curation ERR-048_
- **Bulk imports: a sync `def` endpoint (thread pool), lookups in batches of 1,000, one commit, and a dry-run preview before confirming.** _curation ERR-026_
- **Size the disk before a mass import, and cap stored media per item** (newest 10 thumbnails at 320×400, ~10 KB each). _curation 2026-12-02_
- **Additive schema changes at startup: add columns with defaults, backfill once when a column is first added, and `CREATE INDEX IF NOT EXISTS`.** Never edit an applied migration. Keep checksummed migrations byte-stable (LF). _curation 2026-12-02, campaigns 2026-11-05_
- **Automatic work never undoes what a person set by hand: mark manual choices and skip them.** Provider refreshes keep a niche set by hand or by an import; an automatic team balance at game start keeps the players the host placed. Why: the balance moved the most recently added member of each big team first, and a host move had just added that player, so it was the first undone. _curation 2026-12-01, mela ERR-033_
- **Postgres-only functions need a test path:** e.g. `percentile_cont` in Postgres and the same median in Python on SQLite. _curation 2026-12-02_
- **SQLite returns zone-less datetimes; the frontend treats zone-less values as UTC.** _curation ERR-018_
- **Don't name columns with reserved words** (`window`, `returning`). _radar ERR-002, mela ERR-012_
- **One upsert can't carry the same conflict key twice on Postgres** (CardinalityViolation). De-duplicate normalised keys first. _radar ERR-035_
- **Store ISO strings, not `datetime`, in JSON columns. Alembic batch ops use `recreate='auto'`.** _radar ERR-028/024_
- **`.env`: a blank value must mean unset, and with duplicate keys the last one wins.** Check for duplicates when a setting seems ignored. _radar ERR-020, eac ERR-045, curation ERR-032_
- **FastAPI background tasks: commit rows before the background task reads them.** The request's commit happens after background tasks run. _campaigns ERR-007_
- **A row that can't be decrypted is marked unavailable and logged; it doesn't fail the whole list with a 500.** _campaigns ERR-019_
- **A write by id checks `rowcount` and answers 404 for a missing row, never 200 "ok".** Write the audit row after the update matched, or the log records actions on rows that don't exist. _radar ERR-041_
- **When archiving pauses an item's members, block changes to the membership until it is restored.** Unlinking a paused member left it in no group and on no page. _radar ERR-042_
- **An agent's read-only SQL tool must refuse functions, not only write keywords.** A read-only transaction still allows `set_config` (lifts its own timeout), `pg_sleep`, `pg_terminate_backend` on the app's own sessions, and `*_to_xml`, which runs SQL held in a string and hides blocked tables from the check. Match double-quoted names too. _radar ERR-048_
- **SPA deep links: add every new client route to the server's fallback list, and test it.** _campaigns ERR-030_
- **A resource whose URL stays the same when it changes (a logo) gets `Cache-Control: no-cache` plus an ETag.** _campaigns ERR-033_
- **Validate token claims by type** (a non-numeric `exp` gave a 500 at sign-in). _obs ERR-7_
- **A failed OAuth sign-in redirects to the sign-in page with a fixed code (`?auth_error=cancelled|expired|domain|google`), never a raw JSON error.** Handle Google's `?error=` (cancel), compare `state` as bytes (`secrets.compare_digest` raises on non-ASCII text: a 500), show only mapped messages, and drop the code from the URL. _radar ERR-049_
- **An OAuth sign-in server (e.g. for an MCP connector) names itself exactly as the resource document lists it, byte for byte: build `issuer` and `authorization_servers` from one setting, test that they match, and run one sign-in with the real client library before release.** Why: clients compare the two as strings (RFC 8414 §3.3); a URL type added a trailing "/" to the issuer, every unit test passed, and the SDK client refused every sign-in. _curation ERR-063_
- **WebSocket handlers always send an initial state message (even "nothing open"), tick state before checking it, and refuse unexpected frames without crashing.** _mela ERR-013/014/018_
- **Work shared by many clients is built once per tick or group, not once per client.** 500 phones took 508 ms of every second. _mela ERR-019_

### Background jobs and workers

- **At startup, requeue only jobs whose lease ran out (30 min), not every "running" job.** In a zero-downtime deploy the old instance is still finishing them. Repeat the sweep every few minutes. _curation ERR-042_
- **Cancelled or killed work is recorded (a shielded write, then re-raise).** A sweeper fails stalled rows and re-queues rows missing from the queue on two sweeps in a row. _eac ERR-031/059_
- **Cancel paid external runs when your job is cancelled, and reserve budget per batch, not per job.** _eac ERR-032, campaigns ERR-018_
- **When promoting a queued job, change its lane/type as well as its priority**, or filters that block its old type keep it waiting. _curation ERR-033_

## Third-party APIs and rate limits

- **Pace background calls under the shared quota and adapt to the provider's usage reading.** Start at ~90% of the hourly allowance, go up gently when usage is low, cut at 75% and halve at 90% or after a block, within a floor and a ceiling. Background work only, so people and tests keep headroom. Unpaced, 8 workers kept tripping the limit. _curation ERR-043/045, 2026-12-02_
- **Size refresh schedules against the daily allowance** (requests per item × items ÷ days). Spread them over halves (S1/S2 by `id % 2`), alternate light and full refreshes, and aim for about half the allowance. Give each new item the least-full day of its week (ties to the earliest), not a hash: hashed days drifted apart. Even out existing days once, moving as few items as possible and keeping each moved item's next refresh inside the provider's data window. _curation 2026-12-02, ERR-051_
- **No live probes on a shared, rate-limited account while production is near the limit.** _curation ERR-043_
- **Classify provider errors by code** (rate-limited, auth, permission, not-found, transient) before deciding to retry. Never retry rate-limit or auth errors blindly, or hide them as "not found". Honour `Retry-After`. The API maps each class to a status and a fixed sentence (429 passing `Retry-After`, 503 key rejected or missing, 502 upstream or unreadable answer, 500 otherwise) and logs the traceback; it never returns exception text to the browser. _curation ERR-013, mela ERR-001, resolveiq ERR-005_
- **When an LLM step answers with something unusable (not JSON, the wrong shape, or a JSON-mode refusal such as Groq's 400 `json_validate_failed`), route the item to a person with a visible reason instead of failing the request.** Retrying never fixes it for inputs like prompt injection. Keep rate-limit, key and network failures as errors so they get fixed. _resolveiq ERR-019_
- **Never cache a failed provider answer, only successes.** A cached failure fallback made one message fail on every request until the API restarted. Pin it with a test: fail, then the next request must reach the provider. _resolveiq ERR-004_
- **Bundle only fast, reliable requests.** A slow or sometimes-refused request goes alone, and a refused bundle re-asks each part alone. _curation ERR-044_
- **Apify: read many Instagram profiles in one actor run and split the items back by each item's `inputUrl`, not its owner (collab posts carry another owner).** Pay-per-event actors cost the same per post bundled, a 6-profile run took about as long as one, and bundling saves each run's start fee. Allow one extra item per profile (a missing profile returns a `not_found` item that counts toward the limit), and read a profile alone when the bundle gives it nothing. _eac ERR-084, 2026-12-05 (owner chose bundling; live probe)_
- **Apify's post scraper charges extra for each post's details: ask for `dataDetailLevel: basicData` when only likes, comments, type and date are needed, and count every charged event in an estimate.** Reading 270 posts both ways gave the same medians within 1 for 35% less. Basic rows have no plays and don't say when comments are off, so take views from the reel scraper. _eac ERR-155, 2026-12-25 (owner approved the paid comparison and the switch)_
- **A rate-limit throttle shared by threads must make them take turns** (a lock around throttle plus one request; retry sleeps outside it). Without it, parallel API requests left at the same instant. _radar ERR-044_
- **A request a person waits on fails fast; background work keeps full retries.** No retry on 429, at most one short retry otherwise, then a short process-wide cooldown with "try again in about N min" while cached results still load. The server sends the wait (`retry_after_seconds`), and an open panel waits it out (+5 s) and asks again by itself a few times, saying "trying again in about N min". A dead-end error, or the app's quick retry landing inside the cooldown, never reached the provider. _radar ERR-044, ERR-081_
- **Pre-fetch jobs that a rate limit cuts short fill items in the order the page shows them** (the default list's own order, e.g. Google's rank), not newest first. Newest-first left the top row people open first unfetched in most runs. _radar ERR-081_
- **While a provider refuses, a waiting person gets the last saved result with its date, never silently; background jobs always get the error.** Keep a date-free copy for ranges that end today ("past 12 months" asked yesterday), and don't store the saved result again as new. _radar ERR-070_
- **Identical uncached requests at the same moment share one fetch:** a per-key lock, re-read the cache after waiting, and a failed fetch lets the next caller try. _radar ERR-070_
- **Retry a group that failed with a transient error once, sequentially, after the batch.** _curation ERR-016_
- **Paginate only while `paging.next` exists.** _curation ERR-014_
- **Check account tier limits before bulk jobs.** Voyage without a payment method allows 3 requests a minute. _curation ERR-034_

### Meta (Instagram/Facebook) specifics

- **One `insights` field per request:** Meta silently drops a second one. _curation 2026-12-02 finding_
- **Audience breakdowns accept only `this_month`.** They arrive as an object with `results[].dimension_value` and `percentage`; parse the live shape and keep the old ones. _curation ERR-010/012_
- **"Please reduce the amount of data": split heavy fields into separate optional requests and don't repeat profile fields.** _curation ERR-011_
- **Read likes, comments and shares from `insights.metrics(...)`**; the plain fields can be 0. _curation ERR-015_
- **Code 210 "User not visible" is Meta's answer about that creator, not a fault.** Count repeats, take the creator off the schedule after 2 in a row, reset the count on success, and list them for the team to delete. _curation ERR-005, 2026-12-02_
- **Instagram discovery returns `onboarded_status` as a boolean; convert it the same way the backend does before sending it on.** _curation ERR-006_

### Google

- **Trends scales each request to its largest term,** so keep a large anchor out of requests for small keywords. No-data buckets mean below Google's threshold (treat them as about 0). Require at least 50% data coverage before reporting a % change. Turn `includeLowSearchVolumeGeos` off for cities. _radar ERR-006/007/008/017_

## Data correctness and reporting

- **Word % changes on negative numbers properly** ("loss narrowed", "swung to loss"), never as "profit +27%". _mela ERR-004_
- **Don't re-adjust data the provider already adjusted** (stock splits): check the raw series first. _mela ERR-006_
- **In replays and backtests, nothing shown may be dated on or before the window start** (no look-ahead). _mela ERR-007_
- **Embedding matches: measure on real data before switching on, and ignore very short texts.** With voyage-4-large (512 d), trend-to-YouTube-keyword matches were right at 0.7 or more and mostly wrong below 0.65; a 3-letter text matched "usa, live, jin" at 0.78. Nearest-label niche tagging agreed 94% with existing labels; its misses were person names in Indian scripts with no headlines. Fetch vectors before a DB transaction, not inside it. _radar 2026-12-02_
- **Match across platforms by the entity's name and aliases, not only the item's own text.** 38% of Google trends were in Indian scripts while YouTube keywords were almost all Latin: exact text matched 2 of 146 topics, adding entity names 7. _radar ERR-047_
- **Group by normalised aliases** (platform names), on import and on every read. Map each key to a list: a `{key(x): x}` dict keeps only the last variant, which broke grouping exactly when two variants appeared together. _campaigns ERR-025, radar ERR-043_
- **A key for spotting duplicate links keeps every part that names the item, query parameters included; drop only parts known to be noise (country, share codes).** Fix every layer that has the rule, and work out saved keys again on load. Why: comparing by path alone dropped 23 of 287 songs that shared an album. _lucida ERR-010_
- **Before reporting a file as broken, check it still exists: a file that vanishes during a long step was moved by its owner, so finish it as done with a note ("not checked, keeps its cover"), never as damaged or locked.** Why: 42 songs moved to the owner's library mid-step were reported as "no playable audio, close any program". Test it by moving files away when an earlier item's start event appears. _lucida ERR-026 (owner chose done with a note)_
- **Check what a headline statistic hides:** a median over many zeros reads 0 while the signals say otherwise. _eac ERR-061_
- **"Latest N posts" means the latest N posts that have that metric: read deeper (2N + 3 posts, N + 3 Reels) and say why a metric still falls short ("Only 6 reels", "Likes hidden").** Photos and carousels have no views, and creators hid likes on about half of 1,084 posts (Apify sends -1), so a fixed window of N posts showed "16 of 20". Engagement needs shown likes: comments alone understate it. _eac ERR-087, 2026-12-05 (owner chose fill N)_
- **Campaign trackers: put live Instagram numbers in new columns beside the team's figures (with totals), never over them, and in a copy.** A row Instagram can't measure (a carousel, no reel link) keeps the sheet's own figure only when the owner asks, and a status column says which value was kept. Why: live plays and the sheet's planned views differed several-fold, so overwriting would lose the plan. _2026-12-05, 2026-12-07 (owner chose extra columns and sheet values for carousels)_
- **Numbers an LLM writes are validated.** Send values with units (or pre-formatted), and reject totals the evidence doesn't support. _radar ERR-026_
- **Published metrics must name what they measured; when a demo serves a different variant than the frozen, evaluated one, relabel the numbers and measure the served path separately, on the dev split only.** Never run a new eval on a locked test split. Prove the eval's metric code first by recomputing the published numbers from the frozen predictions (exact match), then replay the served code on dev from cached model answers with zero network calls and require zero differences from the frozen run before spending quota on a live run. _resolveiq 2026-12-05 (owner chose "relabel honestly" and "offline + live on dev")_

## Testing

- **Tests never read the developer's real `.env` or saved tokens.** Patch the settings or override the variables. For a provider SDK, set a dummy key and an unroutable base URL (e.g. `GROQ_BASE_URL=http://127.0.0.1:9`) before the app runs `load_dotenv` (which never overrides a set variable), so a forgotten fake fails at once instead of spending quota; redirect any cache file the code appends to into a temp folder. _curation ERR-001, campaigns 2026-11-05, resolveiq 2026-12-05_
- **`with TestClient(app)` runs startup and starts background workers.** Use it without `with` unless startup is needed, and wait for worker threads to stop between tests. _curation ERR-037/041_
- **Clean state keyed by id in teardown** (SQLite reuses ids), and leave no queued job behind. _curation ERR-035/025_
- **Assert the property, not an incidental count** (fetch counts before and after, not "exactly 1"). Fix tests by fixing what they check; never loosen or delete them. _eac ERR-034/066/051_
- **Vitest:** with globals off, register `afterEach(cleanup)`; import `defineConfig` from `vitest/config`; jsdom's `Blob` has no `stream()`; canvas and rAF code stays inert in jsdom (cancel only a pending frame); preload lazy routes so a cold import doesn't hit the timeout; jsdom has no `ResizeObserver`, so stub it (`vi.stubGlobal`) in tests that open Radix tooltips or popovers. _eac ERR-024/025/047, radar ERR-011, campaigns ERR-009, radar 2026-12-02_
- **Check that DB tests did not silently skip.** A green run can hide skipped tests. _eac 2026-11-04_
- **Postgres test isolation: build the schema once per run, then before each test DELETE every table's rows (children first) and set id sequences back with `setval`. Set `synchronous_commit off` on the throwaway test database only.**
  - Why: on Windows, drop/create or TRUNCATE makes new files for every table and index, about 20 s per test, and each commit waited for the disk.
  - Result: a 1,017-test suite went from 2 h 48 min to 4 min, with the same tests passing.
  - Before changing the reset, profile with `pytest --durations` (setup vs call) and time the reset statement alone.

  _eac ERR-122_
- **Screenshots come from a production build (`vite build` + preview) and the viewport, not a full-page capture.** Full-page captures can catch charts mid-measure. _eac ERR-036, obs ERR-5_
- **Read-only live checks run as a one-off job (`render jobs create`) inside `SET TRANSACTION READ ONLY`.** Never write to production without approval. _curation 2026-12-02_

## Deploys (Render)

- **`fromService ... property: host` gives the private hostname.** Browser-facing values (API URL, allowed origins) need the public `onrender.com` URL. _mela ERR-020_
- **After a push, watch both services' deploys to `live`, then check the start-up logs and confirm with one read-only live check.** _curation 2026-12-02_
- **Zero-downtime deploys overlap old and new instances.** Jobs need leases (see Background jobs). _curation ERR-042_
- **Change production settings through the Render API one variable at a time: `PUT /v1/services/{id}/env-vars/{key}` saves only (no deploy), then read it back.** Never use the bulk `PUT .../env-vars`: it replaces every variable. Apply a saved value with a deploy of the live commit (`POST .../deploys` with `commitId`). To make the API go live before the static site, set the site's `autoDeployTrigger` to `off` before the push, deploy it by hand once the API is live, then set it back. _eac 2026-12-20_
- **With Auto-Deploy "After CI Checks Pass", run the dependency audits (`npm audit`, `pip-audit`) right before merging.** Advisories published after the branch's last green run failed the merge's CI, so nothing deployed until patched versions were locked. _eac ERR-141_
- **No deploy within about 15 minutes of a push: open the CI run's page first; the jobs may never have started because of the account's billing.** Render shows no error for it, and an hour went on looking for a failing test. To release once without the checks, only on the owner's word: run CI's own commands by hand, then deploy that commit (`POST .../deploys` with `commitId`), API, worker, site, and leave the gate on. _eac ERR-165, 2026-12-25_

## Deploys (Vercel)

- **A native library missing on the function host (LightGBM needs `libgomp.so.1`) is fixed by vendoring it with its licence and loading it at startup with `ctypes.CDLL(path, RTLD_GLOBAL)`, on Linux x86_64 only, never raising.** Why: a preview of the same commit worked and production returned 500s. Check the file's SONAME and glibc needs before shipping it. _ringwatch ERR-010_
- **The function's code folder is read-only: write mutable files (logs, caches) to a temp copy started from the bundled file, and tell the owner it lasts only per instance.** Pick the fallback by testing write access (or the `VERCEL` env var), so local runs are unchanged. Look for writes inside retry loops: a reply cache appended inside the LLM retry loop would have failed every reply and tripled the API calls. _ringwatch 2026-12-05 (owner chose temp storage), resolveiq ERR-026_
- **A Python API that shares `pyproject.toml` with notebooks: keep only runtime imports in `[project].dependencies` and move notebook/research packages (Jupyter, plotting, sentence-transformers → PyTorch) into a dependency group, then relock and confirm no package version changed.** Why: the function bundle limit is 500 MB and Vercel installs the project dependencies, not the groups. _resolveiq 2026-12-05 (owner chose the notebooks group)_
- **A second project with a root directory (the web app in `frontend/`) inherits the repo-root `.vercelignore` unless it has its own.** The root file excluded `frontend/` for the API, so the web build had no package.json ("vite: command not found"). A SPA also needs a `vercel.json` rewrite to `index.html` for deep links. _ringwatch ERR-011_
- **Previews are login-protected and not on the API's allowed origins: check them with `vercel curl`, and run the browser check on the public production URL with web security on.** _ringwatch 2026-12-05_

## Agent harnesses (Claude Code and OpenCode)

- **OpenCode 2.x allows every action by default, edits and shell included.** Give it a global `permissions` list like Claude Code's default mode: edit ask, shell ask with read-only allows (then ask again for `>`, `find -delete/-exec`, `rg --pre`), `external_directory` ask, acting MCP tools ask. Check with `opencode debug agents`. _opencode ERR-008/009_
- **OpenCode applies global rules after a built-in agent's own rules** (base → built-in → global → agent config). Restate built-in limits (plan edits only its plan files, explore never edits, title/summary use no tools) under `agents.<id>.permissions`. _opencode ERR-009_
- **An agent file with `permissions:` in the old map style is silently dropped, and an old `tools: edit: true` becomes an allow that beats the global ask.** Convert with `convert-agents-v2.ps1`, which keeps `tools:` for the Claude Code mirror. _opencode ERR-008_
- **Shared rules belong in `AGENTS.md`, not only in `CLAUDE.md`.** OpenCode reads only `AGENTS.md`, so a rule kept in `CLAUDE.md` alone (e.g. no AI attribution) never reached it. _opencode 2026-12-02_
- **The `ai-slop-guard` check runs before every shell command in Claude Code (global `PreToolUse` hook) and OpenCode (plugin); when it blocks a command, never retry or reword it.** Instead:
  - `cd` into the project and use a literal path;
  - use a non-destructive command;
  - avoid making the file you would delete;
  - or give the user the exact command to run.

  It fails closed: with Python or the script missing, every shell command is blocked until that is fixed or the guard is turned off (`/hooks`, or delete the plugin file). Why: written rules did not stop destructive commands, and a check that runs before the command does. _opencode ERR-011/012, 2026-12-09 (owner turned it on globally)_
- **OpenCode 2.x plugins: a file in `~/.config/opencode/plugins/` with `export default { id, setup(ctx) }`.** Deny a tool call by throwing from `ctx.tool.hook("execute.before", …)`.
  - The project folder is `ctx.location.directory`. `process.cwd()` is the home folder, and `ctx.worktree` is a service object, not a path.
  - Export only `default`: 1.x loaded every exported function as a plugin.
  - Check what a new OpenCode version passes in with a throwaway probe plugin that writes the context's keys to a file during `opencode debug agents`.

  Why: following the docs alone would have sent the home folder or an object as the working folder. _opencode ERR-012, 2026-12-09_

## Windows tooling and the agent's own environment

- **Never overwrite an existing file with a shell heredoc, a redirect or a script that opens it for writing.** Use Edit/Write. Put long scripts in a file when shell quoting gets hard. Python's `open(path, "w", newline=…)` empties the file before it rejects a bad `newline` value, so a failed rewrite still loses the file; to add to a log byte-exactly, open it with `"ab"`. _eac ERR-001, curation ERR-065_
- **Keep each file's line endings.** Repos mix CRLF and LF (`core.autocrlf=true`), and tools may write one style. Compare CR counts before and after. _eac ERR-021, radar ERR-025, mela ERR-015_
- **Format only the files you changed, never whole directories.** _radar ERR-029_
- **Check escapes when writing code through another language's strings** (a lost `\d`, a stray `\b`, unescaped apostrophes). _eac ERR-020, opencode ERR-002_
- **The Windows console is cp1252:** reconfigure stdout to UTF-8 (`errors="replace"`) before printing ₹ or other symbols. _eac ERR-009, mela ERR-002_
- **uv's script launcher fails on paths with spaces:** use `uv run python -m pytest` / `-m uvicorn`. _curation ERR-023_
- **Stop processes by matching the command line (and start time), never a saved PID alone.** PIDs get reused, and `npx` children survive TaskStop. _eac 2026-11-12, campaigns ERR-010_
- **Never pipe tools that leave daemons** (agent-browser, pg_ctl). Redirect to a file with stdin from `/dev/null`. _eac ERR-044_
- **Headless Edge: `--inprivate --disable-sync --disable-extensions --disable-features=msImplicitSignin,msEdgeAutoSignIn --mute-audio`, an absolute profile path, and only a tab it creates; close every session when the check ends.** A test profile once signed in to the user's Microsoft account, and an extension greyed out screenshots. Headless Edge plays sound: test sessions of a game with sound on played its effects on the owner's laptop while they worked, and the owner asked for silent checks. _curation ERR-046, mela ERR-016, mela ERR-031_
- **`chrome --version` hangs on Windows:** read the version from the install folder name. _eac ERR-048_
- **Drive Edge for browser automation, never Dia or another Microsoft Store browser.** Store apps are found only through a zero-byte `WindowsApps` alias that Playwright reports as missing; the real `.exe` sits in a versioned folder that breaks on every update; and Dia took about 30 s to close per launch, against under 1 s for Edge. Point tools at Edge's unversioned `msedge.exe` path (global AGENTS.md section 15). _2026-12-07 (owner chose Edge after the Dia test)_
- **Run PowerShell commands in the PowerShell tool, not through Bash.** Escaping dropped `$name` and aimed a junction at the skills folder itself. Guard with `Test-Path`. _opencode ERR-003_
- **`claude mcp add`: the server name goes before the variadic `-e`.** _opencode ERR-006_
- **Clone large repos on Windows with `core.longpaths=true` and a sparse checkout.** _opencode ERR-004_
- **Ports in Windows' reserved ranges (Hyper-V) can refuse to bind after a reboot:** pick ports below 49152. _eac 2026-11-11_
- **Sharing a local site with a phone or iPad on the Wi-Fi:**
  - Serve an allowlist of the site's own files, never the whole project folder.
  - Listen on the Wi-Fi IP only, and accept only clients on that subnet.
  - Reject a wrong `Host` header (421).
  - Close idle sockets and cap open connections.
  - Send a CSP that allows inline scripts by hash.
  - On the firewall, allow one port from `LocalSubnet` only. Ask before turning off old any-port program rules, and record their IDs so an undo script can restore them.

  Why: a plain `http.server` on the project folder handed the engineering logs and tools to every device on the Wi-Fi, and old "allow access" rules left every Python port and an admin console open on public networks. Test the firewall from WSL, but not source filters: WSL traffic to the host's Wi-Fi IP arrives from the host's own address. _2026-12-10 (owner chose firewall tightening, no access key)_
- **Excel stamps the Office user name into saved files:** remove personal information before committing fixtures. _campaigns ERR-027_
- **A spreadsheet written with openpyxl stores formulas without their results, so every formula cell (averages, totals) shows blank outside desktop Excel (previews, phones, chat apps).** Desktop Excel recalculates on open and hides this, so checking with Excel's `CalculateFull()` proves nothing. Store the results before handing the file over: with no LibreOffice, open it in a fresh Excel COM instance (check `Workbooks.Count -eq 0` first, so the user's own Excel is never touched or quit), `CalculateFull()`, `Save()`. Verify with `load_workbook(data_only=True)`: no formula cell may read `None`. _2026-12-05 (owner saw blank columns; chose this fix)_
