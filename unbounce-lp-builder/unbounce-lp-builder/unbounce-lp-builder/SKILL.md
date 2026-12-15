---
name: "unbounce-lp-builder"
description: Build an importable Unbounce Classic .unbounce landing page from Figma/PDF designs and assets, matching desktop and mobile layouts, using the agency's build rules.
---

# Unbounce Landing Page Builder

Turns a desktop design, a mobile design (Figma link, PDF or PNG export) and an assets folder into a `.unbounce` file that imports into the Unbounce Classic Builder and stays fully editable there.

## Folder contents — read before building
- `references/conventions.md` — how this team builds Unbounce pages (mobile scale, sticky header, sliders, buttons, forms, CSS). **Follow it over anything generic.**
- `references/element-templates.json` — real element JSON from the team's exports, one of each type. Copy shapes from here; never invent keys.
- `references/multi-step-forms.md` — how the team builds native multi-step forms (steps JSON, per-step CSS, conditions, cookies, phone format, date field, hCaptcha). Read it for any multi-step form.
- `references/multistep-skeleton/` — real export of the team's native multi-step test page; copy multi-step element shapes from it.
- `references/mistake-log.md` — every mistake caught so far and the rule that prevents it. Read it first; add to it after each review.
- `scripts/` — tools for building and checking (see "Scripts").

## Inputs to collect before building
Ask only for what is missing:
1. Desktop design and mobile design (Figma links or PDF exports, one frame each).
2. Assets folder (zip preferred; RAR has arrived with corrupt files). Note any asset that is missing or corrupt, and extract it from the PDF instead.
3. Conversion setup: form fields + thank-you dialog or URL, or phone-only CTAs (number). Multi-step form: questions per step, conditions + DQ URL, cookie days, captcha site key, TCPA text (see `references/multi-step-forms.md`).
4. Tracking: GTM ID, CallRail or other scripts (optional).
5. A reference `.unbounce` export from the same account, if a new element type is needed that `element-templates.json` lacks (for example a checkbox field).

## Non-negotiable build rules
1. **Native first.** Use Unbounce's own panel for fonts, sizes, button hover and form styling (70% or more of a form). Custom CSS only for what the panel cannot do.
2. **Page width = content width + 20px on each side.** Read the content width from the design header first (e.g. 1200), then set the Unbounce page width to content + 40 (1240). Content starts at left 20. Mobile: page 320, content 315, 2.5px each side.
3. **Group content in boxes.** Anything on a box is its child (`containerId`, relative offsets). Logo/badge rows, title groups, cards and bullet items each get a box.
4. **No horizontal scrollbar or overflow mess.** No content past the content wrapper (desktop 20 → page − 20, mobile 2.5 → 317.5); only backgrounds and the sticky header wrapper run full width. Logo and testimonial sliders are Custom HTML + Slick, autoplay on. Never an oversized box of images.
5. **Sticky header, always** (Outer/Inner box pattern).
6. **Full-width backgrounds: 1920px desktop, 600px mobile, set as section backgrounds.** Overlapping CTAs: own section, negative top offset, box background image, full width on mobile.
7. **Never set line-height or font-size with custom CSS** (desktop or mobile). Heading line-height goes on a `<span>` inside the heading tag (see Text HTML in `conventions.md`). Mobile font size = native mobile scale. Only exception: text inside a Custom HTML slider, which has no style panel.
8. **Bullets = box + SVG icon + text.** No CSS bullets.
9. **Fonts from Unbounce**, no Google Fonts link.
10. **Textarea `resize:none`.**
11. **Write CSS once.** Shared classes or grouped selectors. One global stylesheet: base → header → sections → components → `@media(max-width:600px)`.
12. **Best practices.** One h1, h2 per section, alt text, compressed images (JPG ~80–85), accessible contrast, real `tel:` links, no unused assets, smooth scroll.
13. **Short, content-based names.** `Header`, `Hero`, `Why Us`, `CTA Banner`; never long slugs or `Section 1`.
14. **Exact spacing.** Measure every position, size, font size and gap from the design; fix anything off by more than 2px (except differences caused by rule 7).
15. **Never change client copy.** Flag apparent copy or layout mistakes in the delivery note.

## Development steps
Track these as a task list.

0. **Read the header first.** Note the content widths, then add the side space: page width = desktop content + 40; mobile page 320 = content 315 + 2.5 each side.
1. **Extract the design.**
   - Render the PDFs at 1:1 (`pdftoppm -r 72 -png`) and view them in slices.
   - Pull exact geometry with `pdfplumber`: words (x, top, size), images (bbox), rects and curves. Figma exports text as Type3 glyphs: font names are hidden, so identify fonts by comparing measured line widths in a browser.
   - Pull the palette from vector fills with PyMuPDF `get_drawings()`; sample text colours from the render, separately for mobile.
   - Extract images with PyMuPDF (`extract_image` + smask → RGBA).
   - Vector icons missing from the assets → `scripts/pdfkit.py drawings_svg(pdf, bbox, out, only_fill=…)`. Export shapes only; text stays live.
   - Photo backgrounds → `pdfkit.clean_render(...)`: redact text/cards, delete foreground image xrefs, render the clean backdrop.
2. **Write a section map before coding.** For every section: desktop and mobile top and height; elements with desktop and mobile rects, which are hidden per breakpoint; each element's parent container; the group boxes; which settings are native and which need CSS; each button's font size; font, size, weight, line-height, colour, alignment; which elements share a class. Section order is the same on both breakpoints. Heights must sum to the full page on both layouts. An element straddling two background colours → keep it inside one section and draw the two-tone background with CSS.
3. **Prepare assets.** Provided assets first, then PDF extracts. Trim transparent padding so nothing passes the content width. Clean file names (`hero-bg-desktop.jpg`, `award-bbb.png`).
4. **Generate with a script**, never hand-written JSON. Reuse helpers from `scripts/example_build_oakland.py` — it is an older build, so where it differs from the rules above (CSS overrides, image backgrounds, line-height on the heading tag), the rules win (helpers for block, box, text, image, button, form, lp-code, stylesheet, script, packaging) and `element-templates.json`.
   - Text box top = PDF glyph top − (lineHeight − (ascent+descent)×fontSize)/2. (ascent+descent)/em: Lato 1.200, Red Hat Display 1.323, Poppins 1.400 — read others from the font file.
   - Multi-line text: run `scripts/fitwidth.py` to get the box width that wraps on exactly the design's words; clamp it to the content wrapper.
   - Mobile text: native `scale` = mobile size / desktop size; mobile `size` = visual / scale.
5. **Package** in the export structure from `conventions.md`, GNU tar, `<page-name>.unbounce`.
6. **Verify before delivering.**
   - `scripts/preview.py <extracted_root> <preview_dir>` → desktop.html / mobile.html that mimic Unbounce (positions in a stylesheet, mobile scale as a transform, lp-code, stylesheets and scripts).
   - `scripts/qa.py <preview_dir>` → full-page heights, overflow at 1920 / 1440 / 1280 / 390 / 355 / 320 with the safety net off, header top after scrolling (must be 0). CDN libraries are served locally by `scripts/cdn.py` (npm install jquery@3.6.0 slick-carousel@1.8.1).
   - `scripts/align.py <preview_dir> <design_desktop.png> <design_mobile.png>` → per-element offsets over 2px. Confirm flags with zoomed side-by-sides; text on photos is a frequent false flag.
   - Settings check: every button and form value set natively; no Google Fonts link, CSS hover or CSS bullets in the stylesheets.
   - `scripts/check_rules.py <extracted_root>` → page width, side space on both breakpoints, heading span line-height, no `line-height` / `font-size` in CSS. Must print `OK`.
   - Functional checks in Playwright: slider autoplay/arrows/dots/swipe, consent gate, form fields, no JS errors.
   - Integrity: valid JSON, unique ids, every `containerId` exists, every referenced asset uuid bundled, no unused assets, no duplicate CSS selector blocks.
7. **Deliver.** Ask the user to check the slider in Unbounce Preview. Send the `.unbounce` file and the desktop and mobile preview PNGs. In a few lines: what shows only in Preview/live, what was recreated or substituted, design issues flagged, and what the user must set in Unbounce (conversion goal, integrations, form confirmation).

## Scripts
| Script | Use |
|---|---|
| `pdfkit.py` | `drawings_svg` (vector shapes in a bbox → SVG), `clean_render` (backdrop with text/foreground removed) |
| `fitwidth.py jobs.json out.json` | Box widths that reproduce the design's line breaks |
| `preview.py root out` | Approximate Unbounce render of the variant, desktop + mobile |
| `check_rules.py root` | Page width, 20px / 2.5px side space, heading markup, forbidden CSS |
| `qa.py prev` | Screenshots, overflow and sticky-header checks |
| `align.py prev d.png m.png` | Per-element offset report against the design |
| `cdn.py` | Serves jQuery / Slick locally for the preview |
| `example_build_multistep.py out` | Worked generator for a 3-step native form (fields, per-step CSS, all scripts) |
| `mock_multistep_test.py out` | Tests the multi-step scripts and step layout on mock markup |
| `example_build_oakland.py` | Full worked generator to copy from |

## Known Unbounce limits to tell the user
- Text alignment and colour are per element, not per breakpoint: change them on mobile with a class in the media query.
- CSS/JS effects (sticky header, sliders, icons, gradients, clip-paths) show in Preview and live, not in the editor canvas.
- Pages generated as HTML through the Unbounce API are not editable in the Classic Builder. The `.unbounce` import is the editable route.
- The local preview is not Unbounce. Claude cannot test the import itself; an import error goes back into the same chat.

## After every review
Add each mistake the user reports to `references/mistake-log.md` with the rule that prevents it, update `conventions.md` if it is a convention, and re-package the skill.
