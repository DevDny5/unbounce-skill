"""Screenshot previews and check horizontal overflow + sticky header.
Usage: qa.py <preview_dir>   (preview_dir holds desktop.html / mobile.html from preview.py)"""
import asyncio, json, sys, os
from playwright.async_api import async_playwright
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cdn import route
from PIL import Image
P = os.path.abspath(sys.argv[1])

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, w in [('desktop', 1440), ('mobile', 355)]:
            pg = await b.new_page(viewport={'width': w, 'height': 900}); await route(pg)
            await pg.goto(f'file://{P}/{name}.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(700)
            await pg.add_style_tag(content='*{transition:none!important}')
            await pg.screenshot(path=f'{P}/{name}.png', full_page=True)
            res[name + '_height'] = await pg.evaluate('document.documentElement.scrollHeight')
            await pg.close()
        for name, w in [('desktop', 1920), ('desktop', 1440), ('desktop', 1280), ('mobile', 355), ('mobile', 320), ('mobile', 390)]:
            pg = await b.new_page(viewport={'width': w, 'height': 900}); await route(pg)
            await pg.goto(f'file://{P}/{name}.html'); await pg.wait_for_timeout(400)
            sw = await pg.evaluate('Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)')
            # what would overflow without the overflow-x safety net?
            raw = await pg.evaluate("""() => { document.documentElement.style.overflowX='visible'; document.body.style.overflowX='visible';
                 const s=document.createElement('style'); s.textContent='html,body{overflow-x:visible!important}'; document.head.appendChild(s);
                 return document.documentElement.scrollWidth; }""")
            await pg.evaluate('window.scrollTo(0, 2500)'); await pg.wait_for_timeout(100)
            hdr = await pg.evaluate("document.querySelector('.lp-pom-block .lp-pom-box').getBoundingClientRect().top")
            res[f'{name}@{w}'] = {'scrollWidth': sw, 'rawScrollWidth': raw, 'headerTopAfterScroll': hdr}
            await pg.close()
        await b.close()
    print(json.dumps(res, indent=1))

asyncio.run(main())
