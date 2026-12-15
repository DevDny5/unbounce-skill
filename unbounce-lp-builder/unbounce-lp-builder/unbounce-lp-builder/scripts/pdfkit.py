"""Helpers: export PDF vector drawings in a bbox to SVG; render clean backgrounds."""
import pymupdf as fitz


def _c(col):
    if col is None:
        return None
    if len(col) == 1:
        col = (col[0],) * 3
    return '#%02x%02x%02x' % tuple(round(v * 255) for v in col[:3])


def drawings_svg(pdf, bbox, out, tol=0.5, pad=0, exclude=None, only_fill=None):
    """Write every drawing fully inside bbox (x0,y0,x1,y1) as one SVG in local coords."""
    page = fitz.open(pdf)[0]
    x0, y0, x1, y1 = bbox
    paths = []
    for d in page.get_drawings():
        r = d['rect']
        if r.x0 < x0 - tol or r.y0 < y0 - tol or r.x1 > x1 + tol or r.y1 > y1 + tol:
            continue
        if exclude and exclude(d):
            continue
        fill = _c(d.get('fill'))
        if only_fill and fill not in only_fill:
            continue
        seg = []
        cur = None
        for it in d['items']:
            op = it[0]
            if op == 'l':
                a, b = it[1], it[2]
                if cur is None or (abs(cur.x - a.x) > 1e-3 or abs(cur.y - a.y) > 1e-3):
                    seg.append(f'M{a.x - x0 + pad:.2f} {a.y - y0 + pad:.2f}')
                seg.append(f'L{b.x - x0 + pad:.2f} {b.y - y0 + pad:.2f}')
                cur = b
            elif op == 'c':
                a, c1, c2, b = it[1:5]
                if cur is None or (abs(cur.x - a.x) > 1e-3 or abs(cur.y - a.y) > 1e-3):
                    seg.append(f'M{a.x - x0 + pad:.2f} {a.y - y0 + pad:.2f}')
                seg.append(f'C{c1.x - x0 + pad:.2f} {c1.y - y0 + pad:.2f} {c2.x - x0 + pad:.2f} {c2.y - y0 + pad:.2f} {b.x - x0 + pad:.2f} {b.y - y0 + pad:.2f}')
                cur = b
            elif op == 're':
                q = it[1]
                seg.append(f'M{q.x0 - x0 + pad:.2f} {q.y0 - y0 + pad:.2f}h{q.width:.2f}v{q.height:.2f}h{-q.width:.2f}Z')
                cur = None
            elif op == 'qu':
                q = it[1]
                pts = [q.ul, q.ur, q.lr, q.ll]
                seg.append('M' + 'L'.join(f'{p.x - x0 + pad:.2f} {p.y - y0 + pad:.2f}' for p in pts) + 'Z')
                cur = None
        if d.get('closePath'):
            seg.append('Z')
        attrs = []
        if d['type'] in ('f', 'fs') and fill:
            attrs.append(f'fill="{fill}"')
            if d.get('fill_opacity', 1) < 1:
                attrs.append(f'fill-opacity="{d["fill_opacity"]:.3f}"')
            if d.get('even_odd'):
                attrs.append('fill-rule="evenodd"')
        else:
            attrs.append('fill="none"')
        if d['type'] in ('s', 'fs') and d.get('color'):
            attrs.append(f'stroke="{_c(d["color"])}" stroke-width="{d.get("width") or 1:.2f}"')
            if d.get('lineCap'):
                lc = d['lineCap'][0] if isinstance(d['lineCap'], (list, tuple)) else d['lineCap']
                attrs.append(f'stroke-linecap="{["butt", "round", "square"][int(lc)]}"')
            if d.get('stroke_opacity', 1) < 1:
                attrs.append(f'stroke-opacity="{d["stroke_opacity"]:.3f}"')
        paths.append(f'<path d="{" ".join(seg)}" {" ".join(attrs)}/>')
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.2f} {h:.2f}">'
           + ''.join(paths) + '</svg>')
    open(out, 'w').write(svg)
    return len(paths)


def clean_render(pdf, clip, out, zoom=2, redact=(), delete_xrefs=(), jpg=True):
    """Render clip after removing text/vectors fully inside redact rects and deleting given images."""
    doc = fitz.open(pdf)
    page = doc[0]
    for r in redact:
        page.add_redact_annot(fitz.Rect(*r))
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                          graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                          text=fitz.PDF_REDACT_TEXT_REMOVE)
    for x in delete_xrefs:
        page.delete_image(x)
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(*clip), alpha=False)
    pix.save(out)
    return pix.width, pix.height
