# OLDER BUILD, kept for its helpers. Where it differs from SKILL.md / conventions.md, those rules win.
# Page width = content + 40, and heading line-height goes on a span inside the tag (see references/conventions.md).
# WORKED EXAMPLE (Oakland / Venardi Zurada page). Copy the helpers (block, box, text, image, button, form, lp-code,
# stylesheet, script) and the packaging code; replace the CONTENT section and the ROOT/AS/OUT paths for a new page.
# Mobile text uses native scale; header uses Outer/Inner boxes; slider uses lp-code + Slick - see references/conventions.md.
"""Venardi Zurada (Oakland) landing page -> Unbounce Classic .unbounce archive.

All D/M coordinates are design-page coordinates taken from the Figma PDF exports
(desktop 1440 wide, mobile 355 wide). Text positions use the PDF glyph top; the
builder converts them to CSS box tops with real font metrics, and fits each
multi-line text box so it wraps on exactly the design's words.
"""
import json, os, re, shutil, tarfile, uuid, random, subprocess, urllib.parse
from collections import OrderedDict
from PIL import Image

random.seed(42)
ROOT = '/home/claude/oak'
AS = ROOT + '/assets/'
OUT = ROOT + '/out'
TS = 1797100000
TEMPLATE_SETTINGS = '/home/claude/ub_extract/2e5611949b73e29f/pages/d709a105296bfd4f/page_variants/b/settings.json'
REF_SUB = '/home/claude/ub_extract/2e5611949b73e29f/pages/d709a105296bfd4f/page_variants/b/sub_pages'

NAVY, RED, GOLD, GOLD_D, BODY, LBLUE, PINK, PINKC, FRED, YEL, GREY, LABEL = (
    '174978', '991c28', 'b7a177', 'a08b62', '555555', 'f2f8fd', 'fdf2f3', 'fceeef', 'a51e2b', 'e9bc64', 'a9a9a9', '9c9c9c')
PHONE_TXT, PHONE_TEL = '(833) 893-6763', '8338936763'
LATO, RHD, POP = 'Lato', 'Red Hat Display', 'Poppins'
METRICS = {LATO: 1.200, RHD: 1.323, POP: 1.400}   # (ascent+descent)/em from the font files

# ------------------------------------------------------------------ asset registry
ASSETS = OrderedDict()

def asset(key, fname):
    if key in ASSETS: return ASSETS[key]
    src = AS + fname
    u = str(uuid.UUID(int=random.getrandbits(128), version=4))
    ext = fname.rsplit('.', 1)[1].lower()
    ctype = {'png': 'image/png', 'jpg': 'image/jpeg', 'svg': 'image/svg+xml'}[ext]
    if ext == 'svg':
        t = open(src).read()
        w = float(re.search(r'width="([\d.]+)"', t).group(1)); h = float(re.search(r'height="([\d.]+)"', t).group(1))
    else:
        w, h = Image.open(src).size
    stem = fname.rsplit('.', 1)[0]
    ASSETS[key] = {'src': src, 'fname': fname, 'id': random.randint(280000000, 289999999),
                   'asset': {'uuid': u, 'unique_url': f'/assets/{u}/{u[:8]}-{fname}',
                             'content_url': f'/assets/{u}/{stem}.original.{ext}?{TS}', 'content_content_type': ctype,
                             'name': fname, 'size': {'width': int(round(w)), 'height': int(round(h))}, 'sizeVerified': True}}
    return ASSETS[key]

def bg_image_json(key):
    A = ASSETS[key]; a = A['asset']; u = a['uuid']; stem, ext = A['fname'].rsplit('.', 1)
    return {'id': A['id'], 'uuid': u, 'name': A['fname'], 'content_file_name': A['fname'],
            'content_file_size': os.path.getsize(A['src']), 'content_updated_at': '2026-12-10 10:00:00 UTC',
            'content_content_type': a['content_content_type'], 'content_url': a['content_url'],
            'content_url_small': f'/assets/{u}/{stem}.small.{ext}?{TS}', 'unique_url': a['unique_url'], 'size': a['size']}

# ------------------------------------------------------------------ element plumbing
ELS, SEC = [], {}
CNT = [0]; Z = [10]
DCSS, MCSS = OrderedDict(), OrderedDict()     # declaration -> [ids]   (grouped selectors, written once)
RAW_D, RAW_M = [], []
NOSHADOW = {'enabledTypes': ['none'], 'opacity': 25, 'color': '000000', 'offset': {'left': 0, 'top': 4}, 'blurRadius': 4}

def nid(kind):
    CNT[0] += 1; return f'lp-pom-{kind}-{CNT[0]}'

def z():
    Z[0] += 1; return Z[0]

def css(ids, decl, mobile=False, sel='{id}'):
    tgt = MCSS if mobile else DCSS
    key = (sel, decl)
    tgt.setdefault(key, [])
    for i in (ids if isinstance(ids, list) else [ids]):
        tgt[key].append(i)

class P:
    """Parent container: section name or a box (id + desktop/mobile origin in page coords)."""
    def __init__(self, sec, eid=None, D=None, M=None):
        self.sec, self.id, self.D, self.M = sec, eid or SEC[sec][0], D, M

def rel(par, x, y, mobile):
    sid, dtop, mtop = SEC[par.sec]
    if mobile:
        return (x - par.M[0], y - par.M[1]) if par.M else (x - 17.5, y - mtop)
    return (x - par.D[0], y - par.D[1]) if par.D else (x - 100, y - dtop)

def place(el, par, D, M, gextra=None, mextra=None):
    base = D or M
    if D:
        dx, dy = rel(par, D[0], D[1], False)
    g = {'position': 'absolute', 'offset': {'left': round(dx, 1) if D else 0, 'top': round(dy, 1) if D else 0},
         'size': {'width': round(base[2], 1), 'height': round(base[3], 1)}, 'visible': bool(D), 'scale': 1, 'zIndex': z()}
    if gextra: g.update(gextra)
    el['geometry'] = g
    if M:
        mx, my = rel(par, M[0], M[1], True)
        mg = {'visible': True, 'offset': {'left': round(mx, 1), 'top': round(my, 1)},
              'size': {'width': round(M[2], 1), 'height': round(M[3], 1)}}
        if mextra: mg.update(mextra)
    else:
        mg = {'visible': False}
    el['breakpoints'] = {'mobile': {'geometry': mg, 'style': {'background': {'imageFixed': False}}}}
    el['containerId'] = par.id
    return el

def block(name, sec, dtop, dh, mtop, mh, color='ffffff', image=None, mimage=None, mcolor=None):
    i = nid('block'); SEC[sec] = (i, dtop, mtop)
    def bg(c, img):
        if img:
            ij = bg_image_json(img)
            return {'background': {'fillType': 'solid', 'backgroundColor': c, 'image': ij, 'backgroundRepeat': 'no-repeat',
                                   'backgroundPosition': 'center top', 'imageFixed': False, 'imageStretched': False,
                                   'imageAboveColor': False, 'opacity': 0},
                    'newBackground': {'type': 'image', 'solidColor': {'bgColor': c}, 'image': {'image': ij}, 'pattern': {'image': ij}}}
        return {'background': {'fillType': 'solid', 'backgroundColor': c, 'opacity': 100},
                'newBackground': {'type': 'solidColor', 'solidColor': {'opacity': 100, 'bgColor': c}}}
    mb = {'grid': {'columns': 6, 'rowHeight': 24, 'xGap': 12, 'yGap': 12, 'padding': {'top': 36, 'right': 12, 'bottom': 36, 'left': 12}},
          'geometry': {'visible': True, 'size': {'width': 320, 'height': mh}, 'offset': {'left': 0, 'top': 0},
                       'backgroundImageApply': bool(image or mimage), 'fitWidthToPage': True,
                       'savedBorderState': {'right': False, 'left': False}, 'borderApply': {'right': False, 'left': False}},
          'style': bg(mcolor or color, mimage) if (mimage or mcolor) else {'background': {'imageFixed': False}}}
    ELS.append({'name': name, 'style': bg(color, image),
                'geometry': {'position': 'relative', 'margin': {'left': 'auto', 'right': 'auto', 'bottom': 0},
                             'offset': {'left': 0, 'top': 0}, 'borderLocation': 'outside',
                             'borderApply': {'top': True, 'right': False, 'bottom': True, 'left': False},
                             'backgroundImageApply': bool(image), 'savedBorderState': {'left': False, 'right': False},
                             'fitWidthToPage': True, 'size': {'width': 1240, 'height': dh}, 'visible': True, 'scale': 1},
                'grid': {'columns': 24, 'rowHeight': 24, 'xGap': 12, 'yGap': 12,
                         'padding': {'top': 56, 'right': 80, 'bottom': 56, 'left': 80}, 'snapToGrid': False},
                'containerId': 'lp-pom-root', 'breakpoints': {'mobile': mb}, 'id': i, 'type': 'lp-pom-block'})
    return i

def shadow(op, color, top, blur):
    return {'enabledTypes': ['dropShadow'], 'opacity': op, 'color': color, 'offset': {'left': 0, 'top': top}, 'blurRadius': blur}

def box(name, par, D, M, color='ffffff', opacity=100, radius=0, eff=None, cls=None):
    i = nid('box')
    el = {'name': name, 'id': i, 'type': 'lp-pom-box',
          'style': {'background': {'fillType': 'solid', 'backgroundColor': color, 'opacity': opacity},
                    'newBackground': {'type': 'solidColor', 'solidColor': {'bgColor': color, 'opacity': opacity}},
                    'border': {'style': 'none'}, 'effect': eff or NOSHADOW}}
    if cls: el['customClassnames'] = cls
    g = {'borderLocation': 'inside', 'borderApply': {'top': True, 'right': True, 'bottom': True, 'left': True},
         'layout': None, 'backgroundImageApply': False}
    if radius: g['cornerRadius'] = radius
    place(el, par, D, M, g)
    ELS.append(el)
    return P(par.sec, i, D, M)

def image(name, par, D, M, key, radius=0, eff=None, dcrop=None, mcrop=None, alt=None, cls=None):
    """dcrop/mcrop = (tw, th, ox, oy): rendered image size and offset inside the element frame."""
    A = ASSETS[key]; i = nid('image')
    base = D or M
    el = {'name': name, 'id': i, 'type': 'lp-pom-image',
          'style': {'effect': eff or NOSHADOW, 'background': {'backgroundColor': 'ffffff', 'opacity': 0}, 'border': {'style': 'none'}},
          'action': {'type': 'url'}, 'content': {'asset': A['asset'], 'target': '_self', 'alt': alt or name},
          'lightboxSize': {'width': 840, 'height': 480}}
    if cls: el['customClassnames'] = cls
    tw, th, ox, oy = dcrop or (base[2], base[3], 0, 0)
    g = {'borderLocation': 'outside', 'maintainAR': dcrop is None,
         'transform': {'offset': {'left': ox, 'top': oy}, 'size': {'width': tw, 'height': th},
                       'quality': {'value': 100, 'globalOverride': False}}}
    if radius: g['cornerRadius'] = radius
    mx = None
    if M:
        mw, mh, mox, moy = mcrop or (M[2], M[3], 0, 0)
        mx = {'transform': {'size': {'width': mw, 'height': mh}, 'offset': {'left': mox, 'top': moy}}}
        if radius: mx['cornerRadius'] = radius
    place(el, par, D, M, g, mx)
    ELS.append(el); return i

# ------------------------------------------------------------------ text with metric-exact placement
FIT_JOBS, FITS = [], {}
FIT_CACHE = ROOT + '/work/fit.json'
if os.path.exists(FIT_CACHE):
    FITS = json.load(open(FIT_CACHE))

def boxtop(pdf_top, font, size, lh):
    return pdf_top - (lh - METRICS[font] * size) / 2

def hexrgb(c):
    return 'rgb(%d, %d, %d)' % tuple(int(c[k:k + 2], 16) for k in (0, 2, 4))

def text(name, par, paras, font, size, lh, color, weight=400, align='left', italic=False, tag='p', gap=0, ls=0,
         D=None, M=None, dlines=None, mlines=None, m=None, upper=False, raw=None):
    """paras: list of paragraph html strings. D/M: (x, pdf_top, width_or_None).
    dlines/mlines: design line breaks (list of list of strings) used to fit the box width.
    m: mobile typography dict(size, lh, weight, align, gap, color, font, ls)."""
    i = nid('text')
    m = m or {}
    def fit(key, lines, f, s, w, it, l):
        FIT_JOBS.append({'key': key, 'font': f, 'size': s, 'weight': w, 'italic': it, 'ls': l, 'paras': lines})
        r = FITS.get(key)
        if not r: return None
        if r['maxW'] >= r['minOver']:
            print('!! wrap conflict', key, r); return (r['maxW'] + 2, r['maxW'] + 2)
        return (round((r['maxW'] + r['minOver']) / 2, 1), r['maxW'] + 0.5)
    def geom(spec, lines, f, s, l, w, it, gp, al, ls_, mobile):
        x, top, width = spec
        nl = sum(len(p) for p in lines) if lines else (width[1] if isinstance(width, tuple) else 1)
        npar = len(lines) if lines else 1
        if lines:
            fw = fit(f'{i}-{"m" if mobile else "d"}', lines, f, s, w, it, ls_)
            if fw:
                fw, fmin = fw
                lo, hi = (17.5, 337.5) if mobile else (100, 1340)      # content column in design coords
                if par.D is None or True:
                    pass
                if al == 'center':
                    fw = max(fmin, min(fw, 2 * min(x - lo, hi - x)))
                    x = x - fw / 2          # x given as centre line
                else:
                    fw = max(fmin, min(fw, hi - x))
                width = fw
            elif al == 'center':
                width = width or 300; x = x - width / 2
        elif isinstance(width, tuple):
            width = width[0]
        if width is None: width = 300
        h = nl * l + (npar - 1) * gp
        return (x, boxtop(top, f, s, l), width, h, nl, npar)
    mf, ms, mlh = m.get('font', font), m.get('size', size), m.get('lh', lh)
    Dg = geom(D, dlines, font, size, lh, weight, italic, gap, align, ls, False) if D else None
    Mg = geom(M, mlines, mf, ms, mlh, m.get('weight', weight), m.get('italic', italic), m.get('gap', gap), m.get('align', align),
              m.get('ls', 0 if 'ls' not in m else m['ls']), True) if M else None
    html = ''
    for k, p in enumerate(paras):
        mb = gap if k < len(paras) - 1 else 0
        p = p.replace('<strong>', '<strong style="font-weight: 700;">')
        st = (f'font-family: &quot;{font}&quot;; font-weight: {weight}; font-style: {"italic" if italic else "normal"}; '
              f'font-size: {size}px; color: {hexrgb(color)};' + (f' letter-spacing: {ls}px;' if ls else '')
              + (' text-transform: uppercase;' if upper else ''))
        if raw:
            html += raw
        else:
            al_css = '' if align == 'left' else f'text-align: {align}; '
            html += (f'<{tag} style="{al_css}line-height: {lh}px; font-family: &quot;{font}&quot;; font-size: {size}px; margin: 0 0 {mb}px 0;">'
                     f'<span style="{st}">{p}</span></{tag}>')
    el = {'name': name, 'betterLineHeight': True, 'id': i, 'type': 'lp-pom-text',
          'style': {'background': {'backgroundColor': 'fff', 'opacity': 0}, 'newBackground': {'type': 'solidColor', 'solidColor': {}},
                    'effect': NOSHADOW},
          'content': {'text': html, 'valid': True, 'errors': [], 'fonts': sorted({font, mf})}}
    # Mobile font size = Unbounce native mobile text scale (as in the reference page).
    scale = round(ms / size, 3) if M else 1
    Mpre, mext = None, None
    if Mg:
        Mpre = (Mg[0], Mg[1], Mg[2] / scale, Mg[3] / scale)
        if scale != 1: mext = {'scale': scale}
    place(el, par, Dg[:4] if Dg else None, Mpre,
          {'borderLocation': 'outside', 'verticalAlign': 'baseline', 'minSize': {'width': 20, 'height': 0}}, mext)
    cls = []
    if M:
        nl, npar = Mg[4], Mg[5]
        # line spacing that is not a straight scale of desktop -> correct only where it matters (>2px over the block)
        if abs(mlh - lh * scale) * nl > 2:
            css(i, f'line-height:{round(mlh / scale, 2)}px!important', True, '#{id} p,#{id} li,#{id} h1,#{id} h2,#{id} h3')
        mg_ = m.get('gap', gap)
        if npar > 1 and abs(mg_ - gap * scale) * (npar - 1) > 2:
            css(i, f'margin-bottom:{round(mg_ / scale, 2)}px!important', True, '#{id} p:not(:last-child),#{id} li:not(:last-child)')
        if m.get('weight', weight) != weight:
            cls.append('m-regular' if m['weight'] == 400 else 'm-bold')
        if m.get('color') == '000000': cls.append('m-dark')
        if m.get('align', align) == 'center' and align != 'center': cls.append('center')
        extra = []
        if mf != font: extra.append(f'font-family:"{mf}"!important')
        if 'ls' in m and m['ls'] != ls: extra.append(f'letter-spacing:{round(m["ls"] / scale, 2)}px!important')
        if upper and m.get('upper') is False: extra.append('text-transform:none!important')
        if extra: css(i, ';'.join(extra), True, '#{id} span')
    if cls: el['customClassnames'] = ' '.join(cls)
    ELS.append(el); return i

BTNS = []
def button(name, par, D, M, label, action, size=25, font=LATO, weight=700, color=GOLD, radius=33, msize=None, eff=None, cls=None):
    i = nid('button')
    el = {'name': name, 'id': i, 'type': 'lp-pom-button', 'content': {'label': label},
          'style': {'fontSize': size, 'fontWeight': weight, 'fontFamily': font, 'textShadow': False, 'highlight': False,
                    'fillType': 'solid', 'autoGradient': True, 'effect': eff or NOSHADOW,
                    'up': {'backgroundColor': color, 'opacity': 100, 'gradient': {'from': color, 'to': color, 'type': 'custom-gradient'},
                           'color': 'ffffff', 'border': {'style': 'none'}, 'savedBackgroundColor': color},
                    'hover': {'auto': False, 'backgroundColor': GOLD_D, 'color': 'ffffff', 'opacity': 100},
                    'active': {'auto': True}, 'background': {'backgroundColor': 'ffffff', 'opacity': 0},
                    'textStyles': {'strong': False}, 'fontStyle': 'normal'},
          'action': action, 'lightboxSize': {'width': 840, 'height': 480}, 'computations': {'labelHeight': round(size * 1.25)}}
    if cls: el['customClassnames'] = cls
    place(el, par, D, M, {'borderLocation': 'inside', 'cornerRadius': radius},
          {'cornerRadius': M[3] / 2} if M else None)
    if M:
        el['breakpoints']['mobile']['style']['fontSize'] = msize or size
        el['breakpoints']['mobile']['computations'] = {'labelHeight': round((msize or size) * 1.25)}
    ELS.append(el); BTNS.append(i); return i

def tel(): return {'type': 'url', 'url': f'tel:{PHONE_TEL}', 'target': '_self'}

# ================================================================== CONTENT
for k, f in [('logo', 'logo.png'), ('logo_w', 'logo-white.png'), ('g', 'google-g.svg'), ('stars_h', 'stars-header.svg'),
             ('hero_d', 'hero-bg-desktop.jpg'), ('hero_m', 'hero-bg-mobile.jpg'),
             ('arrow_hero', 'arrow-hero.svg'), ('arrow_cta', 'arrow-cta.svg'), ('attorneys', 'attorneys.png'),
             ('rib_d', 'ribbon-desktop.svg'), ('rib_m', 'ribbon-mobile.svg'), ('bbb', 'award-bbb.png'),
             ('sl', 'award-super-lawyers.png'), ('mdaf', 'award-million-dollar.png'), ('t50', 'award-top50.png'),
             ('mm', 'award-multi-million.png'), ('t100', 'award-top100.png'), ('team', 'team-photo.jpg'),
             ('cta_d', 'cta-bg-desktop.jpg'), ('cta_m', 'cta-bg-mobile.jpg'), ('scales', 'scales.png'),
             ('sf', 'sf-49ers.svg'), ('pin', 'icon-pin.svg'), ('ph', 'icon-phone.svg')]:
    asset(k, f)
CASES = [('Car Accidents', 'case-car.svg'), ('Truck Accidents', 'case-truck.svg'), ('Motorcycle Accidents', 'case-motorcycle.svg'),
         ('Wrongful Death', 'case-wrongful-death.svg'), ('Sexual Harassment', 'case-harassment.svg'),
         ('Wrongful Termination', 'case-termination.svg'), ('Wage & Hour Violations', 'case-wage.svg'),
         ('Employer Retaliation', 'case-retaliation.svg')]
for t, f in CASES: asset(f, f)

ELS.append({'id': 'lp-pom-root', 'type': 'lp-pom-root', 'name': 'Page Root', 'containerId': None,
            'style': {'background': {'backgroundColor': 'fff'}, 'defaults': {'linkDecoration': 'none', 'color': '000', 'linkColor': NAVY},
                      'newBackground': {'type': 'solidColor', 'solidColor': {'bgColor': 'fff'}, 'gradient': {'baseColor': 'fff'}}},
            'geometry': {'position': 'relative', 'margin': 'auto', 'contentWidth': 1240, 'visible': True, 'scale': 1, 'padding': {'top': 0}},
            'breakpoints': {'mobile': {'geometry': {'visible': True, 'contentWidth': 320},
                                       'style': {'background': {'imageFixed': False}, 'newBackground': {'solidColor': {}, 'gradient': {}}},
                                       'confirmationViewed': False}},
            'confirmationViewed': True, 'grid': {'showGrid': False}})

# ---- 1 Header
hdr = block('Header', 'hdr', 0, 100, 0, 100)
H = P('hdr')
hbar = box('Header Bar', H, (100, 0, 1240, 100), (17.5, 0, 320, 100))
hin = box('Header Inner', hbar, (100, 0, 1240, 100), (20, 0, 315, 100))
image('Logo', hin, (120, 22, 224, 56), (20, 35, 148, 37), 'logo', alt='Venardi Zurada')
rb = box('Rating', hin, (783, 36, 290, 28), None, opacity=0)
image('Google', rb, (783, 37.9, 25, 24.3), None, 'g', alt='Google')
text('Rating Score', rb, ['5.0'], LATO, 18, 22, '000000', D=(814, 38, 30))
image('Rating Stars', rb, (846, 38.5, 105, 20), None, 'stars_h', alt='5 stars')
text('Rating Count', rb, ['700+ Reviews'], LATO, 18, 22, '000000', D=(957, 38, 115))
hph = button('Header Phone', hin, (1099, 21, 220, 62), (273, 19, 62, 62), PHONE_TXT, tel(), size=18, weight=400, radius=31)

# ---- 2 Hero
hero = block('Hero', 'hero', 100, 736, 100, 1465, color=NAVY, image='hero_d', mimage='hero_m')
HE = P('hero')
pill = box('Hero Tag', HE, (120, 149, 385, 36), (20, 919, 249, 36), opacity=10, radius=18)
tag = text('Hero Tag Text', pill, ['California Bay Area Law Firm'], LATO, 18, 36, 'ffffff', align='center', ls=2.35, upper=True,
           D=(120, 156, 385), M=(20, 926, 249), m={'size': 17, 'ls': 0, 'upper': False})
text('Hero Title', HE, ['We’re Ready to Help you When You Need Us Most'], RHD, 50, 60, 'ffffff', 700, tag='h1',
     D=(120, 194, None), M=(20, 961, None),
     dlines=[['We’re Ready to Help you', 'When You Need Us Most']],
     mlines=[['We’re Ready to Help', 'you When You Need', 'Us Most']], m={'size': 32, 'lh': 38.5})
HERO_COPY = ('At Venardi Zurada, we take pride in our decades of success and a proven track record of winning cases for our clients. '
             'Our firm has consistently delivered outstanding results, securing substantial settlements and victories in personal injury, '
             'employment law, and more. These case results reflect our commitment to excellence and our relentless pursuit of justice for every client we serve.')
text('Hero Copy', HE, [HERO_COPY], LATO, 18, 27, 'ffffff', D=(120, 329, None), M=(20, 1089, None),
     dlines=[['At Venardi Zurada, we take pride in our decades of success and a proven', 'track record of winning cases for our clients. Our firm has consistently',
              'delivered outstanding results, securing substantial settlements and', 'victories in personal injury, employment law, and more. These case',
              'results reflect our commitment to excellence and our relentless pursuit', 'of justice for every client we serve.']],
     mlines=[['At Venardi Zurada, we take pride in our', 'decades of success and a proven track', 'record of winning cases for our clients.',
              'Our firm has consistently delivered', 'outstanding results, securing substantial', 'settlements and victories in personal',
              'injury, employment law, and more. These', 'case results reflect our commitment to', 'excellence and our relentless pursuit of',
              'justice for every client we serve.']], m={'size': 17, 'lh': 23})
image('Hero Arrow', HE, (624.3, 508.6, 114.2, 57.8), None, 'arrow_hero', alt='')
image('Attorneys', HE, (102.7, 496.9, 541.4, 339.1), (17.5, 1336.6, 320, 228.4), 'attorneys', alt='Mark Venardi and Martin Zurada',
      dcrop=(541.4, 415.1, 0, 0), mcrop=(320, 245.2, 0, 0))
# form card
card = box('Form Card', HE, (800, 150, 517, 646), (20, 130, 315, 764), radius=12, eff=shadow(16, '0b2540', 14, 44))
image('Form Ribbon', card, (805, 155, 507, 115.5), None, 'rib_d', alt='')
image('Form Ribbon Mobile', card, None, (24, 134, 307, 84.5), 'rib_m', alt='')
text('Form Title', card, ['Contact us for a FREE Consultation Today!'], RHD, 30, 33, 'ffffff', 700, 'center', tag='h2',
     D=(1058.5, 169, None), M=(177.5, 141, None),
     dlines=[['Contact us for a FREE', 'Consultation Today!']], mlines=[['Contact us for a FREE', 'Consultation Today!']],
     m={'size': 22, 'lh': 27})

# ---- the form (geometry from design; two columns on desktop, one on mobile)
form_id = nid('form'); submit_id = nid('button')
FD = (824, 292, 469, 471); FM = (40, 228, 275, 646)
fields = [('First Name', 'first_name', 'single-line-text', {'required': True}, {}),
          ('Last Name', 'last_name', 'single-line-text', {'required': True}, {}),
          ('Email', 'email', 'email', {'required': True, 'email': True}, {}),
          ('Phone Number', 'phone_number', 'single-line-text', {'required': True, 'phone': True}, {'validationType': 'north-american'}),
          ('What Happened?', 'what_happened', 'multi-line-text', {'required': True, 'custom': ''}, {})]
hidden = ['consent', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid']
FIELDS = []
for nm, fid, lt, val, extra in fields:
    f = {'name': nm, 'id': fid, 'placeholder': '', 'type': 'textarea' if lt == 'multi-line-text' else 'text', 'lpType': lt,
         'show': {'phone': fid == 'phone_number', 'email': lt == 'email'}, 'validations': val, 'uuid': str(uuid.uuid4())}
    if lt == 'multi-line-text': f.update({'heightUnits': 'lines', 'numberOfLines': 3, 'pixelHeight': 90})
    f.update(extra); FIELDS.append(f)
for h in hidden:
    FIELDS.append({'name': h, 'id': h, 'type': 'hidden', 'lpType': 'hidden', 'value': '', 'uuid': str(uuid.uuid4())})

def ps(layout):
    out = []
    for fid, (t, l, w, lab, inp, ih) in layout.items():
        out += [{'selector': f'#container_{fid}', 'top': t, 'left': l, 'width': w, 'height': inp + ih},
                {'selector': f'.lp-pom-form-field .ub-input-item.single.form_elem_{fid}', 'top': inp, 'left': 0, 'width': w, 'height': ih},
                {'selector': f'#label_{fid}', 'top': 0, 'left': 0, 'width': w, 'height': lab}]
    out += [{'selector': f'#{h}', 'top': 0, 'left': 0, 'width': 0, 'height': 0} for h in hidden]
    return out
# (top, left, width, labelH, inputTop, inputH)  -- inputs: 316/405/498 desktop, 257/338/419/500/581 mobile
D_LAY = {'first_name': (0, 0, 229, 20, 24, 45), 'last_name': (0, 245, 224, 20, 24, 45), 'email': (89, 0, 229, 20, 24, 45),
         'phone_number': (89, 245, 224, 20, 24, 45), 'what_happened': (178, 0, 469, 20, 28, 90)}
M_LAY = {'first_name': (0, 0, 275, 20, 29, 38), 'last_name': (81, 0, 275, 20, 29, 38), 'email': (162, 0, 275, 20, 29, 38),
         'phone_number': (243, 0, 275, 20, 29, 38), 'what_happened': (324, 0, 275, 20, 29, 70)}
fx, fy = rel(card, FD[0], FD[1], False); mfx, mfy = rel(card, FM[0], FM[1], True)
form = {'name': 'Lead Form', 'id': form_id, 'type': 'lp-pom-form', 'containerId': card.id,
        'style': {'label': {'font': {'size': 16, 'family': LATO, 'weight': 400, 'style': 'normal', 'textStyles': {'strong': False}},
                            'color': LABEL, 'centerAlign': False},
                  'cbxlabel': {'font': {'size': 15, 'family': LATO, 'weight': 400, 'style': 'normal'}, 'color': LABEL},
                  'field': {'innerShadow': False, 'backgroundColor': 'fff', 'color': '222222'},
                  'background': {'backgroundColor': 'ffffff', 'opacity': 0}},
        'geometry': {'position': 'absolute', 'offset': {'left': fx, 'top': fy}, 'size': {'width': FD[2], 'height': FD[3]},
                     'label': {'calculatedWidth': 0, 'margin': {'bottom': 4, 'right': 12}, 'alignment': 'top'},
                     'field': {'height': 45, 'width': 50, 'groupWidth': 100, 'margin': {'bottom': 20}, 'fontSize': 16,
                               'cornerRadius': 8, 'border': {'style': 'solid', 'width': 1, 'color': 'd5d5d5'}},
                     'buttonPlacement': 'manual', 'progressBarPlacement': 'auto', 'visible': True, 'scale': 1, 'zIndex': z()},
        'content': {'submitButtonText': 'Submit', 'confirmAction': 'modal', 'confirmMessage': 'Thank you! Our team will contact you shortly.',
                    'passParams': True, 'buttonId': submit_id, 'previousButtonId': None, 'nextButtonId': None, 'progressBarId': None,
                    'fields': FIELDS, 'steps': [{'uuid': str(uuid.uuid4()), 'fieldUUIDs': [f['uuid'] for f in FIELDS]}],
                    'confirmTarget': '', 'confirmationPage': 'a-form_confirmation.html',
                    'confirmationPageSize': {'desktop': {'height': 180, 'width': 512}, 'mobile': {'height': 180, 'width': 240}},
                    'confirmURL': ''},
        'lightboxSize': {'width': 840, 'height': 480},
        'breakpoints': {'mobile': {'geometry': {'visible': True, 'field': {'width': 100, 'margin': {'bottom': 16}},
                                                'size': {'width': FM[2], 'height': FM[3]}, 'offset': {'left': mfx, 'top': mfy}},
                                   'style': {'background': {'imageFixed': False}}, 'publishedStyles': ps(M_LAY)}},
        'publishedStyles': ps(D_LAY)}
ELS.append(form)
ELS.append({'name': 'Submit', 'id': submit_id, 'type': 'lp-pom-button', 'content': {'label': 'Submit'},
            'style': {'fontSize': 25, 'fontWeight': 700, 'fontFamily': LATO, 'textShadow': False, 'highlight': False, 'fillType': 'solid',
                      'autoGradient': True, 'effect': NOSHADOW,
                      'up': {'backgroundColor': GOLD, 'opacity': 100, 'gradient': {'from': GOLD, 'to': GOLD, 'type': 'custom-gradient'},
                             'color': 'ffffff', 'border': {'style': 'none'}, 'savedBackgroundColor': GOLD},
                      'hover': {'auto': False, 'backgroundColor': GOLD_D, 'color': 'ffffff', 'opacity': 100}, 'active': {'auto': True},
                      'background': {'backgroundColor': 'ffffff', 'opacity': 0}, 'textStyles': {'strong': False}, 'fontStyle': 'normal'},
            'geometry': {'position': 'absolute', 'offset': {'left': 0, 'top': 702 - FD[1]}, 'size': {'width': 469, 'height': 61},
                         'borderLocation': 'inside', 'cornerRadius': 30.5, 'visible': True, 'scale': 1, 'zIndex': z()},
            'action': {'type': 'form', 'url': '', 'target': '_self'}, 'containerId': form_id, 'lightboxSize': {'width': 840, 'height': 480},
            'breakpoints': {'mobile': {'style': {'background': {'imageFixed': False}, 'fontSize': 20},
                                       'geometry': {'visible': True, 'offset': {'left': 0, 'top': 820 - FM[1]}, 'size': {'width': 273, 'height': 54},
                                                    'cornerRadius': 27},
                                       'computations': {'labelHeight': 25}}},
            'computations': {'labelHeight': 31}, 'customClassnames': 'btn', 'constraints': {'removable': False, 'copyable': False, 'allowActions': ['form']}})
BTNS.append(submit_id)


# ---- 3 Awards
aw = block('Awards', 'aw', 836, 354, 1565, 331)
AW = P('aw')
text('Awards Title', AW, ['Legal Awards and Recognition'], RHD, 36, 43, NAVY, 700, 'center', tag='h2', D=(120, 931, (1200, 1)),
     M=(177.5, 1607, None), mlines=[['Legal Awards', 'and Recognition']], m={'size': 28, 'lh': 35})
awb = box('Awards Box', AW, (120, 1001, 1200, 150), (20, 1696, 315, 184), PINK, radius=20)
for nm, key, Dr, Mr in [('BBB Accredited', 'bbb', (225, 1032, 90, 88), (43, 1722, 54, 53)),
                        ('Super Lawyers', 'sl', (386, 1032, 109, 88), (138, 1723, 65, 52)),
                        ('Million Dollar Advocates Forum', 'mdaf', (559, 1013, 125, 126), (240, 1712, 74, 74)),
                        ('Top 50 Jury Verdicts', 't50', (748, 1031, 115, 90), (39, 1806, 68, 53)),
                        ('Multi-Million Dollar Advocates Forum', 'mm', (921, 1025, 104, 101), (141, 1803, 62, 60)),
                        ('Top 100 Jury Verdicts', 't100', (1099, 1031, 115, 90), (246, 1806, 68, 53))]:
    image(nm, awb, Dr, Mr, key)

# ---- 4 Why us
why = block('Why Us', 'why', 1190, 816, 1896, 1065)
W = P('why')
text('Why Title', W, ['Why Clients Across the Bay Area Choose Venardi Zurada'], RHD, 39, 47, NAVY, 700, 'center', tag='h2',
     D=(720, 1259, None), M=(177.5, 1922, None),
     dlines=[['Why Clients Across the Bay Area', 'Choose Venardi Zurada']],
     mlines=[['Why Clients Across the', 'Bay Area Choose Venardi', 'Zurada']], m={'size': 26, 'lh': 35.5})
text('Why Copy', W, ['Not every law firm prepares cases for trial.',
                     'Insurance companies know which firms are willing to fight - and which ones are not.',
                     'Our reputation is built on preparation, persistence, and powerful advocacy.'], LATO, 18, 27, BODY, gap=8,
     D=(120, 1380, None), M=(20, 2391, None),
     dlines=[['Not every law firm prepares cases for trial.'], ['Insurance companies know which firms are willing to fight - and', 'which ones are not.'],
             ['Our reputation is built on preparation, persistence, and', 'powerful advocacy.']],
     mlines=[['Not every law firm prepares cases for trial.'], ['Insurance companies know which firms are', 'willing to fight - and which ones are not.'],
             ['Our reputation is built on preparation,', 'persistence, and powerful advocacy.']], m={'size': 16, 'lh': 23, 'color': '000000'})
text('Why Subheading', W, ['What Sets Our Firm Apart'], LATO, 18, 27, BODY, tag='h3', D=(120, 1547, 300), M=(20, 2534, 300),
     m={'size': 17, 'lh': 24, 'color': '000000'})
ITEMS = ['Over $100 Million Recovered for Clients.', 'Decades of Combined Trial Experience.', 'Direct Access to Your Legal Team.',
         'Personalized Attention for Every Client.', 'Recognized Among Top Northern California Attorneys.']
lis = ''.join(f'<li style="line-height: 27px; font-family: &quot;Lato&quot;; font-size: 18px; margin: 0 0 6px 0;"><span style="font-family: &quot;Lato&quot;; font-weight: 400; '
              f'font-style: normal; font-size: 18px; color: {hexrgb(BODY)};">{t}</span></li>' for t in ITEMS)
chk = text('Why Checklist', W, ITEMS, LATO, 18, 27, BODY, D=(120, 1588, (470, 5)), M=(20, 2567, (315, 6)),
           raw=f'<ul style="list-style: none; margin: 0; padding: 0;">{lis}</ul>', m={'size': 16, 'lh': 24, 'color': '000000'})
ELS[-1]['content']['text'] = f'<ul style="list-style: none; margin: 0; padding: 0;">{lis}</ul>'
# list geometry: 5 rows x 33 desktop; mobile 6 lines (one wraps) -> 5*33 + 24
ELS[-1]['geometry']['size']['height'] = 5 * 27 + 4 * 6
ELS[-1]['breakpoints']['mobile']['geometry']['size']['height'] = 6 * 24 + 4 * 9
text('Why Closing', W, ['We combine the resources and experience of a large litigation firm with the personal attention of a boutique practice.'],
     LATO, 18, 22, BODY, D=(120, 1760, None), M=(20, 2759, None),
     dlines=[['We combine the resources and experience of a large litigation firm', 'with the personal attention of a boutique practice.']],
     mlines=[['We combine the resources and experience', 'of a large litigation firm with the personal', 'attention of a boutique practice.']],
     m={'size': 16, 'lh': 24, 'color': '000000'})
image('Team Photo', W, (723, 1385, 596, 415), (20, 2050, 315, 316), 'team', radius=16, alt='The Venardi Zurada legal team',
      dcrop=(736, 551, -76, -99), mcrop=(479, 359, -91, -43))
ANCHOR = None   # filled below (form card id) for CTA buttons
CTA_LABEL = 'Schedule a FREE Consultation'

# ---- 5 Cases
cas = block('Cases', 'cas', 2006, 994, 2961, 2588, color=LBLUE)
C = P('cas')
text('Cases Title', C, ['Cases We Handle'], RHD, 40, 48, NAVY, 700, 'center', tag='h2', D=(120, 2094, (1200, 1)),
     M=(20, 3003, (315, 1)), m={'size': 26, 'lh': 32})
text('Cases Intro', C, ['Our attorneys represent individuals who have been harmed by negligence, unsafe conditions, or unfair workplace practices.'],
     LATO, 18, 27, BODY, align='center', D=(722.5, 2161, None), M=(178, 3046, None),
     dlines=[['Our attorneys represent individuals who have been harmed by negligence, unsafe', 'conditions, or unfair workplace practices.']],
     mlines=[['Our attorneys represent individuals who', 'have been harmed by negligence, unsafe', 'conditions, or unfair workplace practices.']],
     m={'size': 17, 'lh': 23, 'color': '000000'})
CARD_D = [(120, 2246, 281, 268), (427, 2246, 280, 268), (733, 2246, 280, 268), (1039, 2246, 281, 268),
          (120, 2546, 281, 292), (427, 2546, 280, 292), (733, 2546, 280, 292), (1039, 2546, 281, 292)]
CARD_M = [(32, 3139, 291, 230), (32, 3399, 291, 265), (32, 3694, 291, 240), (32, 3964, 291, 265),
          (32, 4259, 291, 290), (32, 4579, 291, 265), (32, 4874, 291, 265), (32, 5169, 291, 240)]
CIRC_D = [(255, 2278.4, 41, 41), (559.8, 2279, 40, 40), (865.9, 2278, 40, 41), (1174.3, 2284, 35, 35),
          (255, 2586.7, 31.3, 32.3), (558.9, 2587, 32, 32), (868.4, 2587, 32, 32), (1169.6, 2585.4, 33.6, 33.6)]
ICON_D = [(225, 2271, 63, 40), (525.5, 2271, 60, 40), (835.5, 2270.5, 76, 41), (1148.5, 2270.5, 49, 44),
          (233, 2570.5, 42, 47), (544, 2571, 42, 43), (846.6, 2571, 46, 43), (1154, 2571, 48, 45)]
ICON_M = [(150, 3163, 55, 35), (151, 3423, 54, 36), (145, 3718, 65, 35), (157, 3985, 40, 36),
          (156, 4272.5, 35, 39), (160, 4597, 35, 36), (158, 4890, 41, 38), (157, 5187.5, 40.5, 38)]
TITLE_DT = [2334, 2334, 2337, 2337, 2634, 2634, 2637, 2637]
TITLE_MT = [3218, 3478, 3781, 4051, 4346, 4665, 4961, 5256]
BODY_TXT = [
    (['We represent clients in Bay Area', 'motorcycle accident cases,', 'including crashes, collisions, and', 'injury claims.'],
     ['We represent clients in Bay Area', 'motorcycle accident cases,', 'including crashes, collisions, and', 'injury claims.']),
    (['We handle truck accident cases', 'in the Bay Area, including', 'collisions, jackknife accidents,', 'and commercial vehicle incidents.'],
     ['We handle truck accident cases', 'in the Bay Area, including', 'collisions, jackknife accidents,', 'and commercial vehicle', 'incidents.']),
    (['We handle construction accident', 'cases in the Bay Area, including', 'falls, equipment accidents, and', 'site-related injuries.'],
     ['We handle construction accident', 'cases in the Bay Area, including', 'falls, equipment accidents, and', 'site-related injuries.']),
    (['We represent clients in Bay Area', 'pedestrian accident cases,', 'including crosswalk accidents,', 'hit-and-runs, and injuries caused', 'by vehicle collisions.'],
     ['We represent clients in Bay Area', 'pedestrian accident cases,', 'including crosswalk accidents,', 'hit-and-runs, and injuries caused', 'by vehicle collisions.']),
    (['We handle sexual harassment', 'cases in the Bay Area,', 'advocating for employees who', 'have experienced unwanted', 'conduct, discrimination, or', 'hostile work environments.'],
     ['We handle sexual harassment', 'cases in the Bay Area,', 'advocating for employees who', 'have experienced unwanted', 'conduct, discrimination, or', 'hostile work environments.']),
    (['We represent employees in', 'Bay Area wrongful termination', 'cases, fighting for those who', 'have been unfairly dismissed', 'or terminated in violation of', 'their rights.'],
     ['We represent employees in Bay', 'Area wrongful termination cases,', 'fighting for those who have been', 'unfairly dismissed or terminated', 'in violation of their rights.']),
    (['We assist employees in Bay', 'Area wage and hour cases,', 'including unpaid overtime,', 'misclassification, and', 'violations of minimum wage', 'laws.'],
     ['We assist employees in Bay Area', 'wage and hour cases, including', 'unpaid overtime,', 'misclassification, and violations', 'of minimum wage laws.']),
    (['Dedicated to handling', 'retaliation cases in the Bay', 'Area, providing expert legal', 'support for those facing unfair', 'treatment at work.'],
     ['Dedicated to handling retaliation', 'cases in the Bay Area, providing', 'expert legal support for those', 'facing unfair treatment at work.']),
]
CARD_IDS, CIRC_IDS = [], []
for k, (title, icon) in enumerate(CASES):
    cd, cm = CARD_D[k], CARD_M[k]
    cb = box(f'{title} Card', C, cd, cm, radius=10, eff=shadow(8, '1d3b5c', 10, 30))
    CARD_IDS.append(cb.id)
    cx, cy, cw, ch = CIRC_D[k]
    CIRC_IDS.append(box(f'{title} Icon Circle', cb, (cx, cy, cw, ch), (164, cm[1] + 32, 28, 28), PINKC, radius=round(cw / 2, 1)).id)
    image(f'{title} Icon', cb, ICON_D[k], ICON_M[k], icon, alt='')
    text(f'{title} Title', cb, [title], LATO, 22, 26, '000000', 700, 'center', tag='h3', D=(cd[0], TITLE_DT[k], (cd[2], 1)),
         M=(cm[0], TITLE_MT[k], (cm[2], 1)), m={'size': 18, 'lh': 22, 'weight': 400})
    dl, ml = BODY_TXT[k]
    text(f'{title} Text', cb, [' '.join(dl)], LATO, 17, 24, BODY, align='center', D=(cd[0] + cd[2] / 2, 2369 if k < 4 else 2669, None),
         M=(177.5, TITLE_MT[k] + 29, None), dlines=[dl], mlines=[ml], m={'size': 17, 'lh': 25, 'color': '000000'})

# ---- 6 Verdicts
ver = block('Verdicts', 'ver', 3000, 644, 5549, 916)
V = P('ver')
vc = box('Verdicts Card', V, (120, 3049, 1200, 491), (17.5, 5570, 320, 860), radius=10, eff=shadow(10, '1d3b5c', 12, 50))
text('Verdicts Title', vc, ['Verdicts &amp; Settlements'], RHD, 40, 48, NAVY, 700, 'center', tag='h2', D=(120, 3127, (1200, 1)),
     M=(20, 5591, (315, 1)), m={'size': 28, 'lh': 34})
text('Verdicts Intro', vc, ['Our firm has secured significant verdicts and settlements for clients facing serious injuries and workplace violations.'],
     LATO, 18, 25, BODY, align='center', D=(722, 3193, None), M=(176.5, 5638, None),
     dlines=[['Our firm has secured significant verdicts and settlements for clients facing', 'serious injuries and workplace violations.']],
     mlines=[['Our firm has secured significant verdicts', 'and settlements for clients facing serious', 'injuries and workplace violations.']],
     m={'size': 17, 'lh': 23, 'color': '000000'})
dash = box('Verdicts Connector', vc, (398, 3356, 674, 1), None, opacity=0)
SET_D = [268, 587, 906]; SET_M = [5731, 5941, 6151]
SDIV = []
for k, (amt, lab) in enumerate([('$3 Million', 'Motor Vehicle Accidents'), ('$4.8 Million', 'Personal Injury'), ('$6.5 Million', 'Premise Liability')]):
    sx, sy = SET_D[k], SET_M[k]
    sb = box(f'Settlement {k + 1}', vc, (sx, 3265, 267, 184), (42, sy, 267, 174), PINK, radius=10)
    text(f'Settlement {k + 1} Kicker', sb, ['Settlement'], LATO, 16.5, 20, '000000', align='center', D=(sx, 3292, (267, 1)),
         M=(42, sy + 27, (267, 1)), m={'size': 16, 'lh': 20})
    SDIV.append(box(f'Settlement {k + 1} Line', sb, (sx + 72, 3328, 128, 2), (42 + (67 if k == 0 else 72), sy + 57, 128, 2), 'f9cdd1').id)
    text(f'Settlement {k + 1} Amount', sb, [amt], RHD, 36, 43, RED, 700, 'center', D=(sx, 3343, (267, 1)), M=(42, sy + 73, (267, 1)),
         m={'size': 32, 'lh': 38})
    text(f'Settlement {k + 1} Type', sb, [lab], LATO, 20, 24, '000000', align='center', D=(sx, 3397, (267, 1)), M=(42, sy + 124, (267, 1)),
         m={'size': 18, 'lh': 22})
ver_btn_slot = (20, 6357, 315, 58)

# ---- 7 Testimonials
tst = block('Testimonials', 'tst', 3644, 711, 6465, 535, color=LBLUE)
T = P('tst')
text('Testimonials Kicker', T, ['Our Testimonials'], LATO, 18, 22, GREY, align='center', D=(120, 3738, (1200, 1)), M=(20, 6510, (315, 1)))
text('Testimonials Title', T, ['Real Clients. Real Results'], RHD, 36, 43, NAVY, 700, 'center', tag='h2', D=(120, 3761, (1200, 1)),
     M=(20, 6536, (315, 1)), m={'size': 26, 'lh': 32})
SLIDER_SLOT = (T, (120, 3815, 1200, 540), (17.5, 6578, 320, 412))   # Custom HTML element is added after the content

# ---- 8 CTA
cta = block('Consultation CTA', 'cta', 4355, 588, 7000, 589)
CT = P('cta')
cc = box('CTA Card', CT, (120, 4451, 1199, 392), (20, 7024, 315, 515), NAVY, radius=20)
image('CTA Background', cc, (120, 4451, 1199, 392), None, 'cta_d', radius=20, alt='')
image('CTA Background Mobile', cc, None, (20, 7024, 315, 515), 'cta_m', radius=20, alt='')
text('CTA Title', cc, ['Contact Us to Schedule a Confidential and Free Consultation'], RHD, 40, 47, 'ffffff', 700, tag='h2',
     D=(210, 4522, None), M=(177.5, 7067, None),
     dlines=[['Contact Us to Schedule a', 'Confidential and Free', 'Consultation']],
     mlines=[['Contact Us to Schedule a', 'Confidential and Free', 'Consultation']], m={'size': 24, 'lh': 35.5, 'align': 'center'})
image('CTA Arrow', cc, (727.9, 4656, 93.7, 46.4), None, 'arrow_cta', alt='')
image('Scales of Justice', CT, (807, 4361, 462, 505), (49, 7268, 257, 281), 'scales', alt='Scales of justice, gavel and law books')

# ---- 9 Footer
ftr = block('Footer', 'ftr', 4943, 385, 7589, 668, color=FRED)
F = P('ftr')
image('Footer Logo', F, (120, 4993, 242, 62), (57, 7639, 242, 62), 'logo_w', alt='Venardi Zurada')
FL = [box('Footer Logo Line', F, (120, 5079, 261, 1), (47, 7720, 261, 1), 'f2b6bb').id]
text('Sponsor Text', F, ['Official Sponsors of the San Francisco 49ers'], LATO, 16, 25, 'ffffff', align='center',
     D=(241.5, 5100, None), M=(20, 7737, (315, 1)), dlines=[['Official Sponsors of the', 'San Francisco 49ers']], m={'size': 15, 'lh': 20})
image('49ers Logo', F, (179, 5154, 124, 73), (116, 7767, 124, 73), 'sf', alt='San Francisco 49ers')
OFFICES = [('Oakland', '155 Grand Avenue, Suite 1075,', 'Oakland, CA 94612', 472, 579, 7862, 105, 7874, 225),
           ('Walnut Creek', '101 Ygnacio Valley Rd., Suite 100,', 'Walnut Creek, CA 94596', 888, 1057, 8030, 153, 8042, 177)]
for k, (city, a1, a2, x, lx, my, mlx, mly, mlw) in enumerate(OFFICES):
    q = urllib.parse.quote_plus(f'Venardi Zurada {a1} {a2}')
    text(f'{city} Title', F, [city], LATO, 26, 31, 'ffffff', 700, tag='h3', D=(x, 4999, 200), M=(20, my, 200), m={'size': 20, 'lh': 24})
    FL.append(box(f'{city} Line', F, (lx, 5015, 261, 1), (mlx, mly, mlw, 1), 'f2b6bb').id)
    text(f'{city} Directions', F, [f'<a href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener" '
                                  f'style="color: {hexrgb(YEL)};">Get Directions</a>'], LATO, 18, 22, YEL,
         D=(x, 5040, 200), M=(18 if k == 0 else 20, my + 35, 200), m={'size': 16, 'lh': 20})
    image(f'{city} Pin', F, (x + 2, 5089, 16, 22), (20, my + 69, 16, 22), 'pin', alt='')
    text(f'{city} Address', F, [f'{a1}<br>{a2}'], LATO, 17, 25, 'ffffff', D=(x + 31, 5083, (300, 2)), M=(46, my + 67, (280, 2)),
         m={'size': 15, 'lh': 25})
    image(f'{city} Phone Icon', F, (x + 2, 5150, 19, 19), (20, my + 126, 18, 18), 'ph', alt='')
    text(f'{city} Phone', F, [f'<a href="tel:{PHONE_TEL}" style="color: rgb(255, 255, 255);">833-893-6763</a>'], LATO, 17, 22, 'ffffff',
         D=(x + 31, 5149, 200), M=(47, my + 126, 200), m={'size': 15, 'lh': 20})
FL.append(box('Footer Bottom Line', F, (120, 5275, 1198, 1), (20, 8205, 315, 1), 'f2b6bb').id)
text('Copyright', F, ['© 2026 Venardi Zurada. All rights reserved.'], LATO, 16, 20, 'ffffff', align='center',
     D=(120, 5291, (1200, 1)), M=(20, 8221, (315, 1)))

# ---- CTA buttons (anchor to the form card) -----------------------------------
anchor = {'type': 'url', 'url': f'#{card.id}', 'target': '_self'}
cta_btns = [button('Why CTA', W, (497, 1840, 446, 66), (20, 2853, 315, 58), CTA_LABEL, anchor, msize=20, cls='btn'),
            button('Cases CTA', C, (497, 2878, 446, 66), (20, 5441, 315, 58), CTA_LABEL, anchor, msize=20, cls='btn'),
            button('Verdicts CTA', V, None, ver_btn_slot, CTA_LABEL, anchor, msize=20)]
cta_card_btn = button('CTA Button', cc, (210.1, 4691, 476, 63), (31, 7194, 293, 58), CTA_LABEL, anchor, size=24, font=POP, radius=31.5,
                      msize=19, eff=shadow(35, '000000', 10, 24), cls='btn')

# ================================================================== CSS (grouped, written once)
def svg_uri(path, fill=None):
    s = open(path).read()
    if fill: s = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', f'fill="{fill}"', s)
    s = re.sub(r'\s+', ' ', s).replace('"', "'")
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/'") + '")'
ARROW = svg_uri(ROOT + '/raw/Oakland Personal Injury Lawyers lp Design (Copy)/Arrow 1.svg')
PHONE = svg_uri(ROOT + '/svg/phone-icon.svg')
CHECK = svg_uri(AS + 'icon-check.svg') if os.path.exists(AS + 'icon-check.svg') else None

STARS = svg_uri(AS + 'stars.svg')
BASE = f"""
  html{{scroll-behavior:smooth}}
  html,body{{overflow-x:hidden}}
  .lp-pom-text h1,.lp-pom-text h2,.lp-pom-text h3{{margin:0;font-weight:inherit}}
  .lp-pom-button{{transition:background-color .2s ease}}
  .lp-pom-button:focus-visible{{outline:3px solid #{NAVY};outline-offset:3px}}
  /*sticky header*/
  #{hbar.id}{{position:fixed;width:100%;z-index:9999;box-shadow:0 2px 14px rgba(23,73,120,.08)}}
  #{hin.id}{{left:50%;transform:translateX(-50%)}}
  #{card.id}{{scroll-margin-top:120px}}
  /*call-btn*/
  #{hph} .label:before{{content:{PHONE};position:relative;top:5px;margin-right:11px}}
  /*btn*/
  .btn .label:after{{content:{ARROW};position:relative;top:1px;margin-left:12px}}
  /*hero*/
  #{hero}{{background-size:1920px auto!important}}
  #{pill.id}{{-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}}
  /*form*/
  #{form_id} .lp-form-label:after{{content:"*"}}
  #{form_id} input[type=text],#{form_id} input[type=email],#{form_id} input[type=tel],#{form_id} textarea{{border-radius:8px!important;border:1px solid #d5d5d5!important;padding:0 14px!important;font-family:"Lato",sans-serif!important;font-size:16px!important;box-shadow:none!important}}
  #{form_id} textarea{{padding:10px 14px!important;resize:none}}
  #{form_id} input:focus,#{form_id} textarea:focus{{border-color:#{NAVY}!important;outline:none}}
  #{form_id} .vz-consent{{position:absolute;left:0;top:{600 - FD[1] - 3}px;width:100%;display:flex;gap:6px;font:15px/21px "Lato",sans-serif;color:#{LABEL}}}
  #{form_id} .vz-consent input{{flex:0 0 12px;width:12px;height:12px;margin:5px 0 0 6px;accent-color:#{NAVY};cursor:pointer}}
  #{form_id} .vz-consent span{{flex:0 0 448px}}
  #{form_id} .vz-consent.vz-error{{color:#{RED}}}
  /*why us checklist*/
  #{chk} li{{position:relative;padding-left:32px}}
  #{chk} li:before{{content:"";position:absolute;left:0;top:4px;width:21px;height:17px;background:{CHECK} no-repeat center/contain}}
  /*verdicts*/
  #{ver}{{background:linear-gradient(#{LBLUE} 0,#{LBLUE} 295px,#fff 295px)!important}}
  #{dash.id}{{background:repeating-linear-gradient(90deg,#87a8c7 0 6px,transparent 6px 11px)!important;height:1px!important}}
  /*cta*/
  #{cta}{{background:linear-gradient(#{LBLUE} 0,#{LBLUE} 285px,#fff 285px)!important}}
  #{cc.id}{{overflow:hidden}}
  /*footer*/
  #{ftr} a{{text-decoration:none}}
  #{ftr} a:hover{{text-decoration:underline}}
"""
MOB = f"""
    .center p,.center h1,.center h2,.center h3{{text-align:center!important}}
    .m-dark span{{color:#000!important}}
    .m-regular span,.m-regular h3{{font-weight:400!important}}
    #{hph} .label{{display:none}}
    a#{hph}:before{{content:{PHONE};position:absolute;top:19px;left:19px}}
    .btn .label:after{{display:none}}
    #{hero}{{background-size:100% 100%!important;background-position:center top!important}}
    #{ver}{{background:#fff!important}}
    #{vc.id}{{background:transparent!important;box-shadow:none!important}}
    #{cta}{{background:linear-gradient(#{LBLUE} 0,#{LBLUE} 363px,#fff 363px)!important}}
    #{cta_card_btn}{{font-family:"Lato",sans-serif!important;box-shadow:none!important}}
    #{form_id} .vz-consent{{top:{667 - FM[1] - 3}px;width:auto;gap:8px;font-size:15px;line-height:18px}}
    #{form_id} .vz-consent span{{flex:0 0 252.2px}}
    #{form_id} .vz-consent input{{margin:3px 0 0 2px}}
    {','.join('#' + x for x in SDIV)}{{background:#{RED}!important}}
    #{chk} li{{padding-left:29.25px}}
    #{chk} li:not(:last-child){{margin-bottom:10.13px!important}}
    #{chk} li:before{{top:3.4px;width:20.25px;height:16.9px}}
"""

def emit(d):
    out = []
    for (sel, decl), ids in d.items():
        out.append(','.join(sel.format(id=i) for i in dict.fromkeys(ids)) + '{' + decl + '}')
    return '\n'.join(out)

style = ('<style>' + BASE + emit(DCSS) + '\n  @media(max-width:600px){' + MOB + emit(MCSS) + '\n  }\n</style>')
ELS.append({'name': 'Global', 'containerId': None, 'placement': 'body:after', 'content': {'type': None, 'html': style, 'valid': True},
            'breakpoints': {}, 'id': nid('stylesheet').replace('lp-pom-', 'lp-'), 'type': 'lp-stylesheet'})

# ================================================================== testimonial slider (Custom HTML + Slick)
import base64, html as _h
av = Image.open(ROOT + '/px/m24.png').convert('RGB'); aw_, ah_ = av.size; sq = min(aw_, ah_)
av = av.crop(((aw_ - sq) // 2, (ah_ - sq) // 2, (aw_ + sq) // 2, (ah_ + sq) // 2)).resize((110, 110), Image.LANCZOS)
import io as _io; _b = _io.BytesIO(); av.save(_b, 'JPEG', quality=80)
AVATAR_URI = 'data:image/jpeg;base64,' + base64.b64encode(_b.getvalue()).decode()
TESTIMONIALS = [
    ('“Not only is Mark an excellent attorney, but he is professional and truly has his client’s best interests at heart.”',
     'I am a criminal defense attorney in the California Bay Area and I often have clients ask me for a referral to a good personal injury attorney. The ONLY name I give them is Mr. Mark Venardi.',
     '-David Larkin, Esq.', True, False),
    ('“Mr Martin Zurada is kind, courteous, and a professional who knows his stuff!”',
     'One of the best in the industry! I had a good experience with Mr. Martin. I will continue to refer clients his way and would never dream of using anyone else in the business.',
     '-Kamal K.', False, True),
    ('“Unmatched Knowledge and Client Care”',
     'The Venardi Zurada team is truly one of a kind! They are extremely knowledgeable and won’t hesitate to answer any questions you may have about the process. They handle each case with care, sensitivity, and a high level of professionalism. I highly recommend them!',
     '-Casey K.', False, False)]
items = ''
for q, body, nm, small, has_av in TESTIMONIALS:
    items += f"""
  <div class="testimonial-item">
    <div class="testimonial-card{' sm' if small else ''}">
      <p class="quote">{_h.escape(q)}</p>
      <p class="review">{_h.escape(body)}</p>
      <div class="stars" role="img" aria-label="5 out of 5 stars"></div>
      <p class="name">{_h.escape(nm)}</p>
    </div>""" + (f"""
    <img class="avatar" src="{AVATAR_URI}" alt="{_h.escape(nm.lstrip('-'))}" width="55" height="55">""" if has_av else '') + """
  </div>
"""
SLIDER_HTML = '<div class="testimonial-slider">' + items + '</div>'
spar, sD, sM = SLIDER_SLOT
cid = nid('code').replace('lp-pom-', 'lp-')
dx, dy = rel(spar, sD[0], sD[1], False); mx, my = rel(spar, sM[0], sM[1], True)
ELS.append({'name': 'Testimonial Slider', 'geometry': {'position': 'absolute', 'offset': {'left': dx, 'top': dy},
            'size': {'width': sD[2], 'height': sD[3]}, 'visible': True, 'scale': 1, 'zIndex': z()},
            'content': {'type': None, 'html': SLIDER_HTML, 'valid': True}, 'containerId': spar.id,
            'breakpoints': {'mobile': {'geometry': {'visible': True, 'size': {'width': sM[2], 'height': sM[3]}, 'offset': {'left': mx, 'top': my}},
                                       'style': {'background': {'imageFixed': False}}}},
            'style': {'background': {'backgroundColor': 'ffffff', 'opacity': 0}}, 'id': cid, 'type': 'lp-code'})
SLIDER_CSS = f""" <!-- Slick Slider -->
<link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/slick-carousel@1.8.1/slick/slick.css"/>
<link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/slick-carousel@1.8.1/slick/slick-theme.css"/>
<style>
  /* Testimonial Slider */
  .testimonial-slider{{position:relative;width:100%;font-family:"Lato",sans-serif}}
  .testimonial-slider .slick-list{{padding-top:22px!important;padding-bottom:64px!important}}
  .testimonial-slider .slick-track{{display:flex;align-items:flex-start}}
  .testimonial-item{{position:relative;outline:none}}
  .testimonial-card{{width:340px;height:406px;margin:0 auto;box-sizing:border-box;padding:24px 30px 34px;background:#fff;border-radius:60px;
    box-shadow:0 14px 34px rgba(29,59,92,.10);display:flex;flex-direction:column;align-items:center;text-align:center;
    transition:width .4s ease,height .4s ease,padding .4s ease;cursor:pointer}}
  .slick-center .testimonial-card{{width:397px;height:436px;padding:24px 48px 34px;cursor:default}}
  .testimonial-card .quote,.testimonial-card .review{{margin:0;font-style:italic;color:#{BODY};font-size:18px;line-height:27px}}
  .testimonial-card .quote{{margin-bottom:6px}}
  .testimonial-card.sm .quote,.testimonial-card.sm .review{{font-size:17px;line-height:26px}}
  .testimonial-card .stars{{margin-top:auto;width:74px;height:15px;background:{STARS} no-repeat center/contain}}
  .testimonial-card .name{{margin:4px 0 0;font-size:20px;line-height:24px;color:#000}}
  .testimonial-item .avatar{{display:none}}
  .testimonial-slider .slick-dots{{position:absolute;left:0;right:0;bottom:4px;margin:0;padding:0;list-style:none;display:flex!important;justify-content:center;align-items:center;gap:13px;bottom:-14px}}
  .testimonial-slider .slick-dots li{{width:auto!important;height:auto!important;margin:0!important;display:flex}}
  .testimonial-slider .slick-dots li button{{width:9px;height:9px;padding:0;border-radius:50%;border:1.5px solid #{RED};background:transparent;font-size:0;cursor:pointer;transition:all .3s ease}}
  .testimonial-slider .slick-dots li button:before{{display:none}}
  .testimonial-slider .slick-dots li.slick-active button{{width:16px;height:16px;background:#{RED}}}
  @media(max-width:600px){{
    .testimonial-slider .slick-list{{padding-top:10px!important;padding-bottom:84px!important}}
    .testimonial-card,.slick-center .testimonial-card{{width:315px;height:326px;border-radius:50px;padding:24px 17px}}
    .testimonial-card .quote,.testimonial-card .review,.testimonial-card.sm .quote,.testimonial-card.sm .review{{font-size:17px;line-height:26px}}
    .testimonial-card .stars{{margin-top:22px;width:98px;height:20px}}
    .testimonial-item .avatar{{display:block;position:absolute;left:50%;top:296px;width:55px;height:55px;margin-left:-27.5px;border-radius:50%;object-fit:cover}}
    .testimonial-slider .slick-dots{{bottom:20px}}
  }}
</style>"""
ELS.append({'name': 'Slider', 'containerId': None, 'placement': 'body:after', 'content': {'type': None, 'html': SLIDER_CSS, 'valid': True},
            'breakpoints': {}, 'id': nid('stylesheet').replace('lp-pom-', 'lp-'), 'type': 'lp-stylesheet'})
SLIDER_JS = """ <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/slick-carousel@1.8.1/slick/slick.min.js"></script>
<script>
$(document).ready(function () {
  $(".testimonial-slider").slick({
    centerMode: true,
    centerPadding: "400px",   /* shows the cards either side of the active one */
    slidesToShow: 1,
    initialSlide: 1,
    dots: true,
    arrows: false,
    autoplay: true,
    autoplaySpeed: 5000,
    pauseOnHover: true,
    focusOnSelect: true,
    speed: 500,
    responsive: [{ breakpoint: 600, settings: { centerMode: false, centerPadding: "0px" } }]
  });
});
</script>"""
CONSENT_JS = """<script>
/* Form consent checkbox: required before the form can be submitted; stored in the hidden "consent" field. */
(function () {
  var TEXT = 'By submitting this form I acknowledge that contacting Venardi Zurada LLP, Attorneys at Law, through this website does not create an attorney-client relationship, and any information I send is not protected by attorney-client privilege.*';
  function init() {
    var form = document.getElementById('%s'); if (!form) return;
    var btn = document.getElementById('%s');
    var hidden = form.querySelector('input[name="consent"]');
    var wrap = document.createElement('label'); wrap.className = 'vz-consent';
    wrap.innerHTML = '<input type="checkbox" name="consent_box" aria-required="true"><span></span>';
    wrap.querySelector('span').textContent = TEXT;
    (form.querySelector('form') || form).appendChild(wrap);
    var box = wrap.querySelector('input');
    box.addEventListener('change', function () { if (hidden) hidden.value = box.checked ? 'Yes' : ''; wrap.classList.remove('vz-error'); });
    function guard(e) { if (!box.checked) { e.preventDefault(); e.stopImmediatePropagation(); wrap.classList.add('vz-error'); box.focus(); } }
    if (btn) btn.addEventListener('click', guard, true);
    form.addEventListener('submit', guard, true);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
</script>""" % (form_id, submit_id)
for nm, js in [('Slider', SLIDER_JS), ('Form Consent', CONSENT_JS)]:
    ELS.append({'name': nm, 'containerId': None, 'placement': 'body:after', 'content': {'type': None, 'html': js, 'valid': True},
                'breakpoints': {}, 'id': nid('script').replace('lp-pom-', 'lp-'), 'type': 'lp-script'})

# ================================================================== fit pass / write
if os.environ.get('FIT_ONLY'):
    json.dump(FIT_JOBS, open(ROOT + '/work/fit_jobs.json', 'w'))
    print('fit jobs', len(FIT_JOBS)); raise SystemExit

top = '%016x' % random.getrandbits(64); pg = '%016x' % random.getrandbits(64)
shutil.rmtree(OUT, ignore_errors=True)
root = f'{OUT}/{top}'; v = f'{root}/pages/{pg}/page_variants/a'; os.makedirs(v)
jw = lambda p, o: open(p, 'w').write(json.dumps(o, separators=(',', ':'), ensure_ascii=False))
jw(f'{root}/metadata.json', {'schema_version': '1.0', 'page_type': 'Page'})
jw(f'{root}/pages/{pg}/metadata.json', {'name': 'Oakland Personal Injury Lawyers - Venardi Zurada', 'champion_variant_id': 'a'})
jw(f'{root}/pages/{pg}/source.json', {'source_uuid': str(uuid.UUID(int=random.getrandbits(128), version=4))})
jw(f'{v}/elements.json', ELS)
tmpl = json.load(open(TEMPLATE_SETTINGS))
def fam(name, ws):
    names = {300: 'Light', 400: 'Regular', 500: 'Medium', 600: 'Semi-Bold', 700: 'Bold', 800: 'Extra-Bold', 900: 'Black'}
    out = []
    for w in ws:
        out.append({'name': 'regular' if w == 400 else str(w), 'fontWeight': w, 'fontStyle': 'normal', 'displayName': f'{name} {names[w]}'})
        out.append({'name': 'italic' if w == 400 else f'{w}italic', 'fontWeight': w, 'fontStyle': 'italic', 'displayName': f'{name} {names[w]} Italic'})
    return {'family': name, 'variants': out}
fonts = [f for f in tmpl['fonts'] if f['family'] == LATO] + [fam(RHD, [300, 400, 500, 600, 700, 800, 900]), fam(POP, [400, 500, 600, 700])]
jw(f'{v}/settings.json', {'defaultWidth': 760, 'showPageTransformBox': True, 'showSectionBoundaries': True,
                          'showPageSectionProtrusionWarnings': True, 'multipleBreakpointsEnabled': False, 'contentType': 'pageVariant',
                          'activeGoals': [{'type': 'form', 'url': '/fs', 'sortOrder': 1}], 'builderVersion': tmpl['builderVersion'], 'fonts': fonts,
                          'globalImageQuality': {'compressPng': False, 'value': 100}, 'refId': 1, 'hasLightbox': False,
                          'webFontsInUse': {LATO: ['regular', 'italic', '700'], RHD: ['700'], POP: ['700']}, 'noRobots': False,
                          'tabletBreakpointDisabled': True, 'webFontsExternalInUse': {}, 'multipleBreakpointsVisibility': True,
                          'lastTextStyle': {'color': {'r': 85, 'g': 85, 'b': 85, 'a': 1}, 'fontFamily': LATO, 'fontSize': 18,
                                            'fontWeight': 400, 'lineHeight': 27}})
jw(f'{v}/metadata.json', {'name': 'Variant A', 'title': 'Oakland Personal Injury Lawyers | Venardi Zurada',
                          'description': 'Bay Area personal injury and employment law firm. Over $100 million recovered for clients. Contact Venardi Zurada for a free consultation.',
                          'keywords': None, 'variant_id': 'a', 'variant_weight': 100, 'type': 'PageVariant',
                          'last_element_id': CNT[0], 'has_form': True, 'version': '4.2', 'template_id': None})
jw(f'{v}/attachments.json', {'uuids': []})
for f in ('javascripts.json', 'keywords.json', 'styles.json'): open(f'{v}/{f}', 'w').close()
# form confirmation sub-page copied from the reference export (same structure Unbounce produced)
ref = [d for d in os.listdir(REF_SUB)][0]
shutil.copytree(f'{REF_SUB}/{ref}', f'{v}/sub_pages/{"%016x" % random.getrandbits(64)}')
for k, A in ASSETS.items():
    d = f"{root}/assets/{A['asset']['uuid']}"; os.makedirs(d, exist_ok=True); shutil.copy(A['src'], f"{d}/{A['fname']}")
dst = f'{OUT}/oakland_personal_injury_lawyers.unbounce'
with tarfile.open(dst, 'w', format=tarfile.GNU_FORMAT) as t: t.add(root, arcname=top)
print('elements', len(ELS), 'assets', len(ASSETS), 'bytes', os.path.getsize(dst))
