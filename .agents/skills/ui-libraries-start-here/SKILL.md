---
name: ui-libraries-start-here
description: Read this first, before choosing, installing or hand-building any UI library, component kit, icon set, colour palette, diagram or whiteboard canvas, hand-drawn or fluid visual effect, background removal, or before picking which design skill to use. Maps each UI task to the library or skill for it, with links, install commands, licences and when not to use it.
---

# UI libraries and design skills: start here

Use this file to decide what to reach for before writing UI code. Find the task in the tables, then use the library or skill named there.

## Rules

1. Check the project first. Read `package.json` (or `pyproject.toml`) and the existing components. If the project already uses a library for the task, keep using it. Don't add a second library for the same job without asking.
2. Use a library instead of hand-building toasts, drawers, command menus, dialogs, dropdowns, icon sets or animated numbers.
3. Install per project, with the project's own package manager (npm, pnpm, yarn or bun). None of the libraries below is installed globally.
4. Ask before adding a dependency the user didn't request, and say what it is for.
5. Check the licence column before shipping. tldraw needs a licence key in production; the others are open source.
6. Use one standout effect per screen at most (animated background, fluid, 3D, sketch style). Everything else stays plain.

## Libraries by task

### Components and primitives

| Task | Use | Install | Licence | Notes |
|---|---|---|---|---|
| Ready-made React components you own and edit | [shadcn/ui](https://ui.shadcn.com) ([repo](https://github.com/shadcn-ui/ui)) | `npx shadcn@latest init`, then `npx shadcn@latest add button` | MIT | Copies the component source into your project. The default look is now a recognisable "AI look": change the theme tokens, radius and fonts. |
| Unstyled accessible primitives (dialog, popover, menu, select) | [Base UI](https://base-ui.com) | `@base-ui/react` | MIT | Emil Kowalski's pick for new primitives. |
| Same, older and widely used | [Radix](https://www.radix-ui.com) | `radix-ui` | MIT | shadcn/ui can be built on Radix or Base UI. |
| Toasts | [Sonner](https://sonner.emilkowal.ski) | `sonner` | MIT | Skill: `ask-sonner`. |
| Drawers and bottom sheets | [Vaul](https://vaul.emilkowal.ski) | `vaul` | MIT | Upstream says the repo is unmaintained. It still works; check open issues first. Skill: `gestures`. |
| Command menu (⌘K) | [cmdk](https://cmdk.paco.me) | `cmdk` | MIT | |
| Animated numbers (counters, prices) | [NumberFlow](https://number-flow.barvian.me) | `@number-flow/react` | MIT | |
| Anything else (OTP input, charts, drag and drop, virtual lists, state, class names) | Run `/pick-ui-library` | | | Emil Kowalski's curated list. |

### Styling and icons

| Task | Use | Install | Licence | Notes |
|---|---|---|---|---|
| Utility-first CSS | [Tailwind CSS](https://tailwindcss.com) ([repo](https://github.com/tailwindlabs/tailwindcss)) | `tailwindcss`, set up per [the install guide](https://tailwindcss.com/docs/installation) for your framework | MIT | v4 is configured in CSS, not `tailwind.config.js`. Skill: `ui-styling`. |
| Icons | [Lucide](https://lucide.dev) ([repo](https://github.com/lucide-icons/lucide)) | `lucide-react` (other frameworks have their own package) | ISC | Use one icon set per project. Import icons one by one so unused ones are tree-shaken. |
| Colour palettes that meet a contrast target | [Leonardo](https://leonardocolor.io) ([repo](https://github.com/adobe/leonardo)) | `@adobe/leonardo-contrast-colors`, or the web app | Apache-2.0 | Generates colour scales from target contrast ratios, so text and UI colours pass WCAG by construction. |
| Describe a brand's look to agents | [DESIGN.md](https://github.com/google-labs-code/design.md) | `npm install @google/design.md` (CLI to lint the file) | Apache-2.0 | A file format: YAML design tokens plus written rationale, kept at the repo root. Skills `design-md` and `stitch-extract-design-md` write one; `awesome-design-md` fetches a ready one for 134 known brands. |

### Animated and decorative components

Use these for marketing pages and hero sections, not for app UI people use all day.

| Use | Link | Notes |
|---|---|---|
| Magic UI | [magicui.design](https://magicui.design) ([repo](https://github.com/magicuidesign/magicui)) | MIT. Animated components installed through the shadcn CLI; copy the command from each component's page. |
| Aceternity UI | [ui.aceternity.com](https://ui.aceternity.com) | Animated sections. Free and paid components; check the licence of each one. |
| 21st.dev | [21st.dev](https://21st.dev) | Community component registry. Quality varies by author. |
| Beautiful UI | [beautifului.dev](https://beautifului.dev) | Design component collection. Check its licence before use. |
| RareUI | [rareui.in](https://rareui.in) | Design component collection. Check its licence before use. |

### Canvas, diagrams and effects

| Task | Use | Install | Licence | Notes |
|---|---|---|---|---|
| Sketchy diagrams or wireframes inside an app | [Excalidraw](https://excalidraw.com) ([repo](https://github.com/excalidraw/excalidraw)) | `@excalidraw/excalidraw` | MIT | React component. For a one-off diagram, use excalidraw.com and export instead. |
| Infinite canvas or whiteboard as a product feature | [tldraw](https://tldraw.dev) ([repo](https://github.com/tldraw/tldraw)) | `tldraw` | Own licence | Free in development. Production use needs a licence key from tldraw.dev. |
| Hand-drawn look for shapes, charts or SVG | [Rough.js](https://roughjs.com) ([repo](https://github.com/rough-stuff/rough)) | `roughjs` | MIT | Small, works on canvas and SVG. |
| Small line illustration that answers the pointer (hero, empty state) | [Hairline](https://hairline.lucasmarkes.com) ([repo](https://github.com/lucasmarkes/hairline)) | `@lucasmarkes/hairline` | MIT | 33 isometric line figures, no dependencies, React 18+ optional (`/react`), ESM only. Set `--hairline-plate` to the page background. With `prefers-reduced-motion` nothing plays by itself, but figures still answer the pointer. |
| Fluid, smoke or ink background | [WebGL Fluid Simulation](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) | No npm package; copy `script.js` (shaders are inline) and drop its `dat.gui` panel | MIT | GPU heavy. Turn it off for `prefers-reduced-motion` and on low-power devices. |
| Cut a subject out of an image (remove background) | [rembg](https://github.com/danielgatis/rembg) | `pip install "rembg[cpu,cli]"`, then `rembg i input.png output.png` | MIT | Python, runs locally. Downloads its model on first run. Use `[gpu]` instead of `[cpu]` with an NVIDIA GPU. |
| 3D scenes, explainers, interactive models | Skill `3dviz-pro-max` | Three.js or Blender, chosen by the skill | MIT | Its Python helpers need Python 3. |

## Design skills: which one to use

Several installed skills claim general UI work. Pick one per task so their rules don't conflict.

| Situation | Skill | Why |
|---|---|---|
| New page or site that must not look AI-generated | `hallmark` | Builds new designs and runs its own "sloplint" checks. Only touches an existing design when you name it (`/hallmark redesign <path>`). |
| Critique, audit, polish or fix an existing interface | `impeccable` | Design review across hierarchy, type, colour, motion, copy, accessibility and edge cases. |
| Choose a style, palette or font pair from a catalogue | `ui-ux-pro-max` | Local searchable data: 80 styles, 194 palettes, font pairings. Scripts need Python 3. |
| shadcn/ui and Tailwind implementation details | `ui-styling` (or `shadcn-ui`) | Component and theme setup. |
| Distinctive look for new UI, no catalogue | `frontend-design` | Anthropic's general aesthetic guidance. |
| Landing page with conversion copy | `landing-page-design` | Applies one fixed visual system; it also matches most UI work, so say when you don't want it. |
| Animation, motion and interaction polish | `emil-design-eng`, `animate`, `review-animations` | Emil Kowalski's motion rules. |
| Stress-test a component with worst-case data | `break-ui` | |
| Logos, banners, brand identity, tokens, HTML slides | `design`, `banner-design`, `brand`, `design-system`, `slides` | From ui-ux-pro-max. Logo and icon generation calls Gemini or other image APIs, and only with an API key you set. For .pptx files use `pptx`. |
| Generate screens from a prompt with Google Stitch | `stitch-generate-design`, `stitch-loop` and the other `stitch-*` skills | Need the `stitch` MCP server, which is configured but needs the `STITCH_API_KEY` environment variable. If its tools return authentication errors, ask the user to set the key. |
| Design from or into Figma | `figma-*` skills with the official Figma MCP | Already configured. |

## Not installed

- **Unslop** ([heydamir/unslop](https://github.com/heydamir/unslop)): cleans up AI-looking screens, the same job as `impeccable` and `ai-slop-guard`. In a test on one dashboard it did no better and made up month names and amounts. Its two useful parts (when to repair instead of redo, and rules for Arabic, Hebrew, Chinese, Japanese and Korean) are in `ai-slop-guard`.
- **Figma Context MCP** ([GLips/Figma-Context-MCP](https://github.com/GLips/Figma-Context-MCP)): does the same job as the official Figma MCP and needs a Figma access token. Use the official one.
- **Astryx** ([meta/astryx](https://github.com/meta/astryx)): Meta's open design system (React 19 and StyleX, MIT, in beta). Its skill expects the `astryx` CLI (`npm i -g @astryxdesign/cli`), so it isn't installed. Use it only in a project that adopts Astryx (`npx @astryxdesign/cli init`).
