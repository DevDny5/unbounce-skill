# Dollars and You — Unbounce build conventions

Learned from the team's own exports (Crystal Lake, Justice and Healing). Follow these over anything generic.
Real JSON for every element type is in `element-templates.json`: copy shapes from there, never invent keys.

## Export file structure
```
<16-hex>/metadata.json                      {"schema_version":"1.0","page_type":"Page"}
<16-hex>/assets/<uuid>/<filename>           one folder per asset, file name = asset "name"
<16-hex>/pages/<16-hex>/metadata.json       {"name": "...", "champion_variant_id": "a"}
<16-hex>/pages/<16-hex>/source.json         {"source_uuid": "<uuid>"}
<16-hex>/pages/<16-hex>/page_variants/a/    elements.json settings.json metadata.json attachments.json
                                             javascripts.json keywords.json styles.json (last three empty)
                                             sub_pages/<16-hex>/...  (form confirmation page, only with a form)
```
Packed as a GNU tar named `<page-name>.unbounce`.

## Page width and coordinates
- **Read the content width from the design first. It is not always 1200.** Measure the header: left edge of the first item to right edge of the last (e.g. 120 → 1320 on a 1440 canvas = 1200).
- **Page width `P` = content width `C` + 40** (20px of space left and right). `C` 1200 → `P` 1240. Never set the page width to the bare content width.
- `P` goes in root `geometry.contentWidth`, section `size.width` and the sticky header Outer box.
- Desktop: `x - (design_width - P) / 2` (P 1240 on 1440 → `x - 100`). Content then runs from 20 to `P - 20`.
- Mobile: page 320, content wrapper 315, **2.5px each side**. Figma 355 canvas → `x - 17.5`.
- Children are offset relative to their parent box. Content stays inside the wrapper; full-width backgrounds are section backgrounds.

## Group content in boxes
- Every group sits inside its own box: header items, logo / badge / seal rows, title + accent line + intro, a text column, each card, each bullet item.
- No loose static logos or icons directly on a section. Name boxes by content (`Badges`, `Intro`), never `Section 1`.

## Mobile text size = native scale (not CSS)
- Shrink mobile text with `breakpoints.mobile.geometry.scale` (e.g. 0.71). Unbounce applies it as a transform from the top-left.
- Mobile `size.width` / `size.height` are PRE-scale: `visual / scale` (text-21 in Crystal Lake: width 437 at scale 0.71 = 310 visual).
- **No line-height or font-size CSS.** The span line-height scales with the font. Accept a few px difference from the design and re-space the elements below instead.
- Mobile colour or alignment changes that the panel cannot do → shared classes in the media query (`center`, `m-dark`), never per-element duplicates.
- For text that is left on desktop and centred on mobile, leave `text-align` OFF the `<p>` inline style so the `center` class can apply.

## Sticky header
- Header section stays as a normal block (its height = header height) — it acts as the spacer.
- Inside it: box **Outer** (page width, header background) → CSS `position:fixed; width:100%; z-index:9999`.
- Inside Outer: box **Inner** (content width at left 20 on desktop / 315 at left 2.5 on mobile) holding logo, rating, buttons → CSS `left:50%; transform:translateX(-50%)`.
- No `margin-top` hacks on the next section.

## Sliders (logo, testimonial)
- Copy the setup from the team's reference export (the one that runs): Custom HTML + one stylesheet element + one script element.
- Custom HTML element (`lp-code`, id `lp-code-N`) with the slide markup (`<div class="testimonial-slider"><div class="testimonial-item">…`).
- Stylesheet element (placement `body:after`): `slick.css` **and** `slick-theme.css` from jsDelivr (`slick-carousel@1.8.1`) + the slider's own CSS.
- Script element (placement `body:after`): jQuery 3.6.0 + `slick.min.js`, then `$(document).ready(function(){ $(...).slick({...}) })`.
- **Autoplay on** (`autoplay:true, autoplaySpeed:5000, pauseOnHover:true`) unless the user says otherwise.
- Slick will not slide when slideCount <= slidesToShow. For "3 visible, centre raised" with 3 slides use `slidesToShow:1, centerMode:true, centerPadding:'<(width - slide)/2>px'`.
- Override `.slick-list` padding with `padding-top` / `padding-bottom` only — the shorthand wipes `centerPadding`.
- Dots are positioned relative to the slider's own height (list padding + tallest slide), not the lp-code element height.
- Images inside lp-code need a URL: use a data URI for small images, or the asset's hosted URL after upload.
- A local preview is not proof. Ask the user to confirm the slider in Unbounce Preview after import.

## Buttons
- Set **font family, size and weight natively** for every button, desktop and mobile. Measure each button's size from the design one by one (header phone button included). Never change a button's font with CSS.
- **Hover: native only** (`style.hover` = `{"auto": false, "backgroundColor": …, "color": …}`). No CSS hover, transition, focus or card-lift effects unless the design shows them.
- Icons are the one thing the button panel cannot do: shared class `btn` for arrows (`.btn .label:after{content:url(...)}`), `.label:before` for a call icon. On mobile hide the label visually and keep the icon.
- CTA buttons scroll to the form: action `{"type":"url","url":"#lp-pom-box-<form card id>"}` + `scroll-margin-top` for the fixed header.

## Forms
- **Style with the native panel first** (at least 70% of the look): `style.label.font` and `color`; `style.field.backgroundColor`, `color`, `innerShadow`; `geometry.field.height`, `fontSize`, `cornerRadius`, `border` (style, width, color), `margin`; `geometry.label` (margin, alignment).
- CSS only for what the panel cannot do. Never repeat a native setting in CSS.
- **Textarea: always `resize:none`** (one rule in the global stylesheet).
- Two columns on desktop: `geometry.field.width: 50`; mobile `breakpoints.mobile.geometry.field.width: 100`.
- **A full-width field in a two-column form** (e.g. the textarea): Unbounce gives every field the form's column width, so set it wide with one CSS rule: `#<form id> #container_<field>, #<form id> .form_elem_<field>, #<form id> textarea {width:100%!important}`. It shows in Preview and live, not in the editor.
- **Required-field `*`**: Unbounce adds it to every required label. If the design has none, keep the fields required and remove the `*` with a small script (body:after) that trims a trailing `*` from each `.lp-form-label`. Shows in Preview and live only. Check the design's labels before building.
- `publishedStyles` (desktop) and `breakpoints.mobile.publishedStyles` give container/label/input positions per field.
- Default confirmation in the team's pages: `confirmAction: "modal"` (built-in thank-you dialog, uses the form_confirmation sub-page). Use `"url"` + `confirmURL` only when a thank-you URL is given.
- Mobile label font size: `breakpoints.mobile.style.label.font.size`.
- No checkbox field exists in any reference export yet → consent checkbox is injected by script, blocks submit until ticked, writes "Yes" into a hidden `consent` field. Replace with a native field once a reference export has one.
- Hidden tracking fields as needed: `utm_source, utm_medium, utm_campaign, utm_term, utm_content, gclid, fbclid`.

## Fonts
- Use Unbounce's built-in fonts: `fontFamily` on the element + `settings.webFontsInUse`. **No Google Fonts `<link>`** in a stylesheet.
- A design font Unbounce does not have → ask the user (they can add it in Unbounce).

## Full-width backgrounds
- Export at **1920px wide for desktop and 600px wide for mobile**, and set them as the **section background**, never as an image element.
- Mobile gets its own image in `breakpoints.mobile.style` (`background.image` + `newBackground.type: "image"`). Copy the shape from the reference export.
- Supplied file too small or not matching the design → ask before substituting.

## Overlapping CTA blocks
- Give the CTA its own section after the upper one (e.g. `CTA Banner`). Put the CTA box in it with a **negative top offset** so it overlaps the section above.
- The CTA artwork is the **box's background image** (native), not an image element inside the box.
- Mobile: set the section background to the CTA colour (or the 600px image) so the CTA is **full width**.
- Same pattern for a footer CTA.

## Bullet lists
- One box per item holding an SVG icon (image element) and the text elements. No CSS `:before` bullets.

## Stylesheets and scripts
- Placement `body:after` for both (as in the reference). One global stylesheet ordered: base → header → sections → components → `@media(max-width:600px)`.
- Group selectors or use classes; never repeat a rule per element.
- Icons in CSS as data-URI SVGs (escape `"` as `'` inside the SVG) or hosted asset URLs.

## Text HTML
- **Headings: line-height goes on a span inside the heading tag.** A line-height set only on the tag does not apply in Unbounce. Tag = `font-family` + `font-size`; span = `line-height`, family, weight, style, size, colour:

```html
<h1 style='font-family: "Source Sans 3"; font-size: 55px;'><span style='line-height: 66px; font-family: "Source Sans 3"; font-weight: 700; font-style: normal; font-size: 55px; color: rgb(242, 242, 242);'>Heading text</span></h1>
```

- Same pattern for h2 and h3. `text-align` stays on the tag.
- Paragraphs: `<p style="…"><span style="…">…</span></p>`; if a line-height does not show in the editor, move it to the span the same way.
- Put `font-family` and `font-size` on the block tag too, otherwise the default font sets the line box.
- Never set line-height or font-size in a stylesheet. Only exception: text inside a Custom HTML slider, which has no style panel.
- Headings use real `h1` (one per page), `h2` per section, `h3` for card titles.
