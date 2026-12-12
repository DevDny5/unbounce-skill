#!/usr/bin/env python3
"""Find where a provided asset sits in a design render (true x,y,w,h).
PDF image bboxes are unreliable (clips, transparent padding). Template-match instead.
usage: match_asset.py render.png asset.png x0 y0 x1 y1 minW maxW
Prints: score x y w h   (score > 0.98 is a reliable match; flat/transparent assets can false-match tiny sizes, so bound minW/maxW)"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); a = cv2.imread(sys.argv[2], cv2.IMREAD_UNCHANGED)
if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
x0, y0, x1, y1, lo, hi = map(int, sys.argv[3:9]); R = im[y0:y1, x0:x1]; best = None
for w in range(lo, hi + 1):
    h = round(a.shape[0] * w / a.shape[1]); s = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    if s.shape[0] > R.shape[0] or s.shape[1] > R.shape[1]: continue
    res = cv2.matchTemplate(R, s[:, :, :3], cv2.TM_CCORR_NORMED, mask=(s[:, :, 3] > 200).astype(np.uint8) * 255)
    res[~np.isfinite(res)] = 0; _, mx, _, loc = cv2.minMaxLoc(res)
    if best is None or mx > best[0]: best = (round(float(mx), 4), loc[0] + x0, loc[1] + y0, w, h)
print(*best)
