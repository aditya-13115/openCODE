# Screens, gestures, words

The owner's bar: premium, simple, easy on a phone and a laptop, smooth on slow devices, nothing that "looks AI".

## The look ("Open", chosen from three live ones)

- The picture fills the screen. Words and large thin numbers stand straight on it, over a soft shade that fades out.
- One typeface, Jost, light weights, upright, hosted on our own site. No italics, no serif.
- One white button for the main action of a page. Everything else is quieter.
- What is chosen is marked by weight or a line, not by another box.
- Not used: rounded see-through boxes round every control, thin outlines everywhere, gold buttons, gradients, glass effects, icons without a job, praise words.
- All colours and sizes come from `styles/tokens.css`, one style file per part of the page. Sizes in rem; the root grows on large monitors by width **and** height.

## The way through

Any home in three taps: tower, floor, plan or walk. Each page has one main action. The last home opened is remembered. Another tower keeps the floor.

- **Lift**: drag, tap, one up, one down, arrow keys, Page Up and Down, Home, End. It is a slider for screen readers. It takes the finger with pointer capture and stops the page from scrolling.
- **Address**: everything is in the part after `#`, so a copied link opens the same home, page and design. Going up a page never adds a step to the history; back never leaves the site; Esc and Backspace do the same, except in a field or full screen.
- **Tour**: about a minute through the best places, stops at the first touch.
- **Hints** name the gesture of the device in hand (tap, click, keys), sit in the free part of the picture and disappear after use.

## Every screen has these states

Opening (static, at once), loading with its share, slow (after 12 s, a way out), failed with "Try again" in place, no 3D on this device, wrong passcode (text selected, ready to type again), empty, done. An error never replaces a picture that already works. Success is said only when it happened.

## Touch, mouse, keys

- Targets 44 px, 48 px on touch. Inputs 16 px or more, or iOS zooms in.
- Safe areas for notch and home bar on all four sides, sideways too. The keyboard must not cover a form.
- **Nothing moves under a finger.** Keep space free for a panel that will grow. A browser sends a click after a tap: if the page moved, it lands on another button (floor 9 became 8, phones only, ERR-060). Record the events before guessing.
- Keys typed into a form must not walk through the flat (ERR-039). A held key is one step.
- Closing twice quickly goes back once.
- Hover is an extra, never the only way to learn something.
- On a phone lists show whole or fade out where they go on. On a mouse, no strip that only scrolls sideways.

## Readable and usable by all

- Contrast 4.5 to 1 at least, measured against the picture really behind the words, at each place, on a white sky. First project: 7.95 at the lowest by day.
- Focus ring of light between two dark rings, visible on any picture.
- Buttons have names that say what they do; changing percentages are not read out.
- Letters at 200% still fit, nothing runs past an edge. Long project names wrap.
- Reduced motion: jumps in place of walks and fades, no glide.

## Plan labels, pictures, numbers

Labels stay inside the screen, the picked room first, those without room left out. Sizes as printed in the brochure. Flat numbers as the builder writes them (floor, then flat).

## Enquiry and sharing

- WhatsApp message that names tower, flat, floor and design, with a link **without** the passcode. The number in `project.json`: country code first, digits only; empty lets people choose.
- Phone numbers: accept spaces, +91 and a leading 0. Only the digits 0 to 9, not those of other scripts.
- Errors under their own field, focus goes there, what was typed stays. Dates follow India time.
- A copy button needs https. On the Wi-Fi address say "Press and hold the link to copy it" (ERR-025).

## Sound

Quiet loop, about a minute, without a gap: the file runs on into its own beginning and loops between two inner points. It starts with the first touch, because browsers refuse earlier, and loads only then. Stops out of sight and when muted. Mute is remembered, one visible button on every screen. Taste cannot be measured: for another sound offer three live ones.

## Words

Short and plain, for a family choosing a home. Say what a thing is. "Sample" for availability, "indicative" for finishes and views. Credits and small print are easy to find and never on the picture.

## Before showing a screen

Look at it on a small phone, phone, phone sideways, iPad both ways, laptop, ultrawide and 4K: overlaps, cut words, words past the edge, empty areas, title behind buttons, panel over the thing it describes.
