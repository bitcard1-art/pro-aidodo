#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index.html 안의 한국어 문자열(텍스트 노드·속성·T()/TV() 리터럴) 중
assets/lang/*.js 사전에 없는 키를 찾아낸다. 사전 키 = 공백 정규화한 한국어 원문."""
import html as htmlmod
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'index.html')
LANGS = ['en', 'ja', 'vi', 'zh']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def strip_tags(html):
    html = re.sub(r'<script\b.*?</script>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<style\b.*?</style>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<noscript\b.*?</noscript>', ' ', html, flags=re.S | re.I)
    html = re.sub(r'<!--.*?-->', ' ', html, flags=re.S)
    return html


def keys_from_html(html):
    body = strip_tags(html)
    out = set()
    # 텍스트 노드
    for chunk in re.split(r'<[^>]+>', body):
        if HANGUL.search(chunk):
            k = norm(htmlmod.unescape(chunk))
            if k:
                out.add(k)
    # 속성(placeholder/aria-label/title/alt)
    for m in re.finditer(r'(?:placeholder|aria-label|title|alt)\s*=\s*"([^"]*)"', body):
        v = htmlmod.unescape(m.group(1))
        if HANGUL.search(v):
            out.add(norm(v))
    return out


def keys_from_js(html):
    out = set()
    for m in re.finditer(r"\bT(?:V)?\(\s*'((?:[^'\\]|\\.)*)'", html):
        v = m.group(1).encode().decode('unicode_escape') if '\\' in m.group(1) else m.group(1)
        if HANGUL.search(v):
            out.add(norm(v))
    for m in re.finditer(r"\bT(?:V)?\(\s*\"((?:[^\"\\]|\\.)*)\"", html):
        v = m.group(1)
        if HANGUL.search(v):
            out.add(norm(v))
    # option/legend 등 JS로 만든 라벨은 위 정규식으로 충분
    return out


def dict_keys(lang):
    src = io.open(os.path.join(ROOT, 'assets/lang/%s.js' % lang), encoding='utf-8').read()
    keys = set()
    for m in re.finditer(r'\n  ("(?:[^"\\]|\\.)*"): ', src):
        keys.add(json.loads(m.group(1)))
    return keys


def main():
    html = io.open(HTML, encoding='utf-8').read()
    ko = keys_from_html(html) | keys_from_js(html)
    missing = {}
    for lang in LANGS:
        d = dict_keys(lang)
        missing[lang] = sorted(ko - d)
    print('한국어 키 후보: %d' % len(ko))
    for lang in LANGS:
        print('%s 누락: %d' % (lang, len(missing[lang])))
    base = set(missing['en'])
    for lang in LANGS[1:]:
        diff = set(missing[lang]) ^ base
        if diff:
            print('  (%s 와 en 의 차이 %d개)' % (lang, len(diff)))
    out = os.path.join(ROOT, 'tools/i18n/missing_keys.json')
    io.open(out, 'w', encoding='utf-8').write(json.dumps(sorted(ko), ensure_ascii=False, indent=1))
    print('전체 키 목록:', out)
    for k in sorted(missing['en']):
        print('  -', k[:120])


if __name__ == '__main__':
    main()
