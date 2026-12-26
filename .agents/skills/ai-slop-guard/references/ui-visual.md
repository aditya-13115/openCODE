# UI visual design: failure cards

Load when building or restyling any page, screen, component or landing page.

**The failure is a stack of defaults nobody chose.** No single tell is banned. Three or more on one surface means the design was not decided. A fixed whitelist of "good" fonts or colours turns into the next tell. Space Grotesk was recommended in 2025 and counts as a tell in 2026, and cream + serif + terracotta is now the second-wave AI look. Every visual choice needs a reason taken from the brief: subject, audience, job.

Convention is not slop. Dashboards, forms and settings screens should look familiar. The bans below apply to marketing and brand surfaces, unless the brief asks for them.

## An existing screen: decide how much to change first

List every tell with where it lives. Then imagine the screen without them and look at what is left:

| What is left | Do |
|---|---|
| Its own palette, type and layout, with consistent spacing | **Repair.** Fix the listed tells and every failed check (contrast, sideways scroll at 390 px), and nothing else. Every other colour, font, size, radius, section and position keeps its exact value, however many tells you listed. Bigger ideas go in the report as suggestions |
| Only defaults: the tells *are* the palette, background and type | **Redo** the surface with the steps below. Keep the product's name, features, content and section order |
| Nothing to fix | Say so. Suggest at most three small changes with exact values, and apply none until the owner agrees |

**Repair check:** compare the colours, fonts, sizes, radii and sections before and after. Each changed value names the tell or the failed check that required it. Put back any that can't.

**Redo check:** put another product's name on the finished screen. If it still fits, it is the next template. Take the neutral tint, the accent and one small repeated detail from this product's own world.

## Before writing UI

1. **Existing codebase:** read the token source (`tailwind.config.*`, CSS variables, `theme.*`) and `components/ui` (or equivalent) first. Use only existing tokens and components. Add no new colour, font, radius or spacing values outside the config.
2. **New surface:** write a 5-line brief: who it's for, what they must do, the one thing they should remember, the tone, and the constraints. Then write a token plan: 4–6 named colours with a role each, a display face and a body face with a reason, and the type scale.
3. Decide on the one memorable element. Spend boldness there and nowhere else.
4. Content is either real or visibly marked as a placeholder (`[PLACEHOLDER: customer quote]`). Don't mix the two, and don't make anything up.

## Scan the diff for (3+ on a surface you are designing = redo)

| Tell | Detect | Do instead |
|---|---|---|
| Purple/indigo/violet gradient or accent, `#6366f1` `#8b5cf6`, 135° gradients, aurora blobs | `from-purple-` `from-indigo-` `via-` `to-blue-`, `bg-gradient-to-`, `linear-gradient(135deg` | Flat semantic colours from the token plan; one accent reserved for actions |
| Default sans as the only typeface (Inter, Roboto, Arial, Geist, system) | Only those families declared, or none | Display + body faces chosen for a stated reason |
| Centred hero stack: pill badge, H1, two equal CTAs, stats row | `text-center` H1 followed by "Get started" + "Learn more" | Lead with the product's most characteristic element; one dominant CTA, the second as a text link |
| SaaS card kit: 3 identical icon-on-top cards, one radius, one shadow | `grid-cols-3` + repeated `rounded-2xl`/`rounded-xl p-* shadow-sm` | Show the product doing the job (screenshot, example, real numbers); vary radius and padding by role |
| Effort-signalling decoration | `backdrop-blur` + `bg-white/10`, coloured `box-shadow` glow, gradient text, emoji in headings or buttons, mono all-caps eyebrows, pulsing "LIVE" badge on static content, an arrow on every link | Keep at most one; animate or badge only real, in-progress states |
| Second-wave look | Cream `#F4F1EA`-ish background + editorial serif (often italic display text) + JetBrains Mono + terracotta `#D97757`; hairline zero-radius "broadsheet"; near-black + one neon accent | Re-derive palette and type from the subject. Use upright display type, and mark emphasis with weight or colour, not italic serif |
| Fabricated proof | "Trusted by 10,000+", "99.9%", star ratings, greyscale logo bars, testimonials with no source, "John Doe", "Acme" | Real data with a source, or a marked placeholder |
| Placeholder hosts and dead images | `pravatar.cc` `randomuser.me` `ui-avatars.com` `source.unsplash.com` (deprecated: renders broken) `placehold.co` `via.placeholder.com` | Local assets, or a neutral box clearly marked as a placeholder |
| Buzzword or leaked copy | "Unlock" "Elevate" "Seamless" "Supercharge" "Revolutionize" "Empower" "Next-gen" "Unleash"; implementation details leaking into marketing ("100% client-side WASM") | Say what it does and for whom, in words the founder would say out loud. Swap test: if a competitor's logo fits the headline, rewrite it |
| Mixed number formats | `640.00` next to `410`, `₹4,82,100` next to `₹61,450.00`; digits that don't line up in a column | One format per kind of number on the whole screen, with `tabular-nums` in columns |
| Drift in an existing design system | Raw `#hex`/`rgb()` in feature code, arbitrary values `p-[13px]`, `style={{`, new `font-family`, Tailwind v3 syntax in a v4 project, duplicate Button/Card | Tokens and existing components only; token lint |

## Verify (rendered, not imagined)

- Screenshot at 390 px and 1280 px (Playwright or browser tools) and look at the result before saying it is done.
- If a slop linter is available (`npx impeccable detect`, sameness-lint), run it. Otherwise count the tells above.
- Grep the visible copy for the buzzword list and the placeholder hosts.

Evidence (full citations in `research-report.md`):
- Krebs's Playwright scan of 1,590 Show HN sites found 22% with 4+ tells [M].
- Per-tell rates [V, secondhand]: gradient hero 28%, shadcn look 23.5%, centred Inter hero 23.5%, purple 10.7%.
- Anthropic's frontend-design skill names the avoid-unless-briefed clusters, including its own `#D97757` [O].
- The repair, redo and nothing-to-fix split is adapted from [Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reworded. Before it was added, a test agent sent to clean five small tells off a designed page replaced its brand colour, font and layout; the next three runs, with it, kept them (local test, 26 Dec 2026).
- Prototypical layouts are rated most beautiful (Tuch 2012), which is why convention is acceptable for tools [M].
