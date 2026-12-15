# Mistake log

Every mistake caught in a build becomes a rule here. Read this before building; add to it after every review.

| # | Mistake | Rule now |
|---|---|---|
| 1 | Rating icon and text placed on top of the pill box instead of inside it | Anything that sits on a box is a child of that box |
| 2 | Logo slider built as a 3,500px box of images → messy editor, horizontal scrollbar | Sliders = Custom HTML + Slick; nothing past the content width |
| 3 | Header not sticky | Outer/Inner box pattern (conventions.md) on every page |
| 4 | Same gradient CSS repeated for every card | One class or one grouped selector per rule |
| 5 | Long slug section names | Short content names: Header, Hero, Testimonials, Footer |
| 6 | Spacing eyeballed | Positions from PDF geometry; text box top = glyph top − (line-height − (ascent+descent)×size)/2 |
| 7 | Text wrapped on different words than the design | Fit each multi-line box width in a browser (fitwidth.py), allowing for breaks after hyphens |
| 8 | Mobile text widths spilled past 320px → sideways scroll on small phones | Clamp fitted widths to the content column |
| 9 | Mobile fonts reduced with CSS overrides | Native mobile `scale` (conventions.md) |
| 10 | Slick showed one dot and no side cards with 3 slides / slidesToShow 3 | slidesToShow 1 + centerMode + centerPadding |
| 11 | `.slick-list{padding:…}` shorthand removed the side cards | Only padding-top / padding-bottom |
| 12 | `<figure>` default margin pushed testimonial cards 16px down | Reset margins on semantic tags used as cards |
| 13 | Data-URI icons not showing (unescaped `"`) | Replace `"` with `'` in the SVG before URL-encoding |
| 14 | CTA heading line spacing too loose | font-size + font-family on the block tag, not only the span |
| 15 | Mobile body copy colour differed from desktop and was missed | Sample mobile text colours separately; mobile overrides via `m-dark` |
| 16 | Corrupt files inside RAR assets | Ask for zip; recover vectors from the PDF with pdfkit.drawings_svg |
| 17 | Headings exported as outlines baked into a ribbon SVG | Export shapes only (`only_fill`); all text stays live |
| 18 | Button font size wrong (header 20px, design 22px) and family changed by CSS | Measure every button; set family, size, weight natively |
| 19 | Slider did not run in Unbounce (autoplay off; only checked locally) | Follow the reference slider setup, autoplay on, user confirms in Preview |
| 20 | Bullets drawn with CSS | Box holding SVG icon + text |
| 21 | Mobile line-height CSS added | None; native scale is enough (replaces the old exception in 9) |
| 22 | Extra hover, focus and card effects in CSS | Native hover only |
| 23 | Form styled mostly with CSS | Native panel first, CSS only for the gaps |
| 24 | Static logos and groups loose in sections | Every group in a box |
| 25 | CTA art placed as an image inside the box; mobile CTA not a clean full width | Own section, negative offset, box background, full-width section on mobile |
| 26 | Google Fonts link added | Unbounce fonts only |
| 27 | 1240 width used on a 1200 design | Read content width from the header |
| 28 | Textarea resizable | `resize:none` |
| 29 | Full-width backgrounds exported at 1440 / used as image elements | 1920px desktop, 600px mobile, as section backgrounds |
| 30 | Page width set to the bare content width (1200), no side space | Page width = content + 40; content starts at left 20 (replaces the width part of 27) |
| 31 | Mobile side space not stated as a rule | Page 320, content 315, 2.5px each side |
| 32 | Heading line-height on the tag did not apply in the editor | Line-height on a span inside the heading tag; no line-height or font-size CSS |
| 33 | Textarea half width in a two-column form | One CSS rule sets that field's container and input to 100% |
| 34 | Required `*` shown on labels when the design has none | Keep fields required; trim the `*` with a script |
| 35 | Multi-step: field overlap when option buttons are taller than native options | Every field's full position per step with !important; never rely on published positions |
| 36 | Multi-step: button rule `#button:has(#step_0.active)` never matched | `#form:has(#step_N.active) #button` |
| 37 | Multi-step: CSS typos (`##id`, missing comma, `top:-10` without px) and repeated rules | Grouped selectors, one rule per job, check before delivery |
| 38 | Multi-step: unanswered question sent the visitor to DQ | Conditions skip unanswered fields so Unbounce shows "required" |
| 39 | Cookie script used the old `UnbounceMultiStep` plugin and saved on DQ, not on submit | Native form: cookie in `ub.hooks.afterFormSubmit`; DQ cookie optional |
| 40 | Captcha div was hCaptcha but the script loaded reCAPTCHA; `getElementById("myForm")` threw | hCaptcha api.js as its own tag, gate Submit in a capture click, inline error |
