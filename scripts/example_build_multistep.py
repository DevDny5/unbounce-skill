"""Worked example: 3-step NATIVE Unbounce multi-step form (see references/multi-step-forms.md).

Usage: python3 example_build_multistep.py <out_dir>
Element shapes and the package skeleton come from references/multistep-skeleton/ (a real export of
the team's native multi-step test page). Change STEPS, PILLS, TWO_COL, RULES (in JS_CONDITIONS) and
FORM_SETTINGS for a real page; positions and per-step CSS are calculated from them.
"""
import json, uuid, os, shutil, glob, subprocess, copy, math, sys
from PIL import ImageFont

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'multistep-skeleton')
SRCV = glob.glob(SRC + '/pages/*/page_variants/a')[0]
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'out')
NAME = 'Multi Step Form Test'
FILE = 'multi_step_form_test.unbounce'

FORM, BOX, BLOCK = 'lp-pom-form-17', 'lp-pom-box-14', 'lp-pom-block-11'
PREV, NEXT, SUBMIT, PROG = 'lp-pom-button-19', 'lp-pom-button-20', 'lp-pom-button-21', 'lp-pom-form-progress-22'
TITLE, CAPTCHA = 'lp-pom-text-15', 'lp-code-23'
NAVY, NAVY_D, LINE, INK = '0b3b6f', '082c54', 'c9ced6', '1d2939'

# ------------------------------------------------------------------ fields
def radio(i, name, opts, req=True):
    return dict(name=name, id=i, type='radio', lpType='radio-group',
                options=[dict(value=o, label=o, checked=False) for o in opts], validations={'required': req})
def checks(i, name, opts, req=True):
    return dict(name=name, id=i, type='checkbox', lpType='checkbox-group',
                options=[dict(value=o, label=o, checked=False) for o in opts], validations={'required': req})
def drop(i, name, opts, req=True):
    return dict(name=name, id=i, type='text', lpType='drop-down', selectOptions=opts,
                invalidOptions=[0], validations={'required': req})
def text(i, name, req=True, **kw):
    f = dict(name=name, id=i, placeholder='', type='text', lpType='single-line-text',
             show={'phone': False, 'email': False}, validations={'required': req, 'custom': ''})
    f.update(kw); return f

TCPA = ('I agree to be contacted by phone, text or email about my enquiry, including by automated '
        'means. Consent is not a condition of purchase.')
STEPS = [
    [radio('outdoor_games', 'Do you play outdoor games?', ['Yes', 'No', 'Sometimes']),
     radio('over_18', 'Are you 18 or older?', ['Yes', 'No']),
     checks('favorite_sports', 'Your favorite sports', ['Football', 'Badminton', 'Table tennis', 'Baseball',
                                                        'Cricket', 'Hockey', 'Chess', 'Rugby']),
     drop('hours_per_day', 'Hours you play per day', ['Select hours', 'Less than 1 hour', '1 hour', '1+ hours', '2+ hours']),
     drop('country', 'Which country are you in?', ['Select country', 'India', 'Tunisia', 'Turkmenistan', 'Uganda', 'Zimbabwe'])],
    [radio('gender', 'Your gender', ['Male', 'Female', 'Prefer not to say']),
     text('date_of_birth', 'Date of birth'),
     drop('education', 'Education level', ['Select education', 'High school', 'Some college', 'Graduate', 'Post-graduate'])],
    [text('first_name', 'First name'), text('last_name', 'Last name'),
     dict(text('phone_number', 'Phone number'), validationType='north-american',
          show={'phone': True, 'email': False}, validations={'required': True, 'phone': True}),
     dict(name='Email', placeholder='', id='email', type='text', lpType='email', show={'phone': False, 'email': True},
          validations={'required': True, 'email': True}),
     dict(name='Tell us more', id='message', type='textarea', lpType='multi-line-text', heightUnits='lines',
          numberOfLines=4, pixelHeight=80, show={'phone': False, 'email': False},
          validations={'required': False, 'custom': ''}),
     checks('tcpa_consent', 'Consent', [TCPA])],
]
for s in STEPS:
    for f in s: f['uuid'] = str(uuid.uuid4())

# ------------------------------------------------------------------ layout
# native settings
FIELD_H, LABEL, MARGIN, OPT_H, OPT_GAP = 46, 21, 22, 18, 6
TEXTAREA_H = 108
# custom look (pills / chips): columns per breakpoint
PILL_H, PILL_GAP = 44, 10
PILLS = {'outdoor_games': (3, 3), 'over_18': (2, 2), 'favorite_sports': (4, 2), 'gender': (3, 2)}
TWO_COL = [('date_of_birth', 'education'), ('first_name', 'last_name')]      # desktop only
W = {'d': 420, 'm': 275}
_inter = glob.glob('/usr/share/fonts/**/Inter-Regular.*', recursive=True)
REG = ImageFont.truetype(_inter[0], 14) if _inter else ImageFont.load_default()   # used to estimate consent-text wrapping

def lines(txt, width):
    n, cur = 1, ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if REG.getlength(t) > width and cur: n += 1; cur = w
        else: cur = t
    return n
TCPA_H = {bp: lines(TCPA, W[bp] - 28) * 20 + 2 for bp in W}

def native_group(f, w):
    """What the editor lays out with the native settings."""
    if f['lpType'] in ('radio-group', 'checkbox-group'):
        rows = math.ceil(len(f['options']) / 3)
        hs = [OPT_H if f['id'] != 'tcpa_consent' else TCPA_H[w]] * rows
        return sum(hs) + OPT_GAP * rows, rows
    if f['lpType'] == 'multi-line-text': return TEXTAREA_H, 0
    return FIELD_H + 2, 0

def custom_group(f, bp):
    if f['id'] in PILLS:
        cols = PILLS[f['id']][0 if bp == 'd' else 1]
        rows = math.ceil(len(f['options']) / cols)
        return rows * PILL_H + (rows - 1) * PILL_GAP
    if f['id'] == 'tcpa_consent': return TCPA_H[bp]
    return native_group(f, bp)[0]

def published(bp):
    out = []
    for s in STEPS:
        top = 0
        for f in s:
            gh, _ = native_group(f, bp); w = W[bp]; h = LABEL + gh; i = f['id']
            out.append(dict(selector=f'#container_{i}', top=top, left=0, width=w, height=h))
            if f['lpType'] in ('radio-group', 'checkbox-group'):
                ow = round(w / 3, 2); oh = OPT_H if i != 'tcpa_consent' else TCPA_H[bp]
                for k in range(len(f['options'])):
                    out.append(dict(selector=f'#ub-option-{i}-item-{k}', top=(k // 3) * (oh + OPT_GAP),
                                    left=round((k % 3) * ow), width=round(ow), height=oh))
                out.append(dict(selector=f'.ub-input-item#group_{i}', top=LABEL, left=0, width=w, height=gh))
            else:
                out.append(dict(selector=f'.lp-pom-form-field .ub-input-item.single.form_elem_{i}', top=LABEL, left=0, width=w, height=gh))
            out.append(dict(selector=f'#label_{i}', top=0, left=0, width=w, height=17))
            top += h + MARGIN
    return out

# custom positions per step and breakpoint
def custom(bp):
    res = []
    for si, s in enumerate(STEPS):
        pos, top, skip = {}, 0, set()
        for f in s:
            i = f['id']
            if i in skip: continue
            h = LABEL + custom_group(f, bp)
            pair = next((p for p in TWO_COL if p[0] == i), None) if bp == 'd' else None
            if pair:
                half = (W[bp] - 12) / 2
                pos[pair[0]] = (top, 0, half, h); pos[pair[1]] = (top, half + 12, half, h); skip.add(pair[1])
            else:
                pos[i] = (top, 0, W[bp], h)
            top += h + MARGIN
        res.append((pos, top - MARGIN))
    return res
CUSTOM = {bp: custom(bp) for bp in W}

BTN_H = {'d': 52, 'm': 48}; BACK_H = 30
CAP_H = {'d': 96, 'm': 88}
def step_extent(bp, si):
    """Buttons and captcha under the fields; returns (dict of tops, bottom)."""
    end = CUSTOM[bp][si][1] + 28
    t = {}
    if si == 2:
        t['captcha'] = end - 8; end = t['captcha'] + CAP_H[bp] + 20
    t['main'] = end; end += BTN_H[bp]
    if si > 0:
        t['back'] = end + 8; end = t['back'] + BACK_H
    return t, end
EXT = {bp: [step_extent(bp, i) for i in range(3)] for bp in W}

FORM_TOP = {'d': 130, 'm': 108}; FORM_LEFT = {'d': 40, 'm': 20}
BOX_W = {'d': 500, 'm': 315}; BOX_PAD = {'d': 36, 'm': 28}
BOX_H = {bp: [FORM_TOP[bp] + EXT[bp][i][1] + BOX_PAD[bp] for i in range(3)] for bp in W}
SEC_PAD = {'d': 60, 'm': 40}
SEC_H = {bp: SEC_PAD[bp] * 2 + max(BOX_H[bp]) for bp in W}
FORM_H = {bp: max(e[1] for e in EXT[bp]) for bp in W}

# ------------------------------------------------------------------ elements
SRC_E = {e['id']: e for e in json.load(open(SRCV + '/elements.json'))}
def base(i): return copy.deepcopy(SRC_E[i])

root = base('lp-pom-root')
root['style']['background']['backgroundColor'] = 'f2f4f7'
root['style']['newBackground'] = {'type': 'solidColor', 'solidColor': {'bgColor': 'f2f4f7'}}
root.pop('mainPagePublishedUrl', None)

block = base(BLOCK); block['name'] = 'Form Section'
block['style'] = {'background': {'backgroundColor': 'f2f4f7', 'opacity': 100},
                  'newBackground': {'type': 'solidColor', 'solidColor': {'bgColor': 'f2f4f7'}}}
block['geometry']['size']['height'] = SEC_H['d']
block['breakpoints']['mobile']['geometry'] = {'visible': True, 'size': {'width': 320, 'height': SEC_H['m']}}

box = base(BOX); box['name'] = 'Form Box'
box['style']['border'] = {'style': 'solid', 'width': 1, 'color': 'e4e7ec'}
box['geometry']['cornerRadius'] = 12
box['geometry']['offset'] = {'left': (1240 - BOX_W['d']) / 2, 'top': SEC_PAD['d']}
box['geometry']['size'] = {'width': BOX_W['d'], 'height': BOX_H['d'][0]}
box['breakpoints']['mobile']['geometry'] = {'visible': True, 'size': {'width': 315, 'height': BOX_H['m'][0]},
                                            'offset': {'left': 2.5, 'top': SEC_PAD['m']}}

title = base(TITLE); title['name'] = 'Form Title'
title['content']['text'] = ('<h2 style="text-align: center; font-family: Inter; font-size: 30px;"><span style="line-height: 36px; '
                            'font-family: Inter; font-weight: 700; font-style: normal; font-size: 30px; color: #1d2939;">'
                            'Check If You Qualify</span></h2>')
title['geometry']['offset'] = {'left': 40, 'top': 36}; title['geometry']['size'] = {'width': 420, 'height': 36}
title['breakpoints']['mobile']['geometry'] = {'scale': 0.8, 'visible': True, 'offset': {'left': 20, 'top': 30},
                                              'size': {'width': 343.75, 'height': 36}}
title.pop('customClassnames', None)

form = base(FORM); form['name'] = 'Form'
fs = form['style']
fs['label'] = {'font': {'size': 15, 'family': 'Inter', 'weight': 600, 'style': 'normal', 'textStyles': {'strong': True}},
               'color': INK, 'centerAlign': False}
fs['cbxlabel'] = {'font': {'size': 14, 'family': 'Inter', 'weight': 400, 'style': 'normal', 'textStyles': {'em': False}}, 'color': INK}
fs['field'] = {'innerShadow': False, 'backgroundColor': 'fff', 'color': INK}
g = form['geometry']
g['offset'] = {'left': FORM_LEFT['d'], 'top': FORM_TOP['d']}; g['size'] = {'width': W['d'], 'height': FORM_H['d']}
g['field'].update(height=FIELD_H, width=100, groupWidth=33.333333333333336, margin={'bottom': MARGIN}, fontSize=16,
                  cornerRadius=8, border={'style': 'solid', 'width': 1, 'color': LINE})
c = form['content']
c.update(submitButtonText='Submit', confirmAction='modal', confirmMessage='Thank you!')
c['fields'] = [f for s in STEPS for f in s]
c['steps'] = [dict(uuid=str(uuid.uuid4()), fieldUUIDs=[f['uuid'] for f in s]) for s in STEPS]
c['confirmationPage'] = 'a-form_confirmation.html'
c['confirmationPageSize'] = {'desktop': {'height': 220, 'width': 512}, 'mobile': {'height': 220, 'width': 240}}
mb = form['breakpoints']['mobile']
mb['geometry'] = {'visible': True, 'offset': {'left': FORM_LEFT['m'], 'top': FORM_TOP['m']},
                  'size': {'width': W['m'], 'height': FORM_H['m']}, 'field': {'margin': {'bottom': MARGIN},
                  'border': {'color': LINE, 'style': 'solid', 'width': 1}}, 'progressBarPlacement': 'manual'}
mb['style'] = {'background': {'imageFixed': False}, 'field': {'innerShadow': False}}
mb['publishedStyles'] = published('m')
form['publishedStyles'] = published('d')

def btn(i, label, top_d, top_m, h, w_d, w_m, left_d, left_m, primary, visible):
    b = base(i); s = b['style']
    s.update(fontSize=18 if primary else 15, fontWeight=700 if primary else 600, fontFamily='Inter', fontStyle='normal')
    if primary:
        s['up'] = {'backgroundColor': NAVY, 'opacity': 100, 'color': 'ffffff', 'border': {'style': 'none'}, 'savedBackgroundColor': NAVY}
        s['hover'] = {'auto': False, 'backgroundColor': NAVY_D, 'opacity': 100, 'color': 'ffffff', 'border': {'style': 'none'}}
        s['active'] = dict(s['hover'])
        s['autoGradient'] = False
    else:
        for k in ('up', 'hover', 'active'):
            s[k] = {'backgroundColor': 'ffffff', 'opacity': 0, 'color': NAVY if k == 'up' else NAVY_D, 'border': {'style': 'none', 'width': 0, 'color': NAVY}}
            if k != 'up': s[k]['auto'] = False
    b['content']['label'] = label
    b['geometry'].update(offset={'left': left_d, 'top': top_d}, size={'width': w_d, 'height': h['d']},
                         cornerRadius=8, visible=visible)
    b['breakpoints']['mobile']['geometry'] = {'size': {'width': w_m, 'height': h['m']}, 'visible': visible,
                                              'offset': {'left': left_m, 'top': top_m}}
    return b

BH = {'d': BTN_H['d'], 'm': BTN_H['m']}; KH = {'d': BACK_H, 'm': BACK_H}
next_b = btn(NEXT, 'Next', EXT['d'][0][0]['main'], EXT['m'][0][0]['main'], BH, W['d'], W['m'], 0, 0, True, True)
next_b['name'] = 'Form Next Button'
sub_b = btn(SUBMIT, 'Submit', EXT['d'][2][0]['main'], EXT['m'][2][0]['main'], BH, W['d'], W['m'], 0, 0, True, False)
sub_b['name'] = 'Form Submit Button'
prev_b = btn(PREV, '← Back', EXT['d'][1][0]['back'], EXT['m'][1][0]['back'], KH, 120, 120, (W['d'] - 120) / 2, (W['m'] - 120) / 2, False, False)
prev_b['name'] = 'Form Previous Button'

prog = base(PROG); prog['name'] = 'Form Progress'
prog['style']['newBackground'] = {'type': 'solidColor', 'solidColor': {'bgColor': 'e9edf2'}}
prog['style']['border'] = {'width': 0, 'color': 'e9edf2', 'style': 'none'}
prog['style']['foreground'] = {'backgroundColor': NAVY}
prog['geometry']['offset'] = {'left': 0, 'top': -36}; prog['geometry']['size'] = {'width': W['d'], 'height': 8}
prog['breakpoints']['mobile']['geometry'] = {'visible': True, 'size': {'width': W['m'], 'height': 8}, 'offset': {'left': 0, 'top': -30}}

SITEKEY = '9dfcec58-da00-48b8-ac66-e788e926f872'
cap = {'name': 'Form Captcha', 'type': 'lp-code', 'id': CAPTCHA, 'containerId': BOX,
       'content': {'type': 'html', 'valid': True,
                   'html': (f'<div class="h-captcha" data-sitekey="{SITEKEY}" data-callback="onCaptchaChecked" '
                            'data-expired-callback="onCaptchaExpired"></div>\n'
                            '<p class="captcha-error" hidden>Please complete the captcha.</p>')},
       'geometry': {'position': 'absolute', 'offset': {'left': FORM_LEFT['d'] + (W['d'] - 303) / 2,
                    'top': FORM_TOP['d'] + EXT['d'][2][0]['captcha']}, 'size': {'width': 303, 'height': CAP_H['d']},
                    'visible': True, 'scale': 1, 'zIndex': 8},
       'breakpoints': {'mobile': {'geometry': {'visible': True, 'size': {'width': W['m'], 'height': CAP_H['m']},
                       'offset': {'left': FORM_LEFT['m'], 'top': FORM_TOP['m'] + EXT['m'][2][0]['captcha']}},
                       'style': {'background': {'imageFixed': False}}}},
       'style': {'background': {'backgroundColor': 'ffffff', 'opacity': 0}}}

# ------------------------------------------------------------------ CSS
def ids(prefix_fn, fields): return ',\n'.join(prefix_fn(f) for f in fields)
pill_ids = list(PILLS)
opt = lambda i: f'[id^="ub-option-{i}-item-"]'
grp = lambda i: f'#group_{i}'
cols_rule = lambda cols: f'flex: 1 0 calc((100% - {PILL_GAP * (cols - 1)}px) / {cols});'

css_base = f"""<style>
/* ===== Form: shared look (all steps) ===== */

/* Option groups shown as buttons: lay the options out with flex instead of fixed positions */
{ids(grp, pill_ids)} {{
  display: flex;
  flex-wrap: wrap;
  gap: {PILL_GAP}px;
  height: auto !important;
}}
{ids(opt, pill_ids)} {{
  position: relative !important;
  top: auto !important;
  left: auto !important;
  width: auto !important;
  height: {PILL_H}px !important;
  box-sizing: border-box;
  border: 1.5px solid #{LINE};
  border-radius: 999px;
  background: #fff;
  cursor: pointer;
  transition: background-color .2s, border-color .2s;
}}
{ids(lambda i: opt(i) + ' label', pill_ids)} {{
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  margin: 0;
  cursor: pointer;
  text-align: center;
}}
/* the real input stays in the page for keyboard and screen readers, just not visible */
{ids(lambda i: opt(i) + ' input', pill_ids)} {{
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  pointer-events: none;
}}
{ids(lambda i: opt(i) + ':hover', pill_ids)} {{ border-color: #{NAVY}; }}
{ids(lambda i: opt(i) + ':has(input:checked)', pill_ids)} {{ background: #{NAVY}; border-color: #{NAVY}; }}
{ids(lambda i: opt(i) + ':has(input:checked) label', pill_ids)} {{ color: #fff; font-weight: 600; }}
{ids(lambda i: opt(i) + ':has(input:focus-visible)', pill_ids)} {{ outline: 2px solid #{NAVY}; outline-offset: 2px; }}

/* columns per option group (desktop) */
{ids(opt, [i for i in PILLS if PILLS[i][0] == 3])} {{ {cols_rule(3)} }}
{ids(opt, [i for i in PILLS if PILLS[i][0] == 2])} {{ {cols_rule(2)} }}
{ids(opt, [i for i in PILLS if PILLS[i][0] == 4])} {{ {cols_rule(4)} }}

/* consent: let the long label wrap */
#ub-option-tcpa_consent-item-0 {{ height: auto !important; width: 100% !important; }}

#{FORM} textarea {{ resize: none; }}

/* date of birth becomes a date input by script; the native field styles only cover text inputs */
#{FORM} input[type="date"] {{
  width: 100%;
  height: 100%;
  box-sizing: border-box;
  padding: 0 10px;
  border: 1px solid #{LINE};
  border-radius: 8px;
  background: #fff;
  color: #{INK};
  font: inherit;
}}

/* captcha only on the last step */
#{BOX}:not(:has(#step_2.active)) #{CAPTCHA} {{ display: none; }}
#{CAPTCHA} .captcha-error {{ margin: 4px 0 0; color: #b42318; font-family: Inter, sans-serif; }}
#{SUBMIT}.is-locked {{ opacity: .6; }}

@media (max-width: 600px) {{
  {ids(opt, [i for i in PILLS if PILLS[i][1] == 3])} {{ {cols_rule(3)} }}
  {ids(opt, [i for i in PILLS if PILLS[i][1] == 2])} {{ {cols_rule(2)} }}
  #{CAPTCHA} .h-captcha {{ transform: scale(.9); transform-origin: left top; }}
}}
</style>"""

def step_css(si):
    out = [f'<style>\n/* ===== Form step {si + 1} ===== */\n']
    for bp in ('d', 'm'):
        pos, _ = CUSTOM[bp][si]
        nat = {p['selector'][len('#container_'):]: p for p in (published(bp)) if p['selector'].startswith('#container_')}
        nat_d = {p['selector'][len('#container_'):]: p for p in published('d') if p['selector'].startswith('#container_')}
        rules = []
        # box height for this step
        bh = BOX_H[bp][si]
        rules.append(f'#{BOX}:has(#step_{si}.active) {{ height: ' + (f'{bh}px' if bp == 'd' else f'calc({bh}px * var(--scale, 1))') + ' !important; }')
        # buttons for this step
        t, _ = EXT[bp][si]
        main = SUBMIT if si == 2 else NEXT
        v = lambda n: f'{n}px' if bp == 'd' else f'calc({n}px * var(--scale, 1))'
        rules.append(f'#{FORM}:has(#step_{si}.active) #{main} {{ top: {v(t["main"])} !important; }}')
        if 'back' in t: rules.append(f'#{FORM}:has(#step_{si}.active) #{PREV} {{ top: {v(t["back"])} !important; }}')
        # field positions that differ from the native layout
        # every field gets its full position: no reliance on Unbounce's own published positions
        for fid, (top, left, w, h) in pos.items():
            rules.append(f'#container_{fid} {{ top: {round(top)}px !important; left: {left:g}px !important; '
                         f'width: {w:g}px !important; height: {h}px !important; }}')
            inner = f'#group_{fid}' if fid in PILLS or fid == 'tcpa_consent' else f'.form_elem_{fid}'
            rules.append(f'#container_{fid} {inner}, #label_{fid} {{ width: {w:g}px !important; }}')
        body = '\n'.join(rules)
        out.append(body + '\n' if bp == 'd' else '\n@media (max-width: 600px) {\n  ' + body.replace('\n', '\n  ') + '\n}\n')
    out.append('</style>')
    return ''.join(out)

# ------------------------------------------------------------------ scripts
JS_SETTINGS = f"""<script>
/* ===== Form settings: the only place to change ids, URLs and cookie options ===== */
window.FORM_SETTINGS = {{
  form: '#{FORM}',
  box: '#{BOX}',
  nextButton: '#{NEXT}',
  submitButton: '#{SUBMIT}',
  dqUrl: 'https://www.google.com/',        // disqualified visitors go here (replace with the DQ page)
  thankYouUrl: '',                          // returning visitors who already submitted: '' shows a message instead
  cookieDays: 30,
  submittedCookie: 'ub_form_submitted',
  dqCookie: 'ub_form_dq',
  storeDqCookie: false                      // true: a disqualified visitor is sent to dqUrl on every later visit
}};
</script>"""

JS_CONDITIONS = r"""<script>
/* ===== Form conditions: checked when Next is clicked ===== */
(function () {
  var S = window.FORM_SETTINGS;

  // One rule per question. "pass" gets the selected values (exact option values) and returns true to continue.
  var RULES = [
    { field: 'outdoor_games',   pass: function (v) { return has(v, ['Yes']); } },
    { field: 'over_18',         pass: function (v) { return has(v, ['Yes']); } },
    { field: 'favorite_sports', pass: function (v) { return has(v, ['Football', 'Baseball', 'Rugby', 'Hockey', 'Cricket']); } },
    { field: 'hours_per_day',   pass: function (v) { return has(v, ['1+ hours', '2+ hours']); } },
    { field: 'country',         pass: function (v) { return has(v, ['India']); } },
    { field: 'date_of_birth',   pass: function (v) { return age(v[0]) >= 18; } }
  ];

  function norm(s) { return String(s).trim().toLowerCase(); }
  function has(values, allowed) {
    var ok = allowed.map(norm);
    return values.some(function (x) { return ok.indexOf(norm(x)) > -1; });
  }
  function age(iso) {
    var b = new Date(iso + 'T00:00:00'), n = new Date();
    if (isNaN(b)) return 0;
    var a = n.getFullYear() - b.getFullYear();
    if (n < new Date(n.getFullYear(), b.getMonth(), b.getDate())) a--;
    return a;
  }

  // Selected values of any field type; empty when unanswered.
  function values(form, id) {
    var sel = form.querySelector('select[name="' + id + '"]');
    if (sel) return sel.selectedIndex > 0 ? [sel.value] : [];
    var picked = form.querySelectorAll('input[name="' + id + '"]:checked, input[name="' + id + '[]"]:checked');
    if (picked.length) return Array.prototype.map.call(picked, function (i) { return i.value; });
    var input = form.querySelector('input[name="' + id + '"]:not([type="radio"]):not([type="checkbox"])');
    return input && input.value.trim() ? [input.value.trim()] : [];
  }

  // Only the questions on the step the visitor is looking at.
  function onActiveStep(form, id) {
    var c = form.querySelector('#container_' + id);
    var step = c && c.closest('[id^="step_"]');
    return step ? step.classList.contains('active') : !!(c && c.getClientRects().length);
  }

  document.addEventListener('click', function (e) {
    if (!e.target.closest(S.nextButton)) return;
    var form = document.querySelector(S.form);
    var failed = RULES.some(function (r) {
      if (!onActiveStep(form, r.field)) return false;
      var v = values(form, r.field);
      return v.length > 0 && !r.pass(v);      // unanswered: let Unbounce show "required"
    });
    if (!failed) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (window.FormCookies) window.FormCookies.disqualified();
    window.location.href = S.dqUrl;
  }, true);

  // Enter in a text field would skip the checks above: block it (textarea keeps new lines).
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.closest(S.form) && e.target.tagName !== 'TEXTAREA') e.preventDefault();
  }, true);
})();
</script>"""

JS_COOKIES = r"""<script>
/* ===== Form cookies: stop repeat submissions ===== */
(function () {
  var S = window.FORM_SETTINGS;

  function set(name, days) {
    document.cookie = name + '=1; max-age=' + days * 86400 + '; path=/; SameSite=Lax';
  }
  function get(name) {
    return document.cookie.split('; ').some(function (c) { return c.indexOf(name + '=') === 0; });
  }

  window.FormCookies = {
    disqualified: function () { if (S.storeDqCookie) set(S.dqCookie, S.cookieDays); }
  };

  // Returning visitors
  if (S.storeDqCookie && get(S.dqCookie)) { window.location.replace(S.dqUrl); return; }
  if (get(S.submittedCookie)) {
    if (S.thankYouUrl) { window.location.replace(S.thankYouUrl); return; }
    document.addEventListener('DOMContentLoaded', function () {
      var form = document.querySelector(S.form);
      if (!form) return;
      form.style.display = 'none';
      var note = document.createElement('p');
      note.className = 'form-already-sent';
      note.textContent = 'Thanks, we already have your details. Our team will be in touch.';
      note.style.cssText = 'position:absolute;left:0;right:0;top:140px;padding:0 32px;text-align:center;font-family:Inter,sans-serif;color:#1d2939;';
      form.parentNode.appendChild(note);
    });
  }

  // Saved only after Unbounce has recorded the lead
  window.ub = window.ub || {};
  window.ub.hooks = window.ub.hooks || {};
  window.ub.hooks.afterFormSubmit = window.ub.hooks.afterFormSubmit || [];
  window.ub.hooks.afterFormSubmit.push(function () { set(S.submittedCookie, S.cookieDays); });
})();
</script>"""

JS_PHONE = r"""<script>
/* ===== Phone number: shows (XXX) XXX-XXXX while typing, sends digits only ===== */
(function () {
  var S = window.FORM_SETTINGS;
  function field() { return document.querySelector(S.form + ' input[name="phone_number"]'); }
  function digits(v) { return v.replace(/\D/g, '').slice(0, 10); }
  function format(v) {
    var d = digits(v);
    if (!d) return '';
    if (d.length < 4) return '(' + d;
    if (d.length < 7) return '(' + d.slice(0, 3) + ') ' + d.slice(3);
    return '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + '-' + d.slice(6);
  }
  document.addEventListener('input', function (e) {
    if (e.target === field()) e.target.value = format(e.target.value);
  });
  // before Unbounce validates the number
  document.addEventListener('click', function (e) {
    var f = field();
    if (f && e.target.closest(S.submitButton)) f.value = digits(f.value);
  }, true);
})();
</script>"""

JS_DATE = r"""<script>
/* ===== Date of birth: native date picker on a text field ===== */
document.addEventListener('DOMContentLoaded', function () {
  var dob = document.querySelector(window.FORM_SETTINGS.form + ' input[name="date_of_birth"]');
  if (!dob) return;
  dob.type = 'date';
  dob.max = new Date().toISOString().slice(0, 10);   // no future dates
  dob.min = '1900-01-01';
});
</script>"""

JS_CAPTCHA = r"""<script src="https://js.hcaptcha.com/1/api.js" async defer></script>
<script>
/* ===== hCaptcha: Submit works only after the captcha is solved ===== */
(function () {
  var S = window.FORM_SETTINGS;
  var solved = false;
  function button() { return document.querySelector(S.submitButton); }
  function error(show) {
    var p = document.querySelector('.captcha-error');
    if (p) p.hidden = !show;
  }
  function lock(on) {
    var b = button();
    if (b) b.classList.toggle('is-locked', on);
  }
  window.onCaptchaChecked = function () { solved = true; lock(false); error(false); };
  window.onCaptchaExpired = function () { solved = false; lock(true); };
  document.addEventListener('DOMContentLoaded', function () { lock(true); });

  document.addEventListener('click', function (e) {
    if (!e.target.closest(S.submitButton) || solved) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    error(true);
  }, true);
})();
</script>"""

def sheet(i, name, html, kind):
    return {'name': name, 'containerId': None, 'placement': 'body:after', 'breakpoints': {}, 'id': i, 'type': kind,
            'content': {'html': html, 'valid': True}}

n = 24
extra = []
for name, html, kind in [('Form Base Styles', css_base, 'lp-stylesheet'),
                         ('Form Step 1 Styles', step_css(0), 'lp-stylesheet'),
                         ('Form Step 2 Styles', step_css(1), 'lp-stylesheet'),
                         ('Form Step 3 Styles', step_css(2), 'lp-stylesheet'),
                         ('Form Settings', JS_SETTINGS, 'lp-script'),
                         ('Form Cookies', JS_COOKIES, 'lp-script'),
                         ('Form Conditions', JS_CONDITIONS, 'lp-script'),
                         ('Form Phone Format', JS_PHONE, 'lp-script'),
                         ('Form Date Field', JS_DATE, 'lp-script'),
                         ('Form Captcha', JS_CAPTCHA, 'lp-script')]:
    pre = 'lp-stylesheet' if kind == 'lp-stylesheet' else 'lp-script'
    extra.append(sheet(f'{pre}-{n}', name, html, kind)); n += 1

# copy the content shape the export uses for scripts/stylesheets
for e in SRC_E.values():
    if e['type'] in ('lp-script', 'lp-stylesheet'):
        for x in extra:
            if x['type'] == e['type']:
                x['content'] = dict(e['content'], html=x['content']['html'])

ELS = [root, block, box, title, form, prev_b, next_b, sub_b, prog, cap] + extra

# ------------------------------------------------------------------ package
shutil.rmtree(OUT, ignore_errors=True)
pkg_id, page_id = uuid.uuid4().hex[:16], uuid.uuid4().hex[:16]
dst = f'{OUT}/x/{pkg_id}'
shutil.copytree(SRC, dst)
os.rename(glob.glob(dst + '/pages/*')[0], f'{dst}/pages/{page_id}')
pv = f'{dst}/pages/{page_id}/page_variants/a'
json.dump(ELS, open(pv + '/elements.json', 'w'))
meta = json.load(open(pv + '/metadata.json'))
meta.update(name=NAME, last_element_id=n, has_form=True); meta.pop('template_id', None)
json.dump(meta, open(pv + '/metadata.json', 'w'))
st = json.load(open(pv + '/settings.json'))
st['webFontsInUse'] = {'Inter': ['regular', '600', '700']}
st['activeGoals'] = [{'type': 'form', 'url': '/fs', 'sortOrder': 1}]
json.dump(st, open(pv + '/settings.json', 'w'))
json.dump({'name': NAME, 'champion_variant_id': 'a'}, open(f'{dst}/pages/{page_id}/metadata.json', 'w'))
json.dump({'source_uuid': str(uuid.uuid4())}, open(f'{dst}/pages/{page_id}/source.json', 'w'))
# thank-you dialog
sp = glob.glob(pv + '/sub_pages/*')[0]
os.rename(sp, pv + '/sub_pages/' + uuid.uuid4().hex[:16]); sp = glob.glob(pv + '/sub_pages/*')[0]
spm = json.load(open(sp + '/metadata.json')); spm['path_name'] = 'a-form_confirmation.html'
json.dump(spm, open(sp + '/metadata.json', 'w'))
se = json.load(open(sp + '/page_variants/a/elements.json'))
for e in se:
    e.pop('mainPagePublishedUrl', None)
    if e['type'] == 'lp-pom-text':
        e['content']['text'] = ('<h2 style="text-align: center; font-family: Inter; font-size: 28px;"><span style="line-height: 34px; '
                                'font-family: Inter; font-weight: 700; font-style: normal; font-size: 28px; color: #1d2939;">Thank You!</span></h2>'
                                '<p style="text-align: center; font-family: Inter; font-size: 16px;"><span style="line-height: 24px; font-family: Inter; '
                                'font-size: 16px; color: #475467;">We have your details. Our team will contact you shortly.</span></p>')
json.dump(se, open(sp + '/page_variants/a/elements.json', 'w'))
subprocess.run(['tar', '--format=gnu', '-cf', f'{OUT}/{FILE}', '-C', f'{OUT}/x', pkg_id], check=True)
print('ok', FILE, 'elements', len(ELS), 'section', SEC_H, 'box', BOX_H, 'tcpa', TCPA_H)
