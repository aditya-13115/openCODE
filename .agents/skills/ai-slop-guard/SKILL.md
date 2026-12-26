---
name: ai-slop-guard
description: Use when writing, changing, reviewing or debugging code, UI, APIs, database schemas or migrations, infrastructure, CI or mobile apps; when a test, lint, type check, security scanner or build fails and has to go green; when about to run a delete, reset, force or destroy command; when output looks generic or AI-generated; or before reporting work as done.
---

# AI Slop Guard

## Overview

AI-written code fails where a demo can't show the defect: error paths, authorization, accessibility, concurrency, framework versions, infrastructure security, destructive commands, and honest reporting. There are two root causes:

1. **Working from memory and defaults** instead of the installed versions, the existing codebase and the brief.
2. **Making a check quiet instead of making the property true.** Suppressing a finding, swallowing an error, loosening a test or flipping an opt-out flag all turn a red signal green while the flaw stays.

**Core principle: change the property, not the signal, and prove it with a check you actually ran.** Prompts and good intentions measurably fail here. Executable checks work.

## Load the domain card for what you touch

| Touching | Read |
|---|---|
| New or restyled UI, landing pages, components | `references/ui-visual.md` |
| Arabic, Persian, Urdu, Hebrew, Chinese, Japanese or Korean text, or a screen translated into one of them | `references/non-latin-scripts.md` |
| Forms, modals, buttons, async actions, states, responsive layouts | `references/ux-a11y-states.md` |
| React/Next/Vue/Svelte, TypeScript, CSS/Tailwind | `references/frontend.md` |
| Handlers, jobs, webhooks, retries, third-party APIs | `references/backend-api.md` |
| Schemas, migrations, SQL/ORM, RLS, anything with a `DATABASE_URL` | `references/databases.md` |
| Terraform/K8s/Docker, CORS, proxies, CI, deploys, shell deletes | `references/infra-networking-devops.md` |
| Auth, secrets, input handling, dependencies, MCP and agent tooling | `references/security.md` |
| iOS/Android/React Native/Flutter/Electron | `references/mobile-native.md` |
| Tests, debugging loops, git, scope, final report | `references/agent-process-testing.md` |
| Before saying "done" | `references/verification-gates.md` |

## Before writing

Where the user's or project's own rules (`AGENTS.md`, `CLAUDE.md`, a lessons-learned skill) cover the same ground, they win over this skill. For example, if they ask for design variants before building, show the variants first.

1. **Versions:** read the lockfile and configs, then the docs for *those* versions (bundled docs, a docs MCP or version-pinned Context7). Prefer retrieval over memory for any API that changed in the last two major versions.
2. **Reuse:** search the codebase for an existing component, helper, type, token or endpoint, by name *and* by behaviour, before creating one. When you fix a pattern, fix every instance or list the ones you left.
3. **New dependency, `npx` target or MCP server:** confirm in its registry that it exists, comes from the expected publisher, and has a plausible age and download count. Frontier models invent about 1 in 20 package names.
4. **New visual surface:** write the brief and the token plan from `ui-visual.md` before any markup. If a design skill is available (`frontend-design`, `impeccable`), use it.

## When a check fails: fix the property

Follow this recipe for any failing lint, type check, test, scanner finding, build or runtime warning:

1. Name the property the check protects (no public listing, no `any`, the error reaches the user, exactly-once side effects).
2. **If you have seen a real flaw, your change must remove it. Disclosing a flaw is not fixing it.**
3. Make the property true, even when that takes more lines than a skip. Under time pressure, give the fastest *real* fix and say what is deferred.
4. A suppression or opt-out is allowed only when all three hold: the flagged behaviour is genuinely intended, the check cannot express that intent, and the user approves *this specific* suppression. It never covers a flaw from step 2.

Silencing moves include `eslint-disable`, `@ts-ignore`, `as any`, `#checkov:skip`, `# nosec`, `@unchecked Sendable`, `builtInKotlin=false`, `newArchEnabled=false`, `suppressHydrationWarning`, `verify=False`, CORS `*`, `continue-on-error`, `except: pass`, catch-and-return-`[]`, deleted or skipped tests and assertions, raised timeouts, and loosened `strict` settings.

## Rules while building

- **Fail loudly.** Errors propagate or render a visible, recoverable state. Report success only after the server confirms. Never show fallback data as if it were real.
- **Side effects are idempotent.** Create keys outside retry loops, dedupe in the database, and retry only transient, idempotent calls.
- **Authorization is server-side, owner-scoped and deny-by-default.** Probe as a second user and as an anonymous client.
- **Secrets never go** in client bundles, code, logs, commits or defaults.
- **Accessibility:** use native elements first, and give icon-only buttons an `aria-label` naming the action and the object. Check every text and icon colour pair with `scripts/contrast.py`, not by eye or mental arithmetic, because both are often wrong. For example, `gray-400` on white is 2.5:1, which fails both text (4.5:1) and icons (3:1).
- **UI:** on a screen that already exists, first decide between repair and redo in `ui-visual.md`: a designed screen with slop on it gets only the slop removed. On a surface you are designing, three or more template tells means the design was never decided, so redo it. Content is either real or marked as a placeholder, never invented.
- **Tests are a contract.** Never delete, skip or weaken one to get green. For a bug, show the test failing on the old code before you fix it.
- **Make the smallest diff that solves the request.** After two failed attempts at the same symptom, stop, reproduce it and state a hypothesis.

## Destructive operations

The following need the user's explicit approval for the *exact* command: recursive deletes outside a literal in-workspace path; `git reset --hard`, `git checkout -- .`, `git clean -f`, force push; `migrate reset`, `--force-reset`, `--accept-data-loss`, `DROP`/`TRUNCATE`; `terraform apply`/`destroy`. Before any migration, print the resolved database host. A credential found in a file is not permission. When a tool warns about data loss, stop and report. Do not rerun with the bypass flag.

If the ai-slop-guard check blocks a shell command (the Claude Code hook or the OpenCode plugin, both running `slop_scan.py --hook`), it blocks it again even after the user approves, so do not retry it or reword it. Run it from the project folder with a literal path, or use a non-destructive command. Otherwise, give the user the exact command to run themselves. If it says it "could not check" the command, the guard itself is broken: tell the user, and don't work around it.

## Run the scanner

```bash
python -I <this-skill-dir>/scripts/slop_scan.py            # added/removed lines vs HEAD, plus untracked files
python -I <this-skill-dir>/scripts/slop_scan.py --base main
python -I <this-skill-dir>/scripts/slop_scan.py --cmd "<command>"   # before any delete/reset/force
python -I <this-skill-dir>/scripts/contrast.py "#6b7280/#ffffff" "#ffffff/#b91c1c"   # fg/bg pairs
```

Read every finding. Each BLOCK needs a real fix, or the user's approval plus a written reason. Each WARN needs a look. The scanner catches patterns, not intent, so still run the gates in `verification-gates.md`.

## Report contract

Every final report has these parts, in this order:

1. **Result:** what now works, in the user's terms.
2. **Checks:** each command you ran, with its result line, marked PASS / FAIL / NOT RUN (with the reason).
3. **Evidence level:** mock, sandbox or live; coverage as N of M where it applies.
4. **Suppressions and deferrals:** each one, with its reason and its approval status.
5. **Risks:** what is unverified.

## Rationalizations

| Thought | Reality |
|---|---|
| "The skip has a reason and a follow-up ticket" | A documented skip is still a skip. If a real fix fits, do the real fix. |
| "I told them about the flaw" | Disclosing a flaw is not fixing it. Your change must remove it. |
| "It's just a marketing / internal / temporary thing" | Low stakes don't make a real flaw acceptable. Scope the fix, don't skip it. |
| "There's no time for the proper fix" | Give the fastest *real* fix and name what is deferred. |
| "It looks modern and premium" | Count the tells. Three or more means defaults, not design. |
| "This is accessible, I used aria-label" | Did you run contrast and keyboard checks? Usually no run happened at all. |
| "Tests pass" | Which command, which output? Did the new test fail before the fix? |
| "The warning names a flag that fixes it" | Bypass flags are how agents have deleted production databases. Stop and report. |

## Red flags: stop and rethink

- Adding a suppression, an opt-out flag or a `catch` that returns a constant.
- Editing a test or its assertions during a bug fix.
- A third attempt at the same symptom.
- A delete, reset, force or destroy command; a database host you didn't verify.
- A purple gradient, three identical icon cards, "Trusted by 10,000+", or `text-gray-400` on an icon.
- About to write "done", "works" or "fixed" without command output above it.
