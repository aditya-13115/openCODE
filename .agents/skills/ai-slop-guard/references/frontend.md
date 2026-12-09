# Frontend engineering (React, Next.js, Vue, Svelte, TypeScript, CSS/Tailwind)

Load when editing components, hooks, routing, data fetching, styling, or build config.

**The best-measured failure is version drift.** Code written for a framework version older or newer than the one installed. Vercel's Next.js 16 evals: 53% pass with no docs, 100% with version-matched docs in context [V]. A smarter model does not fix this; it recurs at every major release.

## Before writing

1. Read `package.json` + lockfile: framework, router, React, Tailwind, data-layer versions.
2. Read the docs **for those versions**, preferring bundled docs (`node_modules/next/dist/docs/` on Next.js 16.2+; a managed AGENTS.md block on 16.3+), else version-pinned Context7. Prefer retrieval over memory for any API that changed in the last two majors.
3. Explore the project's existing patterns (data layer, components, utils, tokens) **before** the docs: what the repo already does wins.
4. Search for an existing helper/component/type by name **and** behaviour before creating one.

## Scan the diff for

| Pattern (added lines) | Means | Do instead |
|---|---|---|
| `getServerSideProps` / `getStaticProps` / `next/router` under `app/` | Pages Router API in App Router | Server Components, `next/navigation` |
| sync `cookies()` / `headers()` (Next 15+), `middleware.ts` on a version that uses `proxy.ts` | Version drift | Check the installed version's docs |
| `@tailwind base` or a new `tailwind.config.*` in a Tailwind v4 project; `bg-opacity-*` | v3 syntax in v4 (fails silently) | `@import "tailwindcss"`, `@theme`, `bg-black/50` |
| `useEffect` containing `fetch(` + `setState` | Hand-rolled fetching: no abort, no `res.ok`, no cache, races | Project data layer (TanStack Query, SWR, RTK Query, Server Components); else `AbortController` + `res.ok` check + error state |
| `setState` inside `useEffect` computing from props/state | Derived state in effect | Compute during render (`useMemo` only if measured expensive) |
| `eslint-disable` (esp. `react-hooks/*`), `as any`, `as unknown as`, `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, non-null `!` on untrusted data, `strict: false` | Silencing | Fix the dependency/type; derive types from the source (`z.infer`, ORM/API types) |
| `suppressHydrationWarning`, `dynamic(..., { ssr: false })` added to fix a hydration error | Symptom patch | Find the value that differs server vs client (`Date`, `Math.random`, `window`, `localStorage`, locale formatting); pass it from the server or isolate a client-only leaf |
| `'use client'` at top of `app/**/layout.tsx` or `page.tsx` | Boundary pushed too high | Keep `'use client'` on interactive leaves |
| `!important`, `z-[9999]`, magic px offsets, extra wrapper divs, inline `style={{` | CSS escalation without seeing the page | Find the stacking context / parent layout; use tokens and the z-index scale; screenshot |
| `onClick={() => asyncFn()}` with no pending/error handling; `setState` before an unawaited request | Fire-and-forget mutation | Named async handler, try/catch/finally, pending state, rollback |
| `import _ from 'lodash'`, whole icon libraries, sequential independent `await a(); await b();`, raw `<img>` in Next.js | Naive performance | Direct imports, `Promise.all`, `next/image` |
| New file exporting something that already exists (`formatDate`, `Button`, `useDebounce`) | Duplicate instead of reuse | Import the existing one; if fixing a bug, grep for the same pattern and fix every instance (or list them) |

## Verify

- Whole-project `tsc --noEmit` (or the repo's typecheck), lint, tests: quote output.
- React compiler lint rules (`react-hooks` recommended preset: `set-state-in-effect`, `refs`, `purity`) catch several of the above mechanically.
- Build once (`next build` / `vite build`) when touching routing, server/client boundaries or config.
- UI changes: screenshot the page. A passing test suite has coexisted with a visibly broken page.
- Changes that touch a shared component: check its other call sites still render.

Evidence: Vercel AGENTS.md eval [V]; GitClear duplication 8.3%→12.3%, moved code 25%→<10% [V]; CodeRabbit ~8x excessive I/O in AI PRs [V]; React lint docs, Next.js hydration docs, Tailwind upgrade guide [O]; useEffect/suppression/duplication patterns [P]. Citations: `research-report.md`.
