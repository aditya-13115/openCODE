# Arabic, Hebrew, Chinese, Japanese and Korean screens: failure cards

Load when any visible text is Arabic, Persian, Urdu, Hebrew, Chinese, Japanese or Korean, or when a screen is translated into one of them. Where a rule here differs from another card, this one wins.

**The failure is a Latin screen with the words swapped.** The text changes and everything around it (fonts, slant, line breaks, direction, signs) stays Latin.

## Every one of these scripts

| Failure | Detect | Do instead |
|---|---|---|
| Fake italic | Computed `font-style: italic` on native text. These fonts have no italic, so the browser slants the letters | Upright. Show emphasis with weight or colour |
| Latin label habits | `text-transform: uppercase`, or `letter-spacing` on small or Arabic text | Remove both. Tracking pulls joined Arabic letters apart at any size |
| Font chosen by accident | A Latin family comes first in `font-family`, so the browser picks a fallback for every native letter | Put a family drawn for the script first, with the weights you use, and load it. If the project can't load fonts, name the system families for that script first |
| Wrong letter shapes or breaks | `<html lang>` missing or still `en` | `ar`, `fa`, `ur`, `he`, `ja`, `ko`, `zh-Hans` or `zh-Hant`. Chinese and Japanese share characters, and `lang` picks their shapes |
| Cramped lines | Latin line heights (1.05 headings, 1.4 body) | Arabic: body 1.6–1.8, headings 1.3–1.4. Hebrew: body 1.5–1.6, headings 1.15–1.25. Chinese, Japanese, Korean: body 1.5–1.7 |
| Mixed number or punctuation style | Two digit systems on one screen; `,` `?` `.` after native text | One digit system, through `Intl.NumberFormat`. Arabic `،` `؛` `؟`. Japanese and Traditional Chinese `、` `。` `「」`. Korean uses Latin marks |
| Quoted scripture or poetry | Text written or shortened by the model | Copy it exactly from a source the owner names, or leave a marked empty slot |

## Right to left: Arabic, Persian, Urdu, Hebrew

| Failure | Detect | Do instead |
|---|---|---|
| Half-mirrored page | No `dir="rtl"` on `<html>`; `margin-left`, `ml-*`, `text-left`, `left:` in the styles | `dir="rtl"` on the root and logical properties (`margin-inline-start`, `ms-*`, `text-start`). The sidebar, logo and first action move to the right, and progress fills from the right |
| **The sign jumps:** `+12%` shows as `12%+` | Any `+`, `-` or `−` before a number in right-to-left text | `<bdi dir="ltr">+12%</bdi>` around every signed number |
| Latin text drags punctuation | Names, codes, versions and emails inside a native sentence | Wrap each one in `<bdi>`. Email, URL, phone and code fields stay `dir="ltr"` |
| Wrong icons mirrored | Back or next arrows still pointing the Latin way, or a flipped clock or logo | Mirror only icons that mean direction. Leave play, clock, tick, search and logos alone. Never flip a whole container |
| Hebrew buttons that address one gender | Slash forms or a masculine command on a button | A noun or infinitive |

## Chinese, Japanese, Korean

| Failure | Detect | Do instead |
|---|---|---|
| Korean words split across lines | Korean text with no `word-break` rule | Korean only: `word-break: keep-all` with `overflow-wrap: anywhere` |
| Japanese or Chinese line starts with a small kana or a closing mark | No `line-break` rule | `line-break: strict` |
| One character alone on the last line of a heading | Look at it at 390 px | `text-wrap: balance` |
| Heading hardly heavier than the body | Heading weight 500 | 600–700, because dense strokes hide small weight steps |

## Verify

- Render at 390 px and 1280 px and look at every number with a sign, every arrow and every line end.
- Scan computed styles: zero italic, uppercase or tracked native text, and the first font family covers the script.
- Say in the report that the wording needs a native reader, unless one has checked it.

Adapted, shortened and reworded from [Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
