/* phone-format.js  -  live phone mask, raw digits sent on submit
 * WHERE: Unbounce > Script element, placement "body:after", wrapped in <script>. Do not merge with other scripts.
 * groups [3,3,4] -> (452) 452-6958      groups [3,4,4] -> (452) 4526-6958
 */
(function () {
  'use strict';

  var CONFIG = {
    fieldId: 'phone_number',               // Internal Field ID of the phone field
    groups: [3, 3, 4],                     // digits per group
    formSelector: '.lp-pom-form',
    submitButtons: ['#lp-pom-button-42'],  // submit button id(s); the mask is removed on click and on submit
    keepPlus: true                         // keep a leading + when stripping (international numbers)
  };

  var MAX = CONFIG.groups.reduce(function (a, b) { return a + b; }, 0);

  function format(digits) {
    digits = digits.slice(0, MAX);
    var out = '', pos = 0;
    CONFIG.groups.forEach(function (size, i) {
      var part = digits.substr(pos, size);
      if (!part) return;
      // no closing bracket until the next digit arrives, so Backspace can always delete it
      out += i === 0 ? '(' + part : (i === 1 ? ') ' : '-') + part;
      pos += size;
    });
    return out;
  }
  function raw(value) { return value.replace(CONFIG.keepPlus ? /[^\d+]/g : /\D/g, ''); }
  function field() { return document.getElementById(CONFIG.fieldId); }

  // event delegation: still works if Unbounce re-renders the field
  document.addEventListener('input', function (e) {
    if (e.target && e.target.id === CONFIG.fieldId) e.target.value = format(e.target.value.replace(/\D/g, ''));
  });

  function strip() { var f = field(); if (f) f.value = raw(f.value); }

  document.addEventListener('click', function (e) {
    if (CONFIG.submitButtons.some(function (s) { return e.target.closest(s); })) strip();
  }, true);
  document.addEventListener('submit', function (e) {
    var form = document.querySelector(CONFIG.formSelector);
    if (form && form.contains(e.target)) strip();
  }, true);
})();
