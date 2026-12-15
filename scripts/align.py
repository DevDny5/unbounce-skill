"""Per-element ink offsets between the design render and the build render (flags anything over 2px).
Usage: align.py <preview_dir> <design_desktop.png> <design_mobile.png>
Render the design PDFs at 1:1 first: pdftoppm -r 72 -png design.pdf out.
Flags on text over photos or next to other ink are often artifacts: confirm with a zoomed side-by-side."""
import os
import asyncio, json, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cdn import route

async def rects(name, w):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': w, 'height': 900}); await route(pg)
        await pg.goto(f'file://{PREV}/{name}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
        r = await pg.evaluate("""() => [...document.querySelectorAll('.lp-pom-text,.lp-pom-image,.lp-pom-button')].filter(e=>getComputedStyle(e).display!=='none')
            .map(e => { const r = e.getBoundingClientRect(); return [e.id, r.left, r.top + scrollY, r.width, r.height, (e.innerText||'').slice(0,28)]; })""")
        await b.close(); return r

def ink(img, x0, y0, x1, y1):
    sub = img[max(0, y0):y1, max(0, x0):x1].astype(int)
    if sub.size == 0: return None
    bg = np.median(sub.reshape(-1, 3), axis=0)
    mask = np.abs(sub - bg).sum(-1) > 90
    ys, xs = np.where(mask)
    if len(ys) < 4: return None
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max())

def run(name, w, design):
    R = asyncio.run(rects(name, w))
    A = np.array(Image.open(f'{PREV}/{name}.png').convert('RGB'))
    D = np.array(Image.open(design).convert('RGB'))
    bad = 0
    for eid, x, y, ww, hh, t in R:
        pad = 14
        box = (int(x) - 2, int(y) - pad, int(x + ww) + 2, int(y + hh) + pad)
        a = ink(A, *box); d = ink(D, *box)
        if not a or not d: continue
        dy = a[1] - d[1]; dx = a[0] - d[0]; dh = (a[3] - a[1]) - (d[3] - d[1])
        flag = abs(dy) > 2 or abs(dx) > 2
        if flag:
            bad += 1
            print(f'{name:7} {eid:20} dx={dx:+4d} dy={dy:+4d} dh={dh:+4d}  {t!r}')
    print(name, 'elements checked', len(R), 'over 2px', bad)

PREV = os.path.abspath(sys.argv[1])
run('desktop', 1440, sys.argv[2])
run('mobile', 355, sys.argv[3])
