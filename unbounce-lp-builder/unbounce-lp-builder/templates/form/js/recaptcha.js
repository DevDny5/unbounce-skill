/* recaptcha.js  -  keep the submit button locked until Google reCAPTCHA v2 is ticked   (OPTIONAL)
 * WHERE: 1) add a Custom HTML element with:
 *           <div class="g-recaptcha" data-sitekey="YOUR_SITE_KEY" data-callback="onRecaptchaChecked" data-expired-callback="onRecaptchaExpired"></div>
 *        2) add this file in a Script element (body:after, wrapped in <script>), and load Google's script in another Script element:
 *           <script src="https://www.google.com/recaptcha/api.js" async defer></script>
 * NOTE: this is a client-side gate only. Unbounce cannot verify the token server-side, so bots that skip JS are not stopped.
 * The Unbounce button is a link, not a <button>, so .disabled does nothing: we use a CSS class + a click blocker.
 */
(function () {
  'use strict';
  var CONFIG = { submitButtons: ['#lp-pom-button-42'], lockedClass: 'is-locked', message: 'Please tick the reCAPTCHA box first.' };
  var solved = false;

  function buttons() { return CONFIG.submitButtons.map(function (s) { return document.querySelector(s); }).filter(Boolean); }
  function paint() { buttons().forEach(function (b) { b.classList.toggle(CONFIG.lockedClass, !solved); b.setAttribute('aria-disabled', String(!solved)); }); }

  window.onRecaptchaChecked = function (token) { solved = !!token; paint(); };
  window.onRecaptchaExpired = function () { solved = false; paint(); };

  document.addEventListener('click', function (e) {
    if (solved) return;
    if (CONFIG.submitButtons.some(function (s) { return e.target.closest(s); })) {
      e.preventDefault(); e.stopImmediatePropagation(); window.alert(CONFIG.message);
    }
  }, true);

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', paint); else paint();
  /* add once to the stylesheet:  .is-locked{opacity:.5;pointer-events:none}  (pointer-events none also blocks the alert; remove it if you want the message) */
})();
