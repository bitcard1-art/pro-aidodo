#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""키 목록(keys.tsv)과 언어별 번역(id→문자열 JSON)을 assets/i18n.js 사전에 채워 넣는다."""
import io, json, os, re, sys

KEYS = 'tools/i18n/keys.tsv'
DICT = 'assets/i18n.js'

def keys():
    rows = []
    for line in io.open(KEYS, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line:
            continue
        i, k = line.split('\t', 1)
        rows.append((int(i), k))
    return rows

def js(v):
    return json.dumps(v, ensure_ascii=False)

def apply(lang, trans):
    rows = keys()
    missing = [i for i, k in rows if str(i) not in trans]
    extra = [i for i in trans if i not in {str(r[0]) for r in rows}]
    if extra:
        print('  extra ids:', extra[:10])
    if missing:
        print('  MISSING ids (%d): %s' % (len(missing), missing[:20]))
    src = io.open(DICT, encoding='utf-8').read()
    marker = '/* %s-END */' % lang.upper()
    block_re = re.compile(r'(window\.AIDODO_I18N\.%s = \{(?:.|\n)*?)(/\* %s-END \*/)' % (lang, lang.upper()))
    m = block_re.search(src)
    assert m, 'block not found: ' + lang
    block = m.group(1)
    add = []
    for i, k in rows:
        v = trans.get(str(i))
        if v is None:
            continue
        if ('"%s":' % k.replace('"', '\\"')) in block:
            continue
        add.append('  %s: %s,' % (js(k), js(v)))
    if not add:
        print('%s: nothing to add' % lang)
        return
    new_block = block.rstrip() + '\n' + '\n'.join(add) + '\n'
    src = src[:m.start(1)] + new_block + src[m.end(1):]
    io.open(DICT, 'w', encoding='utf-8').write(src)
    print('%s: +%d entries' % (lang, len(add)))

if __name__ == '__main__':
    lang = sys.argv[1]
    trans = {}
    for p in sys.argv[2:]:
        trans.update(json.load(io.open(p, encoding='utf-8')))
    apply(lang, trans)
