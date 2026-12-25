---
name: awesome-design-md
description: "Use when the user wants a page or app in the design language of a known brand, such as 'make it look like Apple', Stripe, Linear or Notion, names awesome-design-md or getdesign.md, or wants a reference look before designing a new interface."
---

# Brand design files

134 ready-made `DESIGN.md` files, one per brand: colours, type sizes, spacing, components, do's and don'ts. Community analysis of public websites, not the brands' official systems.

## Use one

1. Find the brand in [references/brands.md](references/brands.md) (search it; don't read it all). If the user hasn't chosen, offer three that suit the product.
2. Fetch it:

```
python <this skill>/scripts/get_design.py apple --out docs/design/apple.md
```

Use `--out DESIGN.md` only in a new project that has no design file.

3. Read the whole file, then look at the brand's live page of the same kind (`site_check.py capture` in `craft-anything` takes the pictures). **Where they differ, the live page wins.** Stripe's file asks for pill buttons and a gradient; its pricing page has square corners on plain white.
4. Show three to five live options with real content, for a new app too, and build the one the user picks. Ask for the product's name and real prices; mark invented ones as samples.
5. Build with the project's own components. Put the file's values in the project's tokens, not in each component.
6. Check at 390, 768 and 1440 px in Edge: contrast, keyboard use, long text, 44 px touch targets. The brand file may ask for smaller text and buttons than that.

## The owner's rules win over the file

- **No serif or italic text.** The script prints the lines that ask for it (Claude, Anthropic and The Verge do, among others). Keep that brand's sizes and spacing, and use an upright sans-serif.
- Phone fixes don't change the desktop layout.

## Keep it honest

- Take the style, not the identity: no logo, brand name, slogans, photos or icons.
- For anything public, change the main colour and typeface too, so nobody takes it for that brand. Say so when you deliver.
- Brand fonts such as SF Pro or Copernicus need a licence. The files list substitutes: download the open one (such as Inter) and host it in the project.
- The files describe still pages. Animations from a video or a launch page aren't in them; build those separately (`animate`, `choreograph`).
- A first pass won't look like the real site. Compare side by side and refine.

The files are MIT; the script adds the credit line. It uses one fixed commit that was looked at first. To move to a newer one, change `COMMIT` in the script. getdesign.md also sells a bigger paid set; nothing here needs it.

For a design file of the user's own site, use `stitch-extract-design-md`.
