#!/usr/bin/env python3
"""Render a .unbounce file to desktop (1440) and mobile (355) screenshots straight from its elements.json.
usage: preview.py page.unbounce outdir   (needs: pip install playwright && playwright install chromium; fonts load from Google Fonts)"""
import json, os, re, sys, tarfile, tempfile, html as H
from playwright.sync_api import sync_playwright
PKG, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/'
os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp(); tarfile.open(PKG).extractall(TMP)
top = os.listdir(TMP)[0]; pk = TMP + '/'
els = json.load(open([os.path.join(r, 'elements.json') for r, d, f in os.walk(TMP) if 'elements.json' in f and 'sub_pages' not in r][0]))
by = {e['id']: e for e in els}
kids = {}
for e in els: kids.setdefault(e.get('containerId'), []).append(e)
# asset map: /assets/<uuid>/... -> file
amap = {}
ad = pk + top + '/assets/'
for u in (os.listdir(ad) if os.path.isdir(ad) else []):
    amap[u] = ad + u + '/' + os.listdir(ad + u)[0]
def aurl(a):
    u = a['uuid']; return 'file://' + amap[u]
fontcss = "@import url('https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,300;0,400;0,700;1,400;1,700&family=Red+Hat+Display:wght@400;500;600;700;800&family=Poppins:wght@500;600&display=swap');"
def px(v): return ('%gpx' % v)
def render(bp):
    mob = bp == 'm'
    geomcss = []
    cw = 320 if mob else 1240
    def geo(e):
        g = e['geometry']; 
        if mob:
            mg = e.get('breakpoints', {}).get('mobile', {}).get('geometry', {})
            g = json.loads(json.dumps(g)); 
            for k, v in mg.items():
                if isinstance(v, dict) and isinstance(g.get(k), dict): g[k].update(v)
                else: g[k] = v
        return g
    def mstyle(e):
        s = json.loads(json.dumps(e.get('style', {})))
        if mob:
            ms = e.get('breakpoints', {}).get('mobile', {}).get('style', {})
            for k, v in ms.items():
                if isinstance(v, dict) and isinstance(s.get(k), dict): s[k].update(v)
                else: s[k] = v
        return s
    def pos(e, g, extra=''):
        o = g.get('offset', {'left': 0, 'top': 0}); sz = g.get('size', {})
        st = 'position:absolute;left:%s;top:%s;' % (px(o['left']), px(o['top']))
        if 'width' in sz: st += 'width:%s;' % px(sz['width'])
        if 'height' in sz: st += 'height:%s;' % px(sz['height'])
        sc = g.get('scale', 1)
        if sc not in (1, 'fit', None): st += 'transform:scale(%s);transform-origin:0 0;' % sc
        if g.get('visible') is False: st += 'display:none;'
        geomcss.append('#%s{%s}' % (e['id'], extra + st + 'z-index:%s;' % g.get('zIndex', 1)))
        return ''
    def inner(e):
        return ''.join(node(c) for c in kids.get(e['id'], []))
    def node(e):
        t = e['type']; g = geo(e); st = mstyle(e); cls = e.get('customClassnames', '')
        if t == 'lp-pom-block': return ''
        if t == 'lp-pom-box':
            bg = st['background']; css = pos(e, g)
            if bg.get('opacity', 100) > 0: css += 'background:#%s;' % bg['backgroundColor']
            b = st.get('border', {})
            if b.get('style') == 'solid': css += 'border:%spx solid #%s;box-sizing:border-box;' % (b['width'], b['color'])
            r = g.get('cornerRadius') if not mob else (e['geometry'].get('cornerRadius'))
            if r: css += 'border-radius:%spx;' % r
            ef = st.get('effect', {})
            if 'dropShadow' in ef.get('enabledTypes', []):
                c = ef['color']; rr, gg, bb = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
                css += 'box-shadow:%spx %spx %spx rgba(%d,%d,%d,%s);' % (ef['offset']['left'], ef['offset']['top'], ef['blurRadius'], rr, gg, bb, ef['opacity'] / 100)
            return '<div id="%s" class="lp-pom-box %s" style="%s">%s</div>' % (e['id'], cls, css, inner(e))
        if t == 'lp-pom-text':
            return '<div id="%s" class="lp-pom-text %s" style="%s">%s</div>' % (e['id'], cls, pos(e, g), e['content']['text'])
        if t == 'lp-pom-image':
            a = e['content']['asset']; tr = g['transform']; r = g.get('cornerRadius')
            css = pos(e, g, 'overflow:hidden;' + ('border-radius:%spx;' % r if r else ''))
            return '<div id="%s" class="lp-pom-image %s" style="%s"><img alt="%s" src="%s" style="position:absolute;left:%spx;top:%spx;width:%spx;height:%spx;max-width:none"></div>' % (
                e['id'], cls, css, H.escape(e['content'].get('alt', '')), aurl(a), tr['offset']['left'], tr['offset']['top'], tr['size']['width'], tr['size']['height'])
        if t == 'lp-pom-button':
            s = e['style']; css = pos(e, g, 'background:#%s;color:#%s;border-radius:%spx;font-family:\'%s\';font-weight:%s;font-size:%spx;display:flex;align-items:center;justify-content:center;text-align:center;cursor:pointer;' % (
                s['up']['backgroundColor'], s['up']['color'], e['geometry']['cornerRadius'], s['fontFamily'], s['fontWeight'], s['fontSize']))
            return '<a id="%s" class="lp-pom-button %s" href="#" style="%s"><span class="label">%s</span></a>' % (e['id'], cls, css, H.escape(e['content']['label']))
        if t == 'lp-pom-form':
            ps = e['breakpoints']['mobile']['publishedStyles'] if mob else e['publishedStyles']
            fs = {f['id']: f for f in e['content']['fields']}
            out = ''
            for p in ps:
                sel = p['selector']; box = 'position:absolute;left:%spx;top:%spx;width:%spx;height:%spx;' % (p['left'], p['top'], p['width'], p['height'])
                m = re.match(r'#container_(\w+)', sel)
                if m: out += '<div style="%s"></div>' % box
                m = re.match(r'#label_(\w+)', sel)
                if m:
                    # label sits in container: find container offset
                    c = [q for q in ps if q['selector'] == '#container_' + m.group(1)][0]
                    out += '<div style="position:absolute;left:%spx;top:%spx;font:400 16px/20px Lato;color:#8a8a8a">%s*</div>' % (c['left'], c['top'], H.escape(fs[m.group(1)]['name']))
                m = re.match(r'\.lp-pom-form-field .*form_elem_(\w+)', sel)
                if m:
                    c = [q for q in ps if q['selector'] == '#container_' + m.group(1)][0]
                    out += '<div style="position:absolute;left:%spx;top:%spx;width:%spx;height:%spx;border:1px solid #cfcfcf;border-radius:8px;box-sizing:border-box;background:#fff"></div>' % (c['left'] + p['left'], c['top'] + p['top'], p['width'], p['height'])
            return '<div id="%s" class="lp-pom-form" style="%s">%s%s</div>' % (e['id'], pos(e, g), out, inner(e))
        if t == 'lp-code':
            return '<div id="%s" class="lp-code" style="%s">%s</div>' % (e['id'], pos(e, g), e['content']['html'])
        return ''
    body = ''
    for b in [x for x in els if x['type'] == 'lp-pom-block']:
        g = geo(b); st = mstyle(b)
        h = g['size']['height']; bgc = '#' + b['style']['background']['backgroundColor']
        geomcss.append('#%s{background:%s;}' % (b['id'], bgc))
        css = 'position:relative;width:100%%;height:%spx;' % h
        nb = st.get('newBackground', {})
        im = st.get('background', {}).get('image')
        if nb.get('type') == 'image' and im and im.get('uuid'):
            geomcss.append('#%s{background-image:url(%s);background-size:100%% 100%%;}' % (b['id'], aurl(im)))
        body += '<section id="%s" style="%s"><div style="position:absolute;left:50%%;margin-left:-%spx;width:%spx;height:%spx">%s</div></section>' % (b['id'], css, cw / 2, cw, h, inner(b))
    css = '<style>' + ''.join(geomcss) + '</style>' + ''.join(e['content']['html'] for e in els if e['type'] == 'lp-stylesheet')
    js = ''.join(e['content']['html'] for e in els if e['type'] == 'lp-script')
    return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>%s*{box-sizing:border-box}body{margin:0;background:#fff}.lp-pom-text{font-family:Lato}</style></head><body>%s%s%s</body></html>' % (fontcss, body, css, js)

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for bp, w in (('d', 1440), ('m', 355)):
            html = render(bp); open(OUT + 'preview_%s.html' % bp, 'w').write(html)
            pg = b.new_page(viewport={'width': w, 'height': 900})
            pg.goto('file://' + OUT + 'preview_%s.html' % bp); pg.wait_for_timeout(600)
            sw = pg.evaluate('document.documentElement.scrollWidth'); hh = pg.evaluate('document.documentElement.scrollHeight')
            print(bp, 'scrollWidth', sw, 'height', hh)
            pg.screenshot(path=OUT + 'preview_%s.png' % bp, full_page=True)
        b.close()
