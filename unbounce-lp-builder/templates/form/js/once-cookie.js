/* once-cookie.js  -  stop the same visitor submitting the form again (cookie set on submit, checked on load)
 * WHERE: Unbounce > Script element, placement "body:after", wrapped in <script>. Do not merge with other scripts.
 * Test bypass: open the page with ?is_test=true
 */
(function () {
  'use strict';

  var CONFIG = {
    formSelector: '.lp-pom-form',          // the Unbounce form container (class lp-pom-form); change to '#lp-pom-form-NN' if the page has several forms
    cookieName: 'formSubmitted',           // use a unique name per page/campaign
    days: 1,                               // how long the visitor is blocked
    redirectUrl: '',                       // where blocked visitors go. Empty = use the form confirmation URL (window.ub.form.url) when it exists
    testParam: 'is_test'                   // ?is_test=true disables the block
  };

  function setCookie(name, value, days) {
    var d = new Date(); d.setTime(d.getTime() + days * 24 * 60 * 60 * 1000);
    document.cookie = name + '=' + encodeURIComponent(value) + ';expires=' + d.toUTCString() + ';path=/;SameSite=Lax';
  }
  function getCookie(name) {
    var parts = document.cookie.split(';');
    for (var i = 0; i < parts.length; i++) {
      var c = parts[i].trim();
      if (c.indexOf(name + '=') === 0) return decodeURIComponent(c.substring(name.length + 1));
    }
    return '';
  }

  var isTest = new URLSearchParams(window.location.search).get(CONFIG.testParam) === 'true';
  var target = CONFIG.redirectUrl || (window.ub && window.ub.form && window.ub.form.url) || '';

  // 1) already submitted -> send away (unless test mode or no target known)
  if (getCookie(CONFIG.cookieName) && !isTest && target) {
    window.location.replace(target);
    return;
  }

  // 2) remember the submission (submit events bubble up from the inner <form>)
  function bind() {
    var form = document.querySelector(CONFIG.formSelector);
    if (form) form.addEventListener('submit', function () { setCookie(CONFIG.cookieName, 'true', CONFIG.days); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind); else bind();
})();
