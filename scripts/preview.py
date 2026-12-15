"""Approximate Unbounce Classic render of a variant (desktop or mobile) for visual QA.
Usage: preview.py <extracted_root> <outdir>"""
import json, sys, os, glob, html as H
root = os.path.abspath(sys.argv[1]); outdir = sys.argv[2]
var = glob.glob(f'{root}/*/pages/*/page_variants/a')[0]
assets = glob.glob(f'{root}/*/assets')[0]
E = json.load(open(f'{var}/elements.json'))
kids = {}
for e in E: kids.setdefault(e.get('containerId'), []).append(e)

def apath(a): return 'file://' + glob.glob(f"{assets}/{a['uuid']}/*")[0]
def rgba(c, op=100):
    c = c if len(c) == 6 else ''.join(ch * 2 for ch in c)
    return f'rgba({int(c[0:2],16)},{int(c[2:4],16)},{int(c[4:6],16)},{op/100})'

def form_html(e, mob):
    ps = {s['selector']: s for s in (e['breakpoints']['mobile']['publishedStyles'] if mob else e['publishedStyles'])}
    st = e['style']; g = e['geometry']['field']; out = '<form>'
    for f in e['content']['fields']:
        if f['type'] == 'hidden':
            out += f'<input type="hidden" name="{f["id"]}" id="{f["id"]}">'; continue
        c = ps[f'#container_{f["id"]}']; lab = ps[f'#label_{f["id"]}']
        inp = ps[f'.lp-pom-form-field .ub-input-item.single.form_elem_{f["id"]}']
        tag = (f'<textarea name="{f["id"]}" style="position:absolute;left:0;top:{inp["top"]}px;width:{inp["width"]}px;height:{inp["height"]}px;box-sizing:border-box"></textarea>'
               if f['type'] == 'textarea' else
               f'<input type="text" name="{f["id"]}" style="position:absolute;left:0;top:{inp["top"]}px;width:{inp["width"]}px;height:{inp["height"]}px;box-sizing:border-box">')
        out += (f'<div class="lp-pom-form-field" id="container_{f["id"]}" style="position:absolute;left:{c["left"]}px;top:{c["top"]}px;width:{c["width"]}px;height:{c["height"]}px">'
                f'<label class="main lp-form-label" id="label_{f["id"]}" style="position:absolute;left:0;top:0;font:{st["label"]["font"]["size"]}px/20px {st["label"]["font"].get("family", "Lato")};color:#{st["label"]["color"]}">{H.escape(f["name"])}</label>{tag}</div>')
    return out + '</form>'

def render(e, mob):
    g = e['geometry']; mg = e.get('breakpoints', {}).get('mobile', {}).get('geometry', {}) if mob else {}
    vis = mg.get('visible', g.get('visible', True)) if mob else g.get('visible', True)
    off = mg.get('offset', g['offset']) if mob else g['offset']
    size = dict(g['size']); size.update(mg.get('size', {}) if mob else {})
    st = e.get('style', {}); t = e['type']
    RULES.append(f"#{e['id']}{{position:absolute;left:{off['left']}px;top:{off['top']}px;width:{size['width']}px;"
                 f"{'' if t == 'lp-pom-text' else 'height:' + str(size['height']) + 'px;'}z-index:{g.get('zIndex', 1)};"
                 + ('display:none;' if not vis else '')
                 + (f"transform:scale({mg.get('scale')});transform-origin:0 0;" if mob and t == 'lp-pom-text' and mg.get('scale', 1) != 1 else '') + '}')
    css = ''
    cr = mg.get('cornerRadius', g.get('cornerRadius')) if mob else g.get('cornerRadius')
    if cr: css += f'border-radius:{cr}px;'
    eff = st.get('effect', {})
    if 'dropShadow' in eff.get('enabledTypes', []):
        css += f"box-shadow:0 {eff['offset']['top']}px {eff['blurRadius']}px {rgba(eff['color'], eff['opacity'])};"
    inner, tag, cls = '', 'div', 'lp-element ' + t + ' ' + e.get('customClassnames', '')
    if t == 'lp-pom-box':
        b = st['background']; css += f"background:{rgba(b['backgroundColor'], b.get('opacity', 100))};"
        if st.get('newBackground', {}).get('type') == 'image':
            css += f"background-image:url({apath(b['image'])});background-repeat:no-repeat;background-position:center center;"
            if b.get('imageStretched'): css += 'background-size:cover;'
    elif t == 'lp-pom-text':
        inner = e['content']['text']
    elif t == 'lp-code':
        inner = e['content']['html']
    elif t == 'lp-pom-image':
        tr = mg.get('transform', g['transform']) if mob else g['transform']
        inner = (f'<img src="{apath(e["content"]["asset"])}" alt="" style="position:absolute;left:{tr["offset"]["left"]}px;'
                 f'top:{tr["offset"]["top"]}px;width:{tr["size"]["width"]}px;height:{tr["size"]["height"]}px">')
        css += 'overflow:hidden;'
    elif t == 'lp-pom-button':
        up = st['up']; fs = (e['breakpoints']['mobile'].get('style', {}).get('fontSize') if mob else None) or st['fontSize']
        css += (f"position:absolute;background:{rgba(up['backgroundColor'])};color:#{up['color']};font-family:'{st['fontFamily']}';font-weight:{st['fontWeight']};"
                f"font-size:{fs}px;display:flex;align-items:center;justify-content:center;text-align:center;text-decoration:none;line-height:1.2;")
        inner = f'<span class="label">{H.escape(e["content"]["label"])}</span>'; tag = 'a'
    elif t == 'lp-pom-form':
        inner = form_html(e, mob)
    if not vis: css += 'display:none!important;'
    ch = ''.join(render(k, mob) for k in kids.get(e['id'], []))
    return f'<{tag} id="{e["id"]}" class="{cls}" style="{css}">{inner}{ch}</{tag}>'

def page(mob):
    RULES.clear()
    root_el = [e for e in E if e['type'] == 'lp-pom-root'][0]
    w = 320 if mob else root_el['geometry'].get('contentWidth', 1240); out = ''
    for b in kids['lp-pom-root']:
        if b['type'] != 'lp-pom-block': continue
        mbp = b['breakpoints']['mobile']
        h = mbp['geometry']['size']['height'] if mob else b['geometry']['size']['height']
        st = mbp['style'] if mob and 'newBackground' in mbp.get('style', {}) else b['style']
        bg = f"background-color:{rgba(st['background']['backgroundColor'])};"
        if st.get('newBackground', {}).get('type') == 'image':
            bg += f"background-image:url({apath(st['background']['image'])});background-repeat:no-repeat;background-position:center top;"
            if st['background'].get('imageStretched'): bg += 'background-size:100% auto;'
        inner = ''.join(render(k, mob) for k in kids.get(b['id'], []))
        out += (f'<div id="{b["id"]}" class="lp-element lp-pom-block" style="position:relative;height:{h}px;{bg}">'
                f'<div class="lp-pom-block-content" style="position:relative;margin:0 auto;width:{w}px;height:{h}px">{inner}</div></div>')
    heads = ''.join(e['content']['html'] for e in E if e['type'] == 'lp-stylesheet' and e.get('placement') == 'head')
    tail = ''.join(e['content']['html'] for e in E if e['type'] == 'lp-stylesheet' and e.get('placement') != 'head')
    tail += ''.join(e['content']['html'] for e in E if e['type'] == 'lp-script')
    base = '<style>body{margin:0} p,h1,h2,h3,ul{margin:0} .lp-pom-text{word-wrap:break-word} .lp-pom-text h1,.lp-pom-text h2,.lp-pom-text h3{line-height:1}</style>'
    base += '<style>' + ''.join(RULES) + '</style>'
    return f'<!doctype html><html><head><meta name="viewport" content="width=device-width">{base}{heads}</head><body><div id="lp-pom-root">{out}</div>{tail}</body></html>'

RULES = []
os.makedirs(outdir, exist_ok=True)
open(f'{outdir}/desktop.html', 'w').write(page(False))
open(f'{outdir}/mobile.html', 'w').write(page(True))
print('ok')
