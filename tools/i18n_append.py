#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한국어 키 → 번역 매핑(JSON)을 assets/lang/*.js 뒤에 덧붙인다. (키를 직접 지정하는 방식)"""
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['en', 'ja', 'zh', 'vi']
path = sys.argv[1]
tr = json.load(io.open(path, encoding='utf-8'))


def esc(v):
    return json.dumps(v, ensure_ascii=False)


for lang in LANGS:
    p = os.path.join(ROOT, 'assets/lang/%s.js' % lang)
    src = io.open(p, encoding='utf-8').read()
    have = set(json.loads(m.group(1)) for m in re.finditer(r'\n  ("(?:[^"\\]|\\.)*"): ', src))
    lines = []
    for k, v in tr.items():
        if k in have:
            continue
        if lang not in v:
            raise SystemExit('missing %s for %s' % (lang, k))
        lines.append('  %s: %s,' % (esc(k), esc(v[lang])))
    if not lines:
        print(lang, 'nothing')
        continue
    body = src.rstrip()
    assert body.endswith('};')
    io.open(p, 'w', encoding='utf-8').write(body[:-2].rstrip() + '\n' + '\n'.join(lines) + '\n};\n')
    print(lang, '+%d' % len(lines))
