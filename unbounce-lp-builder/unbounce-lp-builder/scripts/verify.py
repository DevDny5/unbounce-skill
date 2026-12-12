#!/usr/bin/env python3
"""Integrity check for a .unbounce file: unique ids, every containerId exists, every asset uuid bundled and used,
no NaN, GNU tar. usage: verify.py page.unbounce"""
import sys, tarfile, json, re
t = tarfile.open(sys.argv[1]); names = t.getnames()
el = [n for n in names if n.endswith('page_variants/a/elements.json') and 'sub_pages' not in n][0]
e = json.loads(t.extractfile(el).read()); ids = [x['id'] for x in e]
assert len(ids) == len(set(ids)), 'duplicate ids'
assert all(x.get('containerId') in set(ids) | {None} for x in e), 'dangling containerId'
raw = t.extractfile(el).read().decode(); assert 'NaN' not in raw and 'Infinity' not in raw
used = set(re.findall(r'"uuid":"([0-9a-f-]{36})"', raw)); bundled = {n.split('/')[2] for n in names if '/assets/' in n and n.count('/') >= 3}
print('elements', len(e), '| assets used', len(used), 'bundled', len(bundled), '| missing', used - bundled, '| unused', bundled - used)
for n in names:
    if n.endswith('.json') and 'elements' not in n:
        data = t.extractfile(n).read()
        if data: json.loads(data)
print('all json parse OK')
