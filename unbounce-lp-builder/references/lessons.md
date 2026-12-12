# Lessons learned (newest first). Add a line every time something breaks or is proven.

## Forms (Dec 2026, owner instructions)
- BREAK: forms were built with guessed field shapes and styled with CSS first. House method now in `references/forms.md`: read design structure, Form Container > Form Header > Form, native styling first, then custom, then CSS; native multi-step; scripts one per file.
- Owner's own scripts had hard-coded ids and another client's URL/cookie name, duplicate `getCookie`, `.disabled` on a link-button (does nothing), a captcha script that referenced a non-existent `#myForm`. Templates now use a CONFIG block and are logic-tested.
- Phone mask bug caught by test: adding `)` as soon as 3 digits are typed makes Backspace impossible; the bracket must only appear with the next digit.
- Mask pattern: the owner's example `(452) 4526-6958` is 3-4-4 while their script produced `(XXX) XXX-XXXX` (3-3-4); pattern is now configurable (`groups`).

## First production build (Dec 2026, law-firm landing page, 174 elements)
- BREAK: Unbounce accepted the upload but the builder said "Unable to load your page". Bisect proved the lead form was the culprit (page minus form opened; page with slider but without form opened; page with form but without slider did not). Cause was a guessed `paragraph-text`/`textarea` field shape and extra keys. Fix route: only reference-proven field types; ask for a reference with the new field type.
- BREAK (risk removed): extra keys not in the reference (mobile background override, `customClassnames` on boxes and images, image `alt`, button mobile `scale`, `solidColor.bgColor`). Removed everything not present in the reference.
- Text: pdf line `top` as text box top, line-height as measured, gave <=2px error without correction for 97% of elements. Headings were 700/800 weight (found by measuring widths), body Lato 400.
- Strut growth: put `font-size` on the `<p>/<h*>` tag as well as the span or lines with a fixed line-height grow taller than the line-height.
- Missing/odd assets: PDF image bboxes include clipping and transparent padding (badges, team photo). Detect true placement by template matching. A team photo box was mis-measured because the heading text was inside the detected region.
- Provided arrow SVG did not match the design in any orientation; lifted from the render at 4x instead.
- Mobile design is not a scaled desktop: form comes before hero text, headers differ, arrows removed, colours differ, line-heights differ. Plan per-breakpoint elements and CSS from the start.
- Design copy slips found (report to client, reproduce as designed): card titles with mismatched descriptions; heading duplicated on desktop only.
- Preview fidelity: inline `display:flex` on buttons defeated `visible:false`; geometry must come from a stylesheet placed before the page stylesheet.
- Calibration can chase measurement artefacts (regions polluted by neighbours); drop those entries.
- Stylesheet fallbacks: avatar, stars, arrows, call icon were embedded as data URIs in CSS, so they are not bundled as assets.
- Tooling: `unrar-cffi` for RAR, `playwright` for screenshots, `opencv` for matching, npm `@fontsource/*` for offline fonts in a sandbox without Google Fonts.
