# UX, accessibility and UI states: failure cards

Load this file when building forms, modals, menus, lists, buttons, async actions, error/empty/loading states, or responsive layouts.

**AI UI defects can't be seen in a screenshot.** In one study, agents built 90 sites: 80 worked perfectly, all 90 failed colour contrast, and no run did a single accessibility check. Prompting a model to "be accessible" adds ARIA slop and can lower functional quality. **Running a checker and fixing what it finds works.**

## Every async action ships with these states

| State | Required behaviour |
|---|---|
| Pending | Disable the trigger as soon as the request starts and keep its label (add a spinner or "Deleting…"). Ignore a double-click. |
| Error | A visible, recoverable message near the action: what happened, whether data is safe, and what to do next. Offer retry where it makes sense. The error never goes only to the console. |
| Success | Show it only after the server confirms (after `await` resolves). Never fire a toast optimistically. |
| Optimistic update | Snapshot first. Roll back on error, or offer Undo. |
| Empty / sparse / long content | Explain the screen and offer one next action. Long names use `min-w-0`, `truncate`/`line-clamp`, `break-words`. |
| Loading | Skeleton that mirrors the final layout. No layout shift when data arrives. |

## Failure cards

| Failure | Detect | Prevent / fix |
|---|---|---|
| Stuck spinner or silent error | A `catch` that only calls `console.*` or returns `[]`/`null`. Force a 500, go offline, or use a bad key and watch whether loading ends | Error state with a retry and a next step |
| Fake success: fallback text rendered as real data; toast before the server confirms | Literal sample strings in components; toast before `await` | Show feedback after the confirmed result; show the error instead of the fallback |
| Icon-only button with no accessible name (the stock Button + Lucide icon combination) | axe `button-name`; a `<button>` whose only child is an icon | `aria-label="Delete project {name}"` (name the action and the object) plus `aria-hidden="true"` on the icon. On a shared IconButton, make `label` a required prop |
| `<div onClick>` controls; hand-rolled modal, menu or select | jsx-a11y `no-static-element-interactions`, `click-events-have-key-events`; Tab through the page | Native `<button>`/`<a>`/`<select>`. Use native `<dialog>` with `showModal()` (gives focus trap, Esc and inert background), or Radix / React Aria / Headless UI |
| Modal focus not managed | After the modal opens, `document.activeElement` is not inside it; Esc does nothing; focus is lost on close | Focus goes to the least destructive control (Cancel). Esc closes. Focus returns to the trigger on close. `aria-labelledby` points at the title |
| Destructive action without a clear confirm | Delete fires immediately, or the confirm button just says "OK"/"Yes" | The confirm names the object and the consequence ("Delete 'Q3 report'? This can't be undone."). The button repeats the verb ("Delete project"). Default focus is on Cancel |
| ARIA slop | `role="button"` on a `<button>`, invented `aria-role`, `aria-label` that doesn't contain the visible text, ARIA added everywhere | Use ARIA only when no native element fits. An `aria-label` must start with the visible label |
| Low contrast in muted text, placeholders, disabled states, table headers, chart labels | axe `color-contrast`; a script over the token pairs | 4.5:1 for body text, 3:1 for large text and UI parts. Fix the token, not each element |
| Form errors not announced or linked; wrong input types | Submit bad data and check `aria-invalid`, `aria-describedby`, and where focus lands; `type="text"` on email, phone or OTP fields | Real `<form onSubmit>` + `<button type="submit">`; inline error linked with `aria-describedby`; focus the first invalid field; correct `type`/`autocomplete`/`inputmode` |
| Focus lost after save, add or delete; selected state shown only by colour | Check `document.activeElement` after each action; no `aria-selected`/`aria-pressed` | Decide where focus goes after every action; add programmatic state plus a non-colour cue |
| Responsive breakage | `scrollWidth > clientWidth` at 320/360/390 px; `w-screen` or `100vw` on content; `h-screen` heroes; targets under 24 px; zoom disabled | `dvh`/`svh`; touch targets of 24 px (44 px on touch-first UIs); fix the overflowing element rather than adding `overflow-x: hidden` to body |
| Dead-end and facade controls | `onClick={() => {}}`, `href="#"`, copy promising features that don't exist ("we'll email you") | Every visible control is either wired up or disabled with a stated reason. Every promise in the UI maps to code |
| Microcopy slop | "Submit", "Click here", "Oops! Something went wrong", emoji, "!" in errors | A verb + object label ("Save changes", "Delete project"). Errors say what happened and how to fix it |

## Verify (run it; don't just reason about it)

- `eslint-plugin-jsx-a11y` set to error, if the project has ESLint.
- axe on each changed route (`@axe-core/playwright` or `jest-axe`): zero critical or serious issues.
- Keyboard walk: Tab, Shift+Tab, Enter, Space, Esc, arrow keys. Every control is reachable and has a visible focus ring. Never use `outline: none` without a replacement.
- Force the failure path: a 500, offline mode, a slow network (double-click the submit button), an empty list, a 200-character name.
- Automated tools catch about 57% of issues (a vendor figure), so still do the keyboard walk.

Evidence (full citations in `research-report.md`):
- Huq et al. 2026, 90 agent-built sites: none were fully accessible, and contrast failed on all 90 [M].
- Lovable audit: 29.8% of apps had unnamed buttons, against 14.9% for the human-built baseline [M, preprint].
- Suh et al.: telling the model to be accessible made results worse, while feeding checker output back helped [M].
- DAPLab ranked error handling as the #1 agent failure [M, qualitative].
- Vercel's Web Interface Guidelines [O].
