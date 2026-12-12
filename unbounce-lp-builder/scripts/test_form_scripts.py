#!/usr/bin/env python3
"""Logic tests for templates/form/js/*.js against a mock page that copies Unbounce's form DOM ids
(#ub-option-<field>-item-N, #step_N.active, #lp-pom-form-NN, #lp-pom-button-NN).
This proves the logic, NOT that it runs inside real Unbounce. Always test on the published page too.
usage: python3 test_form_scripts.py   (needs playwright + chromium)"""
import os, sys
from playwright.sync_api import sync_playwright
JS = os.path.join(os.path.dirname(__file__), '..', 'templates', 'form', 'js') + '/'
read = lambda n: open(JS + n).read()
ORIGIN = 'http://test.local'
def radio(f, i, v, label): return f'<div id="ub-option-{f}-item-{i}" class="option"><input type="radio" id="{f}_{v.lower()}" name="{f}" value="{v}"><label for="{f}_{v.lower()}">{label}</label></div>'
def check(f, i, v): return f'<div id="ub-option-{f}-item-{i}" class="option"><input type="checkbox" id="{f}_{v.lower()}" name="{f}" value="{v}"><label for="{f}_{v.lower()}">{v}</label></div>'
PAGE = '''<!doctype html><html><body><div id="lp-pom-form-41" class="lp-pom-form has-axis"><form onsubmit="return false">
<div id="step_0" class="active">
 %s%s %s%s %s%s%s %s
 <select id="how_many_hours_in_a_day_u_play_any_sport" name="how_many_hours_in_a_day_u_play_any_sport"><option value="">select hours</option><option value="1hours+">1hours+</option><option value="less">Less than 1</option></select>
 <select id="which_country_u_belong" name="which_country_u_belong"><option value="">Country</option><option value="india">India</option><option value="usa">USA</option></select>
</div>
<input id="phone_number" name="phone_number"><input id="please_enter_your_dob" name="dob">
<a id="lp-pom-button-20" href="#">Next</a><a id="lp-pom-button-42" href="#">Submit</a>
</form></div></body></html>''' % (
    radio('are_you_playing_any_outdoor_game', 0, 'Yes', 'Yes'), radio('are_you_playing_any_outdoor_game', 1, 'No', 'No'),
    radio('are_you_18', 0, 'Yes', 'Yes'), radio('are_you_18', 1, 'No', 'No'),
    check('tell_me_your_favorite_sports', 0, 'Football'), check('tell_me_your_favorite_sports', 1, 'Chess'), check('tell_me_your_favorite_sports', 2, 'Cricket'), '')
results = []
def ok(name, cond): results.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name)

with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context()
    ctx.route(ORIGIN + '/**', lambda r: r.fulfill(body=PAGE if r.request.url.endswith('/page') or '?' in r.request.url else '<h1>redirected</h1>', content_type='text/html'))
    def load(scripts, query=''):
        pg = ctx.new_page(); pg.goto(f'{ORIGIN}/page{query}')
        for s in scripts: pg.add_script_tag(content=s)
        return pg
    def answer(pg, game, adult, sports, hours, country):
        for sel, on in ((f'#are_you_playing_any_outdoor_game_{game}', game), (f'#are_you_18_{adult}', adult)): pg.check(sel, force=True)
        for s in sports: pg.check(f'#tell_me_your_favorite_sports_{s}', force=True)
        if hours: pg.select_option('#how_many_hours_in_a_day_u_play_any_sport', hours)
        if country: pg.select_option('#which_country_u_belong', country)
    q = read('qualify.js').replace("'https://example.com/not-eligible'", "'http://test.local/not-eligible'")
    # qualified -> stays
    pg = load([q]); answer(pg, 'yes', 'yes', ['football'], '1hours+', 'india'); pg.click('#lp-pom-button-20'); pg.wait_for_timeout(300)
    ok('qualify: eligible visitor stays on page', '/page' in pg.url)
    # wrong country -> redirect
    pg = load([q]); answer(pg, 'yes', 'yes', ['football'], '1hours+', 'usa'); pg.click('#lp-pom-button-20'); pg.wait_for_timeout(400)
    ok('qualify: wrong country is redirected', 'not-eligible' in pg.url)
    # indoor-only sport -> redirect
    pg = load([q]); answer(pg, 'yes', 'yes', ['chess'], '1hours+', 'india'); pg.click('#lp-pom-button-20'); pg.wait_for_timeout(400)
    ok('qualify: no outdoor sport selected is redirected', 'not-eligible' in pg.url)
    # unanswered strict vs skip
    pg = load([q]); pg.click('#lp-pom-button-20'); pg.wait_for_timeout(400)
    ok("qualify: unanswered + strict is redirected", 'not-eligible' in pg.url)
    pg = load([q.replace("onUnanswered: 'disqualify'", "onUnanswered: 'skip'")]); pg.click('#lp-pom-button-20'); pg.wait_for_timeout(300)
    ok("qualify: unanswered + skip lets native validation run", '/page' in pg.url)
    # phone
    ph = read('phone-format.js')
    pg = load([ph]); pg.type('#phone_number', '4524526958'); ok('phone: (XXX) XXX-XXXX mask', pg.input_value('#phone_number') == '(452) 452-6958')
    pg.click('#lp-pom-button-42'); ok('phone: digits only after submit click', pg.input_value('#phone_number') == '4524526958')
    pg = load([ph.replace('[3, 3, 4]', '[3, 4, 4]')]); pg.type('#phone_number', '45245266958'); ok('phone: custom groups (452) 4526-6958', pg.input_value('#phone_number') == '(452) 4526-6958')
    pg = load([ph]); pg.type('#phone_number', 'ab12-3'); ok('phone: letters ignored', pg.input_value('#phone_number') == '(123')
    # date
    pg = load([read('date-input.js')]); ok('date: field becomes type=date with max today', pg.get_attribute('#please_enter_your_dob', 'type') == 'date' and pg.get_attribute('#please_enter_your_dob', 'max'))
    # cookie
    ck = read('once-cookie.js').replace("redirectUrl: ''", "redirectUrl: 'http://test.local/thanks'")
    pg = load([ck]); pg.evaluate("document.querySelector('form').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}))")
    ok('cookie: set after submit', 'formSubmitted=true' in pg.evaluate('document.cookie'))
    pg2 = ctx.new_page(); pg2.goto(ORIGIN + '/page'); pg2.add_script_tag(content=ck); pg2.wait_for_timeout(300)
    ok('cookie: returning visitor is redirected', 'thanks' in pg2.url)
    pg3 = ctx.new_page(); pg3.goto(ORIGIN + '/page?is_test=true'); pg3.add_script_tag(content=ck); pg3.wait_for_timeout(300)
    ok('cookie: ?is_test=true bypasses the block', 'thanks' not in pg3.url)
    b.close()
bad = [n for n, c in results if not c]
print(f'\n{len(results) - len(bad)}/{len(results)} passed'); sys.exit(1 if bad else 0)
