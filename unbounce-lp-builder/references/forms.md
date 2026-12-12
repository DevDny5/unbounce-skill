# Forms in Unbounce Classic: the house method

Rules from the owner of this skill (they override anything guessed elsewhere). Order matters.

## 1. Read the form structure from the design FIRST
Before touching JSON or CSS, write a form inventory from the design (both breakpoints):
| Step | Field label | Internal ID | Type (text/email/phone/long text/radio/checkbox/dropdown/date) | Required | Columns desktop | Columns mobile |
Also note: step count, submit/next button label, consent text, thank-you behaviour, redirect URL, any qualification rules (which answers disqualify), cookie/once-only need, phone mask pattern, captcha.
Internal ID = Unbounce "Internal Field ID" (copied from the label: "What Happened?" -> `what_happened`). Every CSS and JS selector uses it, so freeze IDs before writing CSS/JS.

## 2. Build structure (always this order)
1. **Form Container box** (the card). Everything form-related is its child.
2. **Form Header box** inside the container (heading text inside it; ribbon/shape styling belongs to this box).
3. **Form element** dropped inside the Form Container box (not inside the header box). Submit/Next button is a child of the form.
Name them `Form Card`, `Form Header`, `Lead Form`.

## 3. Style order: native -> custom -> CSS
1. **Native styling first** (the form's own Style/Field/Label/Button tabs): label font/size/weight/colour, field height, background, border, radius, spacing, button colour/size/radius/font. Do it on desktop AND adjust on mobile (mobile has its own label font size and published layout).
2. **Custom styling next**: class on the form/button via `customClassnames` for things native cannot do.
3. **Custom CSS last**, only for what is still left (multi-column layouts, radio pills, per-step height). See `templates/form/css/`.
Never solve with CSS what a native setting already does.

## 4. Single-step form (contact us)
Fields + one submit button. Native styling is usually enough. Two-column rows (First/Last, Email/Phone) come from per-field left/top/width (native drag in the builder; in generated JSON via `publishedStyles`). Add phone mask / once-cookie only if asked.

## 5. Multi-step form
Use the NATIVE Unbounce multi-step form: add steps in the builder ("Step 1 of 3", "+ Step", "Delete step", up/down arrows; fields inside each step). Do not fake steps with hidden boxes.
Native markers in the DOM (verified): `#step_0`, `#step_1`, `#step_2` and the current one has class `active`; one shared Next/Submit button; options `#ub-option-<fieldId>-item-<N>`; containers `#container_<fieldId>`; groups `#group_<fieldId>`; inputs `.lp-pom-form-field .ub-input-item.single.form_elem_<fieldId>`; labels `#label_<fieldId>`.
Style natively first, then expect these problems and solve them with CSS (`templates/form/css/form-multistep-layout.css`):
- The form container height does not follow the step -> set `#BOX:has(#step_N.active){height:..!important}` per step and per breakpoint.
- The Next button must move per step -> `#FORM:has(#step_N.active) #NEXT{top:..!important}`.
- Mixed columns (step 1 in two columns, step 2 in one; first four fields in two columns, last two full width) -> explicit `top/left/width` per `#container_<id>` and option.
- Radios must look like buttons that FILL when selected (no round dot) -> `form-pill-options.css`.
Compute every number from the design, then re-measure in the preview (rule 7 of SKILL.md).

## 6. Conditions and behaviour with JS (after all styling is done)
One concern per file, never merged. Templates in `templates/form/js/` (all config at the top, no hard-coded page ids except the button ids you set):
| File | Purpose |
|---|---|
| `qualify.js` | answers -> qualified or redirect to a disqualify URL (capture-phase click on the Next button) |
| `once-cookie.js` | cookie on submit; returning visitors are redirected so the form cannot be submitted again; `?is_test=true` bypass |
| `phone-format.js` | live mask like (452) 452-6958 or (452) 4526-6958, raw digits sent on submit |
| `date-input.js` | text field -> native date picker |
| `recaptcha.js` | optional client-side reCAPTCHA lock (not server-verified) |
Each goes into its own Unbounce Script element (`lp-script`, placement `body:after`), wrapped in `<script>`. Ids: the generator knows every `lp-pom-*` id it created, so it must write them into the CONFIG blocks and into a `form-ids.txt` for the user. Test logic with `scripts/test_form_scripts.py`; tell the user it does not prove Unbounce itself, so the published page needs a manual run (eligible, ineligible, unanswered, double submit, phone, mobile).

## 7. CSS / JS file discipline
- Do not merge all scripts into one file. Do not merge all CSS into one file. Split by concern (pill options, multi-step layout, ...).
- Only a handful of lines of tweaks may share one `form-minor.css`.
- One-off rules use id selectors; repeated look uses a class once.

## 8. JSON shapes: what is proven and what is not
Proven (reference export): form with `single-line-text`, `email`, phone (single-line + `validationType`), `steps` array with one step, submit button as child of the form, `publishedStyles` for layout, native style keys `style.label.*`, `style.field.*`, `geometry.field.*`.
NOT proven (do not invent): additional steps (`steps` with 2+ entries), radio, checkbox, dropdown, paragraph/long text (`Long Text Field` in the builder has Field Height in Lines), date, required/consent checkbox, field-level options. A guessed shape made the builder fail with "Unable to load your page".
Protocol: ask the user for a reference `.unbounce` export containing ONE multi-step form with every field type needed (Radio, Checkbox, Dropdown, Long Text, Text, Email, Phone), then copy those shapes into `element-shapes.md`. Until then ship the form with proven field types only and the CSS/JS templates ready; tell the user which fields to add or retype natively in the builder, and give the exact Internal Field IDs to use so the CSS/JS selectors work.

## 9. Form checklist before delivery
- Inventory matches design, both breakpoints; IDs frozen.
- Structure: Form Card > Form Header + Lead Form > Submit.
- Native styling done on desktop and mobile; CSS only for the remainder.
- Each step height and Next button position checked (screenshot every step at 1440 and 355).
- Pills fill on select; keyboard focus visible.
- JS files separate, CONFIG filled with real ids/URLs, tests pass, user told to test on the published page.
- Confirmation `sub_page` and `has_form` correct; consent/required handled or flagged.
