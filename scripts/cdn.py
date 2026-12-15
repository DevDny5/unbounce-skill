"""Serve jQuery / Slick CDN URLs from local npm copies so the preview works offline."""
import os
N = os.environ.get('UB_NODE_MODULES', os.path.join(os.getcwd(), 'node', 'node_modules'))   # npm install jquery@3.6.0 slick-carousel@1.8.1
async def route(page):
    async def handle(r):
        u = r.request.url
        if 'code.jquery.com/jquery-3.6.0' in u:
            return await r.fulfill(path=f'{N}/jquery/dist/jquery.min.js', content_type='application/javascript')
        if 'slick-carousel@1.8.1/slick/' in u:
            f = u.split('slick-carousel@1.8.1/slick/')[1].split('?')[0]
            ct = 'text/css' if f.endswith('.css') else 'application/javascript' if f.endswith('.js') else None
            return await r.fulfill(path=f'{N}/slick-carousel/slick/{f}', content_type=ct)
        return await r.abort()
    await page.route('https://**/*', handle)
