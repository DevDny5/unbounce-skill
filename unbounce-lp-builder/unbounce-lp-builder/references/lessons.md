# Lessons learned (newest first). Add a line every time something breaks or is proven.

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
