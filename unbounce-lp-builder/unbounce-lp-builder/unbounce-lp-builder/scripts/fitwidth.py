"""Given text jobs (font, size, weight, italic, letterSpacing, design lines), find the box width
that reproduces the design's line breaks exactly. Usage: fitwidth.py jobs.json out.json"""
import asyncio, json, sys
from playwright.async_api import async_playwright

JS = """(jobs) => {
  const c = document.createElement('canvas').getContext('2d');
  const out = {};
  for (const j of jobs) {
    c.font = `${j.italic ? 'italic ' : ''}${j.weight} ${j.size}px "${j.font}"`;
    try { c.letterSpacing = (j.ls || 0) + 'px'; } catch (e) {}
    const w = s => c.measureText(s).width;
    let maxW = 0, minOver = 1e9;
    for (const para of j.paras) {
      for (let i = 0; i < para.length; i++) {
        const line = para[i].trim();
        maxW = Math.max(maxW, w(line));
        if (i < para.length - 1) {
          let nxt = para[i + 1].trim().split(/\\s+/)[0];
          const hy = nxt.indexOf('-'); if (hy > 0 && hy < nxt.length - 1) nxt = nxt.slice(0, hy + 1);   // browsers may break after a hyphen
          minOver = Math.min(minOver, w(line + ' ' + nxt));
        }
      }
    }
    out[j.key] = {maxW, minOver};
  }
  return out;
}"""


async def main(src, dst):
    jobs = json.load(open(src))
    fams = sorted({(j['font'], j['weight'], j['italic']) for j in jobs})
    probe = ''.join(f'<span style="font-family:\'{f}\';font-weight:{w};font-style:{"italic" if it else "normal"}">x</span>' for f, w, it in fams)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        await pg.set_content(f'<html><body>{probe}</body></html>')
        await pg.evaluate('document.fonts.ready')
        res = await pg.evaluate(JS, jobs)
        await b.close()
    json.dump(res, open(dst, 'w'), indent=1)


asyncio.run(main(sys.argv[1], sys.argv[2]))
