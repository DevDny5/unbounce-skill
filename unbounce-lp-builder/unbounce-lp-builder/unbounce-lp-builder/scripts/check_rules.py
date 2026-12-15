#!/usr/bin/env python3
"""check_rules.py <extracted_root> : page width, side space, heading markup, forbidden CSS."""
import sys, json, glob, re
E = json.load(open(glob.glob(sys.argv[1] + '/**/page_variants/a/elements.json', recursive=True)[0]))
by = {e['id']: e for e in E}
P = [e for e in E if e['type'] == 'lp-pom-root'][0]['geometry']['contentWidth']
bad = []

def geo(e, mob):
    g = dict(e['geometry'])
    if mob: g.update(e.get('breakpoints', {}).get('mobile', {}).get('geometry', {}))
    return g

def span(e, mob):
    """(left, right) on the page, or None when hidden."""
    x, n = 0, e
    while n['type'] != 'lp-pom-block':
        g = geo(n, mob)
        if not g.get('visible', True): return None
        x += g['offset']['left']
        n = by.get(n['containerId'])
        if n is None: return None
    g = geo(e, mob)
    s = g.get('scale', 1) if mob and e['type'] == 'lp-pom-text' else 1
    return x, x + g['size']['width'] * s

for e in E:
    if e['type'] in ('lp-pom-root', 'lp-pom-block', 'lp-stylesheet', 'lp-script'): continue
    for mob, lo, hi, page in ((False, 20, P - 20, P), (True, 2.5, 317.5, 320)):
        r = span(e, mob)
        if not r: continue
        if e['type'] == 'lp-pom-box' and r[1] - r[0] >= page - 1: continue   # full-width wrapper
        if r[0] < lo - 0.5 or r[1] > hi + 0.5:
            bad.append(f"{'mobile ' if mob else 'desktop'} outside wrapper: {e['name']} {r[0]:.1f}-{r[1]:.1f}")

for e in E:
    if e['type'] == 'lp-pom-text':
        for tag, body in re.findall(r'<(h[1-6])\b[^>]*>(.*?)</\1>', e['content']['text'], re.S):
            if not re.search(r'<span[^>]*line-height', body): bad.append(f"{tag} without span line-height: {e['name']}")
    # slider text lives in Custom HTML, which has no style panel: its stylesheet is exempt
    if e['type'] in ('lp-stylesheet', 'lp-code') and 'slider' not in e['name'].lower():
        for css in re.findall(r'<style[^>]*>(.*?)</style>', e['content']['html'], re.S):
            for m in re.findall(r'(?<![-\w])(line-height|font-size)\s*:\s*([^;}!]+)', css):
                if m[1].strip() != '0': bad.append(f"CSS {m[0]}:{m[1].strip()} in {e['name']}")

print(f'page width {P}, content {P - 40}')
print('\n'.join(bad) if bad else 'OK')
sys.exit(1 if bad else 0)
