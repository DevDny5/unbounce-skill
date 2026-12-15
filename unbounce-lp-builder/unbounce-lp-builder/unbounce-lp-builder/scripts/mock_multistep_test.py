"""Usage: python3 mock_multistep_test.py <out_dir from example_build_multistep.py>
Approximate the Unbounce multi-step form markup locally to test the scripts and step CSS.
Markup follows the ids/classes the team's working CSS targets (step_N.active, container_/label_/group_,
ub-option-<id>-item-N). The real Unbounce runtime is not available here."""
import json, glob, html, asyncio, re, sys, os
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'out')
from playwright.async_api import async_playwright

E = json.load(open(glob.glob(OUT + '/x/*/pages/*/page_variants/a/elements.json')[0]))
by = {e['id']: e for e in E}
form = by['lp-pom-form-17']; box = by['lp-pom-box-14']; F = form['content']
uid = {f['uuid']: f for f in F['fields']}

def geo(e, mob):
    g = dict(e['geometry'])
    if mob: g.update(e['breakpoints']['mobile']['geometry'])
    return g

def field_html(f):
    i = f['id']; lab = f'<label id="label_{i}" class="main lp-form-label" for="{i}">{html.escape(f["name"])}</label>'
    if f['lpType'] in ('radio-group', 'checkbox-group'):
        t = 'radio' if f['type'] == 'radio' else 'checkbox'
        nm = i if t == 'radio' else i + '[]'
        opts = ''.join(f'<div class="option" id="ub-option-{i}-item-{k}"><input type="{t}" id="{i}_{k}" name="{nm}" value="{html.escape(o["value"])}">'
                       f'<label for="{i}_{k}" class="opt-label">{html.escape(o["label"])}</label></div>' for k, o in enumerate(f['options']))
        body = f'<div class="ub-input-item" id="group_{i}">{opts}</div>'
    elif f['lpType'] == 'drop-down':
        body = (f'<div class="ub-input-item single form_elem_{i}"><select id="{i}" name="{i}">' +
                ''.join(f'<option value="{html.escape(o)}">{html.escape(o)}</option>' for o in f['selectOptions']) + '</select></div>')
    elif f['lpType'] == 'multi-line-text':
        body = f'<div class="ub-input-item single form_elem_{i}"><textarea id="{i}" name="{i}"></textarea></div>'
    else:
        body = f'<div class="ub-input-item single form_elem_{i}"><input type="text" id="{i}" name="{i}"></div>'
    return f'<div class="lp-pom-form-field" id="container_{i}">{lab}{body}</div>'

def page(mob):
    W = 320 if mob else 1240
    pub = form['breakpoints']['mobile']['publishedStyles'] if mob else form['publishedStyles']
    pcss = ''.join(f'{p["selector"]}{{position:absolute;top:{p["top"]}px;left:{p["left"]}px;width:{p["width"]}px;height:{p["height"]}px}}' for p in pub)
    def pos(e):
        g = geo(e, mob); return f'position:absolute;left:{g["offset"]["left"]}px;top:{g["offset"]["top"]}px;width:{g["size"]["width"]}px;height:{g["size"]["height"]}px;'
    steps = ''.join(f'<fieldset id="step_{k}" class="{"active" if k == 0 else ""}">' + ''.join(field_html(uid[u]) for u in s['fieldUUIDs']) + '</fieldset>'
                    for k, s in enumerate(F['steps']))
    def b(i):
        e = by[i]; up = e['style']['up']
        return (f'<button type="button" id="{i}" class="lp-element lp-pom-button" style="{pos(e)}background:#{up["backgroundColor"]};'
                f'{"" if up.get("opacity",100) else "background:transparent;"}color:#{up["color"]};border:0;border-radius:8px;font:{e["style"]["fontWeight"]} {e["style"]["fontSize"]}px Inter">'
                f'<span class="label">{e["content"]["label"]}</span></button>')
    t = by['lp-pom-text-15']; cap = by['lp-code-23']; pr = by['lp-pom-form-progress-22']
    sheets = ''.join(e['content']['html'] for e in E if e['type'] == 'lp-stylesheet')
    scripts = ''.join(e['content']['html'] for e in E if e['type'] == 'lp-script').replace(
        '<script src="https://js.hcaptcha.com/1/api.js" async defer></script>', '')
    tscale = geo(t, mob).get('scale', 1) if mob else 1
    return f"""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width={W}">
<style>body{{margin:0;font-family:Inter;background:#f2f4f7}} *{{box-sizing:border-box}} h2,p{{margin:0}} fieldset{{border:0;margin:0;padding:0;display:none}}
fieldset.active{{display:block}} .lp-form-label{{font:600 15px Inter;color:#1d2939;display:block}} .opt-label{{font:14px Inter;color:#1d2939}}
input[type=text],select,textarea{{width:100%;height:100%;border:1px solid #c9ced6;border-radius:8px;font:16px Inter;padding:0 10px;background:#fff}}
.option{{display:flex;align-items:flex-start;gap:6px}} .error input,.error select{{border-color:red}}
#lp-pom-box-14{{background:#fff;border:1px solid #e4e7ec;border-radius:12px}}
{pcss}</style>
<style>:root{{--scale:1}}</style></head><body>
<div id="lp-pom-block-11" style="position:relative;width:{W}px;margin:0 auto;height:{geo(by['lp-pom-block-11'], mob)['size']['height']}px">
 <div id="lp-pom-box-14" class="lp-pom-box" style="{pos(box)}">
  <div id="lp-pom-text-15" style="{pos(t)}transform:scale({tscale});transform-origin:left top">{t['content']['text']}</div>
  <div id="lp-pom-form-17" class="lp-pom-form" style="{pos(form)}">
   <div id="lp-pom-form-progress-22" style="{pos(pr)}background:#e9edf2;border-radius:9px"><div class="bar" style="height:100%;width:33%;background:#0b3b6f;border-radius:9px"></div></div>
   <form action="#" novalidate><div class="fields">{steps}</div>{b('lp-pom-button-19')}{b('lp-pom-button-20')}{b('lp-pom-button-21')}</form>
  </div>
  <div id="lp-code-23" style="{pos(cap)}">{cap['content']['html']}</div>
 </div>
</div>
{sheets}
<script>
// ---- tiny stand-in for the Unbounce runtime: step switching, required check, submit hooks
window.ub = window.ub || {{hooks: {{beforeFormSubmit: [], afterFormSubmit: []}}}};
</script>
{scripts}
<script>
(function(){{
  var steps = [].slice.call(document.querySelectorAll('fieldset')), cur = 0;
  var REQ = {json.dumps({f['id']: f['validations'].get('required', False) for f in F['fields']})};
  var prev = document.getElementById('lp-pom-button-19'), next = document.getElementById('lp-pom-button-20'), sub = document.getElementById('lp-pom-button-21');
  function show(){{ steps.forEach(function(s,i){{ s.classList.toggle('active', i===cur); }});
    prev.style.display = cur ? '' : 'none'; next.style.display = cur < steps.length-1 ? '' : 'none'; sub.style.display = cur === steps.length-1 ? '' : 'none';
    document.querySelector('.bar').style.width = ((cur+1)/steps.length*100)+'%'; }}
  function valid(){{ var ok = true;
    steps[cur].querySelectorAll('.lp-pom-form-field').forEach(function(c){{ var id = c.id.slice(10); if(!REQ[id]) return;
      var el = c.querySelector('select'); var v;
      if (el) v = el.selectedIndex > 0; else if (c.querySelector('input[type=radio],input[type=checkbox]')) v = !!c.querySelector('input:checked');
      else v = !!c.querySelector('input,textarea').value.trim();
      c.classList.toggle('error', !v); if(!v) ok = false; }});
    return ok; }}
  next.addEventListener('click', function(){{ if (valid()) {{ cur++; show(); }} }});
  prev.addEventListener('click', function(){{ cur--; show(); }});
  sub.addEventListener('click', function(){{ if (!valid()) return; window.__submitted = Object.fromEntries(new FormData(document.querySelector('form')));
    window.ub.hooks.afterFormSubmit.forEach(function(h){{ h(); }}); }});
  show();
}})();
</script></body></html>"""

open(OUT + '/desktop.html', 'w').write(page(False))
open(OUT + '/mobile.html', 'w').write(page(True))

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, w in (('desktop', 1440), ('mobile', 320)):
            ctx = await b.new_context(viewport={'width': w, 'height': 1100})
            pg = await ctx.new_page(); errs = []; reqs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await ctx.route('https://www.google.com/**', lambda r: (reqs.append(r.request.url), r.fulfill(body='DQ'))[1])
            await ctx.route('https://form.test/**', lambda r: r.fulfill(body=open(OUT + '/' + r.request.url.split('/')[-1]).read(), content_type='text/html'))
            url = f'https://form.test/{name}.html'
            async def fresh():
                await ctx.clear_cookies(); await pg.goto(url); await pg.wait_for_timeout(300)
            r = {}
            await fresh()
            for k in range(3):
                pass
            await pg.screenshot(path=f'{OUT}/{name}_s1.png', full_page=True)
            # 1. empty Next -> stays, no DQ
            await pg.click('#lp-pom-button-20'); r['empty_next_stays'] = await pg.evaluate("document.querySelector('#step_0').classList.contains('active')") and not reqs
            # 2. under 18 -> DQ
            await pg.click('label[for=over_18_1]'); await pg.click('#lp-pom-button-20'); await pg.wait_for_timeout(300)
            r['dq_on_no'] = bool(reqs) and pg.url.startswith('https://www.google.com'); reqs.clear()
            # 3. qualify step 1
            await fresh()
            await pg.click('label[for=outdoor_games_0]'); await pg.click('label[for=over_18_0]')
            await pg.click('label[for=favorite_sports_6]')   # chess only -> should DQ
            await pg.select_option('#hours_per_day', '2+ hours'); await pg.select_option('#country', 'India')
            await pg.click('#lp-pom-button-20'); await pg.wait_for_timeout(300)
            r['dq_chess_only'] = bool(reqs); reqs.clear()
            await fresh()
            await pg.click('label[for=outdoor_games_0]'); await pg.click('label[for=over_18_0]')
            await pg.click('label[for=favorite_sports_6]'); await pg.click('label[for=favorite_sports_0]')
            await pg.select_option('#hours_per_day', '2+ hours'); await pg.select_option('#country', 'India')
            r['pill_checked_bg'] = await pg.evaluate("getComputedStyle(document.querySelector('#ub-option-over_18-item-0')).backgroundColor")
            await pg.keyboard.press('Enter')
            await pg.click('#lp-pom-button-20'); await pg.wait_for_timeout(200)
            r['step2'] = await pg.evaluate("document.querySelector('#step_1').classList.contains('active')") and not reqs
            r['dob_type'] = await pg.evaluate("document.querySelector('#date_of_birth').type")
            await pg.screenshot(path=f'{OUT}/{name}_s2.png', full_page=True)
            await pg.click('label[for=gender_1]'); await pg.fill('#date_of_birth', '2015-05-05'); await pg.select_option('#education', 'Graduate')
            await pg.click('#lp-pom-button-20'); await pg.wait_for_timeout(300)
            r['dq_minor_dob'] = bool(reqs); reqs.clear()
            await pg.go_back(); await pg.wait_for_timeout(300)
            # redo to step 3 with adult DOB
            await fresh()
            for sel in ('outdoor_games_0', 'over_18_0', 'favorite_sports_0'): await pg.click(f'label[for={sel}]')
            await pg.select_option('#hours_per_day', '1+ hours'); await pg.select_option('#country', 'India')
            await pg.click('#lp-pom-button-20')
            await pg.click('label[for=gender_0]'); await pg.fill('#date_of_birth', '1990-01-31'); await pg.select_option('#education', 'Graduate')
            await pg.click('#lp-pom-button-20'); await pg.wait_for_timeout(200)
            r['step3'] = await pg.evaluate("document.querySelector('#step_2').classList.contains('active')") and not reqs
            await pg.fill('#first_name', 'Test'); await pg.fill('#last_name', 'User'); await pg.fill('#email', 'a@b.co')
            await pg.click('#phone_number'); await pg.keyboard.type('5551234567')
            r['phone_shown'] = await pg.input_value('#phone_number')
            await pg.click('label[for=tcpa_consent_0]')
            r['captcha_visible'] = await pg.is_visible('#lp-code-23')
            await pg.screenshot(path=f'{OUT}/{name}_s3.png', full_page=True)
            await pg.click('#lp-pom-button-21')
            r['blocked_without_captcha'] = await pg.evaluate("!window.__submitted && !document.querySelector('.captcha-error').hidden")
            await pg.evaluate("onCaptchaChecked('token')")
            await pg.click('#lp-pom-button-21')
            r['submitted_phone'] = await pg.evaluate("window.__submitted && window.__submitted.phone_number")
            r['cookie'] = [c['name'] for c in await ctx.cookies()]
            await pg.goto(url); await pg.wait_for_timeout(300)
            r['repeat_visit_form_hidden'] = await pg.evaluate("getComputedStyle(document.querySelector('#lp-pom-form-17')).display==='none' && !!document.querySelector('.form-already-sent')")
            r['scrollWidth'] = await pg.evaluate('document.documentElement.scrollWidth')
            r['errors'] = errs
            res[name] = r
            await ctx.close()
        await b.close()
    print(json.dumps(res, indent=1))
asyncio.run(main())
