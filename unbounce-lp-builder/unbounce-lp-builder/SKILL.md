---
name: unbounce-lp-builder
description: Build an importable Unbounce Classic .unbounce landing page from Figma/PDF desktop and mobile designs plus an assets folder, matching the design within 2px and staying fully editable in the builder. Use whenever the user asks for an Unbounce landing page, a .unbounce file, or to convert a design/PDF/Figma into Unbounce.
---

# Unbounce Landing Page Builder

Turns a desktop design, a mobile design (PDF or PNG export, Figma link) and an assets folder into a `.unbounce` file that imports into the Unbounce Classic Builder and stays editable. Read `references/element-shapes.md` (exact JSON accepted by the builder), `references/lessons.md` (mistakes already made, never repeat them) and, for any form, `references/forms.md` before writing any code.

## 0. Golden rule: only emit shapes you have seen
Unbounce accepts the upload but the builder shows "Unable to load your page" if any element carries a key or value shape it does not know. Therefore:
- Copy every element shape from a real export of the same account (`references/element-shapes.md` or the user's reference file). Add no keys of your own.
- If a needed shape is not in a reference (paragraph-text form field, checkbox field, alt text, anything new), do NOT guess. Ship without it, tell the user, and ask for a reference export that contains it. Add the new shape to `element-shapes.md` once received.
- Ship in stages when anything is new: first a page without the risky element, then with it. Isolate failures by building variants (page minus form, minus custom HTML, etc.).

## 1. Inputs (ask only for what is missing)
1. Desktop and mobile designs (PDF/PNG export or Figma). Figma links cannot be opened without login; use exports.
2. Assets folder (zip/rar). RAR needs `pip install unrar-cffi` then `from unrar.cffi import rarfile`, read members one by one.
3. A reference `.unbounce` export from the same account (required for forms and Custom HTML shapes).
4. Conversion setup: form fields and redirect URL, or phone-only CTAs and number.
5. Tracking: GTM ID, CallRail or other scripts (optional).

## 2. Extract the design
- Render at 1:1: `pdftoppm -r 72 -png in.pdf out`. Desktop canvas is 1440 wide, mobile 355.
- Words/lines with geometry: `pdfplumber` `extract_words(extra_attrs=['size','fontname'])`, group into lines (same top, gap < 30, same size). Line `top` equals the text box top you should use (verified: offsets were within 2px with no correction for 97% of text).
- Images: `pdfimages -png`, merge each image with its smask into RGBA. PDF image bboxes are the drawn size BEFORE clipping and may include transparent padding: never trust them for placement. Use `scripts/match_asset.py` to find the true x,y,w,h of a provided asset in the render.
- Rects, section boundaries and cards: detect from the render with OpenCV connected components on a colour mask (close text holes with a 15px kernel). Section boundaries: scan column x=3 for colour changes with a low threshold (light-blue vs white differ by only ~22 in channel sum, use threshold 6).
- Colours: sample from the render; text colour = median of the farthest pixels from the background mode.
- Fonts: Figma PDFs embed glyphs, so family names are unknown. Guess the family visually, then determine the weight by measuring line width in the browser (`canvas.measureText`) at each weight and picking the one equal to the design line width. Display fonts were weight 700 or 800, never the 600 that looked right.
- Icons/arrows not supplied: render the region at 4x (`pdftoppm -r 288 -x -y -W -H`), turn the background colour into alpha, save as PNG. Dont trust a supplied arrow SVG orientation; match it against the design first.

## 3. Section map (write before coding)
For each section: desktop and mobile top and height, elements with both rects, hidden-per-breakpoint, parent container, font/size/weight/line-height/colour/alignment, shared classes. Section heights must sum to the full page height on both layouts (they did exactly: 5328 and 8257 in the reference build).
- A box straddling two background colours (card on a boundary): put the section boundary where the card starts, and make the section background two-tone with a CSS `linear-gradient(to bottom,#top 0,#top Npx,#bottom Npx)` on the block id. Never let children protrude out of their block.
- Block boundaries follow containers, not just colours. Elements cannot change parent per breakpoint, so any container used on both layouts must live in the same block on both.

## 4. Build rules (non-negotiable)
1. Nest content in its container: anything visually on a box is a child of that box (offsets relative to the box). Never float over a box from section level.
2. No horizontal scroll at 1920, 1440, 1280, 355. Sliders = Custom HTML (`lp-code`) with the JS in an `lp-script`; never a 3000px box of images. Add `html,body{overflow-x:hidden}`.
3. Sticky header: Header block keeps its height (reserves the space). Inside it, an outer box with `#id{position:fixed;top:0;left:0;width:100%;z-index:9999}` and an inner box `#id{left:50%;transform:translateX(-50%)}` holding the content (1240 desktop, 320 mobile).
4. Write CSS once in one `lp-stylesheet` (`placement body:after`): base, sections, components, then `@media (max-width:600px)`. Shared look = class via `customClassnames` on TEXT and BUTTON elements only (see lessons: boxes/images get CSS by id selector). Use ids for one-off rules.
5. Best practice: one h1, h2 per section, `tel:` actions via button `action {type:'phone'}`, hover and `:focus-visible` states, compressed images (photos JPG q80-85, max 2x display size), no unused assets, smooth scroll. Alt text: the builder shape is unknown, see "Known unknowns".
6. Short content-based names: `Header`, `Hero`, `Awards`, `About`, `Cases`, `Verdicts`, `Testimonials`, `CTA`, `Footer`; elements `Hero Title`, `CTA Button`. Never slugs.
7. Exact spacing within 2px, verified with the overlay loop in section 7.

## 5. Coordinate mapping
- Desktop x: `x - 100` (canvas 1440 to content 1240). Mobile x: `x - 17.5` (canvas 355 to 320).
- Children: offset = absolute position minus parent's absolute position (a block's origin is `(100, block top)` desktop, `(17.5, block top)` mobile).
- Text box top = pdf line `top`. Height = lines x line-height.
- Wrapping: set text width to the widest design line in that element + 4px (not the container width) so the browser wraps on the same words. Centered text: x is the centre; box x = centre - width/2.
- Mobile text that is just smaller: `breakpoints.mobile.geometry.scale = mobileFont/desktopFont` and `size.width = visualWidth/scale`. Use scale only when `|mobileLH - desktopLH*scale| * (lines-1) <= 1.6px`; otherwise create TWO text elements (desktop one hidden on mobile, mobile one hidden on desktop) via `geometry.visible` per breakpoint. Heading duplicates are accepted.
- Colour, alignment, weight and font family are per element, not per breakpoint. If mobile needs another colour, put one class per colour (`mc-<hex>`) with `@media (max-width:600px){.mc-xxxxxx span{color:#xxxxxx!important}}`.
- Buttons: DO NOT use mobile `scale` (not in reference shapes). Keep the real mobile size and set the mobile font size in CSS: `@media(...){#btn .label{font-size:20px}}`. Arrow icons via `.label::after` with a data-URI SVG background; hide arrows on mobile if the design has none.
- Backgrounds: hero background images are composed with PIL (navy base, photo at fitted alpha with edge fades, red polygon from detected diagonal) at 2x, no text baked in. Mobile hero background is applied by CSS `#hero{background-image:url(data:...)!important}` inside the media query, not by a mobile style override. Fit the photo alpha by least squares against a clean strip of the render.
- Icon circles behind SVG icons: separate boxes created before the icon (z-order = creation order).
- Review stars, small icons, arrows that can be recreated cheaply: inline data URI in CSS counts as bundled, no asset needed.

## 6. Forms (highest risk element) - read `references/forms.md` first
House method, in this order:
1. Read the form structure from the design first (steps, fields, types, columns, required, rules). Freeze the Internal Field IDs.
2. Structure: Form Container box > Form Header box (heading inside) > Form element dropped in the container, submit/Next as child of the form.
3. Style NATIVELY first (form Style/Field/Label/Button settings), desktop and mobile. Then custom classes. CSS last, only for what is left.
4. Single step: native styling is usually enough. Multi step: use the NATIVE Unbounce multi-step form, then solve step height, Next-button position, mixed columns and pill radios with `templates/form/css/`.
5. After styling: behaviour with JS, one file per concern (`templates/form/js/`: qualify, once-cookie, phone-format, date-input, optional recaptcha). Never merge scripts into one file, never merge all CSS into one file (a few minor lines may share `form-minor.css`).
6. Only reference-proven JSON shapes (single-line, email, phone, one step). Multi-step arrays, radio, checkbox, dropdown, long text, date are NOT proven: ask for a reference export that contains them, otherwise ship the proven part and tell the user which fields to add natively (give exact Internal Field IDs).
7. Always provide the form confirmation `sub_pages` entry and set `has_form` to match (False and empty `activeGoals` when there is no form).
8. Deliver with a `form-ids.txt` listing the generated element ids used in the JS CONFIG blocks, and say the logic was tested in a mock page (`scripts/test_form_scripts.py`) but not inside Unbounce.

## 7. Generate, verify, iterate
1. Write a Python generator from the section map (helpers: block, box, text, image, button, form, code, stylesheet) that supports parent containers and assigns ids and z-index in creation order (parents before children).
2. Package exactly like a real export: `<id>/assets/<uuid>/<file>`, `<id>/pages/<id>/{metadata,source}.json`, `page_variants/a/{elements,settings,metadata,attachments,javascripts,keywords,styles}.json` (last three empty), `sub_pages/<id>/...`, `<id>/metadata.json` last. GNU tar, uid/gid 0, named `<page>.unbounce`. See `references/element-shapes.md` for metadata and settings.
3. Render from the emitted JSON (`scripts/preview.py page.unbounce outdir`), not from your spec. Rules for a faithful preview: geometry goes in a stylesheet BEFORE the page stylesheet (the page CSS must win, as in Unbounce); never put `display:` inline.
4. Auto-calibrate text: compare ink bounding boxes of each text element in design vs preview, store the difference per element and breakpoint in `cal.json`, add to offsets, repeat 2 passes. Ignore results where a neighbour element pollutes the region. Aim: every element within 2px.
5. Pass criteria: full-page height equal on both layouts, no horizontal scroll at 1920/1440/1280/355, header position `top:0` after scrolling, `scripts/verify.py` clean, side-by-side crops reviewed visually (each section, both layouts).
6. Look for what pixel tools miss: weights, per-breakpoint colours, mobile-only arrows, hidden duplicates showing on the wrong layout, mismatched design copy.

## 8. Delivery
Send the `.unbounce`, the desktop and mobile preview PNGs, and 3-8 lines: what is CSS-only (shows in preview/live, not editor canvas), what was recreated, design copy slips noticed (e.g. card text not matching its title), and what the user must set in Unbounce (redirect URL, conversion goal, integrations, alt text, any field types left generic).
Because import cannot be tested here, say so. If the builder says "Unable to load your page", the upload was fine and an element shape is wrong: bisect with variants (minus form, minus custom HTML, minus section) and ask which open.

## Known unknowns (ask for a reference export before using)
Multi-step form arrays, radio, checkbox, dropdown, paragraph-text and date form fields, image alt text key, mobile-specific background image override, button mobile scale, any `customClassnames` on boxes/images. Keep this list current; move items into `element-shapes.md` as soon as a reference proves a shape.

## Known Unbounce limits to tell the user
- Text alignment and colour are per element, not per breakpoint (class + media query is the workaround).
- Gradients, clip-path, backdrop blur, animations, pseudo-element icons and CSS backgrounds show in preview/live, not in the editor canvas.
- HTML pages created through the Unbounce API are not editable in the Classic Builder; `.unbounce` import is the editable route.

## Maintaining this skill
Add every new lesson to `references/lessons.md` with the date and what broke, and every new proven JSON shape to `references/element-shapes.md`. Bump the version in `CHANGELOG.md`.
