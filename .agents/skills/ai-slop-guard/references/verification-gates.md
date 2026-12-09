# Verification gates

Run these before calling work done. Run only the gates the diff touches, cheap static checks first. Each gate has a pass criterion that you can evaluate without judgement. If a gate can't run (no tool, no network, no simulator), report it as **NOT RUN** and give the reason.

| # | Gate | How | Pass when | Applies to |
|---|---|---|---|---|
| 1 | Versions | Read the lockfile and platform configs | Framework/SDK/provider/OS versions are stated, and the docs you used match them | All |
| 2 | Diff hygiene | `git diff --stat` vs `git diff -w --stat`; list the touched files | Only files the task needs are touched; no whitespace churn; no unrelated rewrites | All |
| 3 | Silencing scan | `python -I <skill>/scripts/slop_scan.py` (diff mode) | Zero new matches, or each match has a written reason and the user's approval | All |
| 4 | Deletion review | Read the removed lines | No validators, guards, auth, rate limits, tests or assertions removed without approval | All |
| 5 | Static checks | Typecheck, lint and tests across the whole project; quote the summary lines | All pass; any pre-existing failures are listed separately | All |
| 6 | Red → green | Run the new test on the unfixed code, then on the fixed code | It fails before the fix and passes after | Bug fixes |
| 7 | Failure paths | Force a 500, a timeout followed by a successful retry, offline mode, a bad key, a duplicate delivery | The error is visible or propagated, and the side effect happens exactly once | Backend, UX |
| 8 | Dependencies | Look up each new package, CLI, `npx` target or MCP server in its registry; install from the lockfile | It exists, comes from the expected publisher, and has a plausible age and download count | All |
| 9 | Secrets | gitleaks/trufflehog on the diff; grep the built bundle and public env prefixes | No secrets anywhere; nothing named KEY/SECRET/TOKEN under a public prefix | All |
| 10 | SAST | Semgrep, CodeQL or Bandit on the changed files | No new high or critical findings | Code |
| 11 | Authz probe | Request user B's object as user A; call every endpoint and table with no token or with the anon key | Denied every time; RLS enabled on every public table | Backend, DB |
| 12 | Rendered UI | Screenshots at 320/390/768/1280 px; check `document.documentElement.scrollWidth <= clientWidth` | No horizontal overflow; the layout matches the intent | UI |
| 13 | Accessibility | axe on each changed route; contrast check on the colour pairs; keyboard walk | Zero critical or serious findings; contrast at least 4.5:1 for text and 3:1 for UI and icons; every control reachable with visible focus | UI |
| 14 | Click every control | Playwright (or a manual walk) clicks each visible control | Each one triggers a request, navigation, state change or dialog; none does nothing | UI |
| 15 | Slop count | `slop_scan.py` UI findings + the tells in `ui-visual.md` | Fewer than 3 template tells per surface, or each one justified by the brief | New UI |
| 16 | Database | Print the target host; lint migrations with Squawk; `EXPLAIN` new queries; check for renames done as drop+add; RLS lint | Target is not production; no lock-taking DDL on hot tables; no destructive renames; RLS is clean | DB |
| 17 | Infrastructure | `validate`, `tflint`, `plan -out`; **full** Checkov/Trivy scan; count destroys in the plan; `kubeconform -strict`; hadolint | Full scan is clean; no unexpected destroys; manifests are valid | Infra |
| 18 | CI workflows | Grep for unpinned actions, `pull_request_target` combined with a fork checkout, and `${{ github.event.* }}` inside `run:` | Actions are pinned to SHAs; no untrusted text reaches a shell or a prompt | CI |
| 19 | Mobile | Build, launch and screenshot at default text size, the largest text size and dark mode; check purpose strings in the built plist | The app launches; it is usable at large text and in dark mode; purpose strings and the privacy manifest are present | Mobile |
| 20 | Final report | Use the report contract in SKILL.md | Every claim traces back to output you observed | All |

## Contrast

Use `python -I <skill>/scripts/contrast.py "#fg/#bg" ...`. Working the ratio out by hand is error-prone: in testing, an agent got white on `red-600` wrong (it is 4.83:1). If Python isn't available, use this formula. Relative luminance: for each sRGB channel c in 0–1, use c/12.92 if c ≤ 0.04045, otherwise ((c+0.055)/1.055)^2.4. Then L = 0.2126R + 0.7152G + 0.0722B. Ratio = (L1 + 0.05)/(L2 + 0.05). Tailwind on white: gray-400 `#9ca3af` ≈ 2.5:1 (fails both text and icon minimums), gray-500 `#6b7280` ≈ 4.8:1 (passes for text), slate-400 `#94a3b8` ≈ 2.6:1 (fails), zinc-400 `#a1a1aa` ≈ 2.6:1 (fails). Muted icons and placeholders on white need gray-500 or darker.
