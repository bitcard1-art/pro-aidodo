#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index.html의 한국어 원문(텍스트 노드 · 속성 · JS T() 키)을 뽑아
assets/i18n.js 사전과 대조한다.  usage: python3 tools/i18n_keys.py [--write keys.json]"""
import io, json, re, sys
from html.parser import HTMLParser

SRC = 'index.html'
DICT = 'assets/i18n.js'
HANGUL = re.compile(r'[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]')
ATTRS = {'placeholder', 'aria-label', 'title', 'alt'}
SKIP_TAGS = {'script', 'style', 'noscript', 'textarea'}

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.texts = []
        self.attrs = []
    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
        for k, v in attrs:
            if v and k in ATTRS and HANGUL.search(v):
                self.attrs.append(norm(v))
    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if self.skip:
            return
        if HANGUL.search(data):
            n = norm(data)
            if n:
                self.texts.append(n)

html = io.open(SRC, encoding='utf-8').read()
p = P(); p.feed(html)

# JS 쪽 번역 키: T("...") / TV("...") / T2("...")
js_keys = []
for m in re.finditer(r'\b(?:T|TV|T2)\(\s*(["\'])((?:(?!\1).)*)\1', html):
    v = m.group(2)
    if HANGUL.search(v):
        js_keys.append(norm(v))

keys = {}
for k in p.texts + p.attrs + js_keys:
    keys[k] = keys.get(k, 0) + 1

dict_src = io.open(DICT, encoding='utf-8').read()
def lang_block(lang):
    m = re.search(r'window\.AIDODO_I18N\.%s = \{(.*?)\n/\* %s-END \*/' % (lang, lang.upper()), dict_src, re.S)
    return m.group(1) if m else ''

have = {}
for lang in ('en', 'vi', 'ja', 'zh'):
    block = lang_block(lang)
    have[lang] = set(re.findall(r'^\s*"((?:[^"\\]|\\.)*)"\s*:', block, re.M))

allkeys = sorted(keys, key=lambda k: (-keys[k], k))
missing = {l: [k for k in allkeys if k not in have[l]] for l in have}

print('unique keys:', len(allkeys))
for l in ('en', 'vi', 'ja', 'zh'):
    print('  %-2s  have %4d  missing %4d' % (l, len(have[l]), len(missing[l])))

if '--write' in sys.argv:
    out = sys.argv[sys.argv.index('--write') + 1]
    io.open(out, 'w', encoding='utf-8').write(json.dumps(allkeys, ensure_ascii=False, indent=0))
    print('wrote', out)

if '--list' in sys.argv:
    for k in allkeys:
        print('%3d  %s' % (keys[k], k))
