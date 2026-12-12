/* qualify.js  -  multi-step qualification + disqualify redirect
 * WHERE: Unbounce > Script element, placement "body:after", wrapped in <script>...</script>. One script per file, do not merge.
 * EDIT ONLY THE CONFIG BLOCK. Field ids = the "Internal Field ID" of each form field (they also appear as
 * #container_<id>, #group_<id>, #ub-option-<id>-item-N in the DOM). Button ids come from the page (#lp-pom-button-NN).
 */
(function () {
  'use strict';

  var CONFIG = {
    nextButtons: ['#lp-pom-button-20'],            // the native multi-step "Next" button(s) (and the submit button if rules should also run on submit)
    disqualifyUrl: 'https://example.com/not-eligible',
    onUnanswered: 'disqualify',                    // 'disqualify' (strict) | 'skip' (let Unbounce native validation handle empty fields)
    matchMode: 'includes',                         // 'includes' (value+label contains text) | 'exact'
    rules: [
      // type 'choice' = radio / checkbox group,  type 'select' = dropdown
      // any: at least one answer must match   none: no answer may match   all: every listed text must be selected (checkbox)
      { field: 'are_you_playing_any_outdoor_game', type: 'choice', any: ['yes'] },
      { field: 'are_you_18',                        type: 'choice', any: ['yes'] },
      { field: 'tell_me_your_favorite_sports',      type: 'choice', any: ['football', 'baseball', 'rugby', 'hockey', 'cricket'] },
      { field: 'how_many_hours_in_a_day_u_play_any_sport', type: 'select', any: ['1hours+', '2hours or more'] },
      { field: 'which_country_u_belong',            type: 'select', any: ['india'] }
    ]
  };

  function norm(s) { return String(s || '').replace(/\s+/g, ' ').trim().toLowerCase(); }

  // selected radio/checkbox answers as "value label" strings
  function choiceAnswers(id) {
    var nodes = document.querySelectorAll('input[name="' + id + '"]:checked, input[id="' + id + '"]:checked, #' + id + ' input:checked');
    return Array.prototype.map.call(nodes, function (input) {
      var label = input.labels && input.labels[0];
      return norm(input.value + ' ' + (label ? label.textContent : ''));
    });
  }

  // selected dropdown answer as "value text" string, or null when nothing real is selected
  function selectAnswer(id) {
    var sel = document.querySelector('select[name="' + id + '"], select#' + id + ', #' + id + ' select');
    if (!sel) return null;
    var opt = sel.options[sel.selectedIndex];
    if (!opt || !opt.value) return null;
    return norm(opt.value + ' ' + opt.text);
  }

  function hit(answer, text) {
    text = norm(text);
    return CONFIG.matchMode === 'exact' ? answer === text : answer.indexOf(text) !== -1;
  }

  // returns 'ok' | 'fail' | 'unanswered'
  function check(rule) {
    var answers = rule.type === 'select' ? [selectAnswer(rule.field)].filter(Boolean) : choiceAnswers(rule.field);
    if (!answers.length) return 'unanswered';
    if (rule.any && !rule.any.some(function (t) { return answers.some(function (a) { return hit(a, t); }); })) return 'fail';
    if (rule.none && rule.none.some(function (t) { return answers.some(function (a) { return hit(a, t); }); })) return 'fail';
    if (rule.all && !rule.all.every(function (t) { return answers.some(function (a) { return hit(a, t); }); })) return 'fail';
    return 'ok';
  }

  document.addEventListener('click', function (event) {
    var matched = CONFIG.nextButtons.some(function (sel) { return event.target.closest(sel); });
    if (!matched) return;

    var results = CONFIG.rules.map(check);
    var failed = results.indexOf('fail') !== -1;
    var unanswered = results.indexOf('unanswered') !== -1;

    if (failed || (unanswered && CONFIG.onUnanswered === 'disqualify')) {
      event.preventDefault();
      event.stopImmediatePropagation();
      window.location.href = CONFIG.disqualifyUrl;
    }
  }, true); // capture phase: runs before Unbounce moves to the next step
})();
