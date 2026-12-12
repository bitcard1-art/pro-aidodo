#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""새 한국어 키(todo_keys.json) + 번역(tr_a/b/c.json)을 assets/lang/*.js 사전 뒤에 덧붙인다."""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['en', 'ja', 'zh', 'vi']

keys = json.load(io.open(os.path.join(ROOT, 'tools/i18n/todo_keys.json'), encoding='utf-8'))
tr = {}
for name in ('tr_a.json', 'tr_b.json', 'tr_c.json'):
    tr.update(json.load(io.open(os.path.join(ROOT, 'tools/i18n', name), encoding='utf-8')))
# 추가 키
tr[str(len(keys))] = {'en': 'badge', 'ja': 'バッジ', 'zh': '徽章', 'vi': 'huy hiệu'}
keys.append('배지')

missing = [i for i in range(len(keys)) if str(i) not in tr]
assert not missing, missing


def esc(v):
    return json.dumps(v, ensure_ascii=False)


for lang in LANGS:
    p = os.path.join(ROOT, 'assets/lang/%s.js' % lang)
    src = io.open(p, encoding='utf-8').read()
    have = set(json.loads(m.group(1)) for m in re.finditer(r'\n  ("(?:[^"\\]|\\.)*"): ', src))
    lines = []
    for i, k in enumerate(keys):
        if k in have:
            continue
        lines.append('  %s: %s,' % (esc(k), esc(tr[str(i)][lang])))
    if not lines:
        print(lang, 'nothing to add')
        continue
    body = src.rstrip()
    assert body.endswith('};'), lang
    body = body[:-2].rstrip() + '\n' + '\n'.join(lines) + '\n};\n'
    io.open(p, 'w', encoding='utf-8').write(body)
    print(lang, '+%d' % len(lines))
