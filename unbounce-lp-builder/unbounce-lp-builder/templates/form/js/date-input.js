/* date-input.js  -  turn text fields into native date pickers (DOB etc.)
 * WHERE: Unbounce > Script element, placement "body:after", wrapped in <script>. Do not merge with other scripts.
 */
(function () {
  'use strict';
  var CONFIG = {
    fieldIds: ['please_enter_your_dob'],   // Internal Field IDs
    maxToday: true                         // block future dates (good for date of birth)
  };
  function run() {
    CONFIG.fieldIds.forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      el.type = 'date';
      if (CONFIG.maxToday) el.max = new Date().toISOString().split('T')[0];
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
