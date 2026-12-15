# Multi-step forms (native Unbounce)

The team builds multi-step forms with Unbounce's **native** multi-step form (Form builder → "Step 1 of 3"), never with the old jQuery `UnbounceMultiStep` plugin. Worked example: `scripts/example_build_multistep.py`; JS test: `scripts/mock_multistep_test.py`; real export to copy shapes from: `multistep-skeleton/`.

## Inputs to collect
1. Questions per step, with field type and options (radio, checkbox, dropdown, text, date, textarea, TCPA).
2. Conditions per question and the DQ (disqualified) URL.
3. Confirmation: thank-you dialog or URL.
4. Cookie: days, and whether disqualified visitors also get a cookie.
5. Captcha: hCaptcha site key (the site's domain must be added to the key in hCaptcha).
6. TCPA text, exactly as the client gives it.

## Build order (same as the team)
1. **Native form first.** One form, fields in step order, `content.steps` lists each step's field `uuid`s. Style labels, fields, options and buttons in the native panel.
2. **Custom CSS** only for what the panel cannot do: per-step heights and button positions, option groups shown as buttons, two-column rows.
3. **Extra field behaviour by script**: date input, phone format.
4. **Conditions → cookies → phone format → captcha**, each in its own script.

## JSON (from the real export)
- Form `content`: `fields[]` (each with `uuid`), `steps: [{uuid, fieldUUIDs: [...]}, ...]`, `buttonId` (submit), `nextButtonId`, `previousButtonId`, `progressBarId`.
- Field types: radio `{type: "radio", lpType: "radio-group", options: [{value, label, checked}]}`; checkbox `{type: "checkbox", lpType: "checkbox-group", options}`; dropdown `{type: "text", lpType: "drop-down", selectOptions: [...], invalidOptions: [0]}`; text `single-line-text`; email `lpType: "email"`; phone `single-line-text` + `validationType` + `validations.phone`; textarea `multi-line-text` + `numberOfLines`.
- Form `geometry`: `buttonPlacement: "manual"`, `progressBarPlacement: "manual"`, `field.groupWidth` (option width %, 33.33 = 3 per row).
- Three `lp-pom-button` children of the form (Previous, Next, Submit) with `action.type: "form"` and `constraints.allowActions: ["form"]`; one `lp-pom-form-progress` child (`style.foreground.backgroundColor` = bar colour). Keep `visible` as in the export: Next visible, Previous and Submit `false` (the runtime shows them per step).
- `publishedStyles` (desktop) and `breakpoints.mobile.publishedStyles`: positions per field, **restarting at top 0 on every step**. Selectors: `#container_<id>`, `#label_<id>`, `.ub-input-item#group_<id>` (radio/checkbox), `#ub-option-<id>-item-<n>`, `.lp-pom-form-field .ub-input-item.single.form_elem_<id>` (text/dropdown/textarea). The editor regenerates these on save, so the layout must not depend on them.

## Runtime markup the CSS and JS rely on
- Steps: `#step_0`, `#step_1`, … ; the current one has class `active`.
- Radio/checkbox inputs: `name="<id>"` (checkbox may be `<id>[]`); dropdown: `select[name="<id>"]`.

## CSS: one stylesheet per job
- **Form Base Styles**: everything shared (option-button look, consent, date input, textarea `resize: none`, captcha visibility).
- **Form Step N Styles**: that step only, desktop + `@media (max-width: 600px)`:
  - box height: `#<box>:has(#step_N.active) { height: … !important; }`
  - button position: `#<form>:has(#step_N.active) #<button> { top: … !important; }` — never `#<button>:has(#step_N.active)` (the step is not inside the button).
  - **every field's full position**: `#container_<id> { top; left; width; height }` with `!important`, plus the same width on `#container_<id> .form_elem_<id>` / `#group_<id>` and `#label_<id>`. Do not rely on Unbounce's published positions: option buttons are taller than native options and fields below them overlap.
  - mobile repeats every value (it must undo desktop two-column positions).
  - mobile box height and button tops: `calc(<px> * var(--scale, 1))`; field positions inside the form: plain px.
- **Option groups as buttons**: `#group_<id> { display: flex; flex-wrap: wrap; gap }` and `[id^="ub-option-<id>-item-"] { position: relative !important; top/left: auto !important; flex: 1 0 calc((100% - gaps) / cols) }`. Columns per breakpoint in one rule each, not one rule per option. Selected: `:has(input:checked)`. Hide the input visually (`opacity: 0; position: absolute; 1px`), never `display: none` (keeps keyboard and screen-reader access); add a `:has(input:focus-visible)` outline.
- Group selectors with commas; never repeat a rule. Check for typos (`##id`, missing commas between selectors, missing `px`).

## Scripts: one per job, all `body:after`, in this order
1. **Form Settings** — `window.FORM_SETTINGS`: form, box, next and submit button ids, `dqUrl`, `thankYouUrl`, cookie names and days, `storeDqCookie`. The only place to change ids and URLs.
2. **Form Cookies** — sets the "submitted" cookie in `window.ub.hooks.afterFormSubmit` (runs after Unbounce records the lead). Returning visitor: redirect to `thankYouUrl` or hide the form and show a message. DQ cookie only when `storeDqCookie` is true. No `history.pushState` back-button traps.
3. **Form Conditions** — capture-phase click on the Next button; checks only fields on the active step; **skips unanswered fields so Unbounce shows "required"**; compares exact option values (case-insensitive), not `includes()` on label text. One rule per question: `{ field, pass: function (values) {...} }`. Blocks Enter in text fields (it would skip the checks). Calls `FormCookies.disqualified()` before redirecting.
4. **Form Phone Format** — formats `(XXX) XXX-XXXX` on input; strips to digits on a capture-phase click on Submit (before Unbounce validates). One strip only.
5. **Form Date Field** — changes the text field to `type="date"` on DOMContentLoaded; sets `max` (no future dates). Base CSS styles `input[type="date"]`, because the native field styles only cover text inputs.
6. **Form Captcha** — `<script src="https://js.hcaptcha.com/1/api.js" async defer></script>` as its own tag, then a capture-phase click on Submit that blocks until the hCaptcha callback fired; inline error text, no `alert()`. The widget `<div class="h-captcha" data-sitekey data-callback data-expired-callback>` is an `lp-code` in the form box, positioned for the last step and hidden on other steps with `#<box>:not(:has(#step_<last>.active)) #<code> { display: none }`. Client-side only: it slows bots but is not server verification.

Every selector in scripts is read from `FORM_SETTINGS` or built from field ids; no hard-coded `lp-pom-*` ids elsewhere. Scripts check that elements exist before using them.

## Verify
- `scripts/mock_multistep_test.py <out>`: mock markup with the same ids; checks empty Next stays, DQ per rule, step changes, date type, phone format and digits on submit, captcha block, cookie, repeat visit, no JS errors, no horizontal scroll. Look at the step screenshots it writes.
- Tell the user to check field positions on every step in Unbounce Preview (desktop and mobile), the captcha domain, and the cookie on the published page (Preview may not record a lead). In the editor the captcha shows over step 1.
