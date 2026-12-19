/* ============================================================================
   AIDODO PRO · pro.aidodo.kr — 5개국어 (한국어 · English · Tiếng Việt · 日本語 · 中文)
   ----------------------------------------------------------------------------
   · 원문은 index.html의 한국어입니다. 사전 키 = 한국어 원문(공백 정규화).
   · 페이지 안의 텍스트 노드/속성(placeholder·aria-label·title·alt)을 훑어
     사전에 있는 것만 바꿔 넣고, 언어를 바꾸면 기록해 둔 원문에서 다시 그립니다.
   · ?lang=ko|en|vi|ja|zh → localStorage('aidodo.lang') → 브라우저 언어 순으로 결정.
   · 화면 안에서 만드는 문구(데모·미리보기·신청 결과)는 AIDODO_T / AIDODO_T2로
     번역하고, 언어가 바뀌면 'aidodo:lang' 이벤트로 다시 그립니다.
============================================================================ */
window.AIDODO_I18N = window.AIDODO_I18N || {};

/* ---------------------------------------------------------------- EN */
/* AIDODO_I18N.en — assets/lang/en.js 에서 불러옴 */

/* ---------------------------------------------------------------- VI */
/* AIDODO_I18N.vi — assets/lang/vi.js 에서 불러옴 */

/* ---------------------------------------------------------------- JA */
/* AIDODO_I18N.ja — assets/lang/ja.js 에서 불러옴 */

/* ---------------------------------------------------------------- ZH */
/* AIDODO_I18N.zh — assets/lang/zh.js 에서 불러옴 */

/* ================================ 엔진 ================================ */
(function () {
  'use strict';

  var D = window.AIDODO_I18N || {};
  var LANGS = ['ko', 'en', 'vi', 'ja', 'zh'];
  var HTML_LANG = { ko: 'ko', en: 'en', vi: 'vi', ja: 'ja', zh: 'zh-Hans' };
  var OL = { ko: 'ko_KR', en: 'en_US', vi: 'vi_VN', ja: 'ja_JP', zh: 'zh_CN' };
  var STORE = 'aidodo.lang';
  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];
  var SKIP = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEXTAREA: 1, CODE: 1, PRE: 1, SELECT: 0 };
  var HANGUL = /[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]/;

  /* ---------- 언어 결정 ---------- */
  function pick() {
    var q = '';
    try { q = (new URLSearchParams(location.search).get('lang') || '').toLowerCase(); } catch (e) {}
    if (q === 'kr' || q === 'ko') return 'ko';
    if (LANGS.indexOf(q) >= 0) return q;
    try {
      var s = (localStorage.getItem(STORE) || '').toLowerCase();
      if (LANGS.indexOf(s) >= 0) return s;
    } catch (e) {}
    var n = (navigator.language || navigator.userLanguage || 'ko').toLowerCase();
    var p = n.split('-')[0];
    if (p === 'zh') return 'zh';
    if (LANGS.indexOf(p) >= 0) return p;
    return 'ko';
  }

  var lang = pick();
  try { document.documentElement.setAttribute('lang', HTML_LANG[lang]); } catch (e) {}
  var dictReady = { ko: true };
  var domReady = false;
  var booted = false;

  function hasDict(l) {
    if (l === 'ko') return true;
    if (dictReady[l]) return true;
    var d = (window.AIDODO_I18N || {})[l];
    if (d && Object.keys(d).length > 1) { dictReady[l] = true; return true; }
    return false;
  }

  function loadDict(l, cb) {
    if (hasDict(l)) { cb(); return; }
    var s = document.createElement('script');
    s.src = 'assets/lang/' + l + '.js?v=20261219opentest';
    s.async = false;
    var done = false;
    function fin() {
      if (done) return;
      done = true;
      dictReady[l] = true;
      cb();
    }
    s.onload = fin;
    s.onerror = function () { dictReady[l] = false; cb(); };
    document.head.appendChild(s);
  }
  /* 첫 페인트 전에 한국어가 잠깐 보이는 것을 막는다(실패해도 1.5초 뒤 해제) */
  if (lang !== 'ko') {
    try { document.documentElement.classList.add('i18n-hide'); } catch (e) {}
  }

  function norm(s) { return String(s).replace(/\s+/g, ' ').trim(); }

  function t(key) {
    if (key == null) return '';
    if (lang === 'ko') return key;
    var d = D[lang];
    if (d && Object.prototype.hasOwnProperty.call(d, key)) return d[key];
    var e = D.en;
    if (e && Object.prototype.hasOwnProperty.call(e, key)) return e[key];
    return key;
  }
  function t2(key, vars) {
    var s = t(key);
    if (vars) {
      for (var k in vars) {
        if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.split('{' + k + '}').join(String(vars[k]));
      }
    }
    return s;
  }

  /* ---------- DOM 기록/렌더 ---------- */
  function splitWs(s) {
    var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s);
    return m ? [m[1], m[2], m[3]] : ['', s, ''];
  }

  function scanText(root) {
    if (!root || !document.createTreeWalker) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        var tag = p.nodeName ? p.nodeName.toUpperCase() : '';
        if (SKIP[tag]) return NodeFilter.FILTER_REJECT;
        if (p.closest && p.closest('[data-i18n-skip]')) return NodeFilter.FILTER_REJECT;
        return HANGUL.test(n.nodeValue || '') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    }, false);
    var node;
    while ((node = walker.nextNode())) {
      if (node.__i18n) continue;
      var parts = splitWs(node.nodeValue);
      var key = norm(parts[1]);
      if (!key) continue;
      node.__i18n = { key: key, pre: parts[0], post: parts[2] };
    }
  }

  function scanAttrs(root) {
    var all = root.querySelectorAll ? root.querySelectorAll('*') : [];
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el.closest && el.closest('[data-i18n-skip]')) continue;
      for (var a = 0; a < ATTRS.length; a++) {
        var v = el.getAttribute(ATTRS[a]);
        if (!v || !HANGUL.test(v)) continue;
        if (!el.__i18nAttr) el.__i18nAttr = {};
        if (el.__i18nAttr[ATTRS[a]]) continue;
        el.__i18nAttr[ATTRS[a]] = norm(v);
        if (!el.__i18nAttrList) el.__i18nAttrList = [];
        el.__i18nAttrList.push(ATTRS[a]);
      }
    }
  }

  function scan(root) {
    scanText(root);
    scanAttrs(root);
  }

  function render() {
    var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
    var node;
    while ((node = walker.nextNode())) {
      if (node.__i18n) node.nodeValue = node.__i18n.pre + t(node.__i18n.key) + node.__i18n.post;
    }
    var els = document.querySelectorAll('*');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el.__i18nAttrList) continue;
      for (var j = 0; j < el.__i18nAttrList.length; j++) {
        var a = el.__i18nAttrList[j];
        el.setAttribute(a, t(el.__i18nAttr[a]));
      }
    }
  }

  /* ---------- head 메타 ---------- */
  function meta() {
    var m = (D[lang] || {}).__meta;
    return m && m.title ? m : ((D.en || {}).__meta || null);
  }
  function currentView() {
    var v = document.querySelector('.view[data-view]:not([hidden])');
    return v ? v.getAttribute('data-view') : 'market';
  }
  function setNamed(selector, attr, value) {
    if (!value) return;
    var el = document.querySelector(selector);
    if (el) el.setAttribute(attr, value);
  }
  function applyMeta() {
    if (lang === 'ko') return; /* 한국어는 index.html 원문이 그대로 정답 */
    var m = meta();
    var view = currentView();
    if (m) {
      if (m.title && m.title[view]) document.title = m.title[view];
      setNamed('meta[name="description"]', 'content', m.desc);
      setNamed('meta[property="og:title"]', 'content', m.ogTitle);
      setNamed('meta[name="twitter:title"]', 'content', m.ogTitle);
      setNamed('meta[property="og:description"]', 'content', m.ogDesc);
      setNamed('meta[name="twitter:description"]', 'content', m.ogDesc);
    }
    var ogLoc = document.querySelector('meta[property="og:locale"]');
    if (ogLoc) ogLoc.setAttribute('content', OL[lang] || 'ko_KR');
    var ld = document.querySelector('script[type="application/ld+json"]');
    if (ld) {
      try {
        var data = JSON.parse(ld.textContent);
        data.inLanguage = HTML_LANG[lang];
        ld.textContent = JSON.stringify(data, null, 2);
      } catch (e) {}
    }
  }

  /* ---------- 언어 전환 UI ---------- */
  function syncUI() {
    var btns = document.querySelectorAll('.lang-switch [data-lang]');
    for (var i = 0; i < btns.length; i++) {
      var on = btns[i].getAttribute('data-lang') === lang;
      btns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      btns[i].classList.toggle('is-on', on);
    }
    var sel = document.getElementById('langSelect');
    if (sel) sel.value = lang;
    var code = document.getElementById('langCode');
    if (code) code.textContent = lang.toUpperCase();
  }

  function setLang(next) {
    if (LANGS.indexOf(next) < 0) next = 'ko';
    if (next === lang) { syncUI(); return; }
    if (!hasDict(next)) {
      try { document.documentElement.classList.add('i18n-hide'); } catch (e) {}
      loadDict(next, function () {
        try { document.documentElement.classList.remove('i18n-hide'); } catch (e) {}
        applyLang(next);
      });
      return;
    }
    applyLang(next);
  }

  function applyLang(next) {
    lang = next;
    try { localStorage.setItem(STORE, lang); } catch (e) {}
    document.documentElement.setAttribute('lang', HTML_LANG[lang]);
    try {
      var u = new URL(location.href);
      if (lang === 'ko') u.searchParams.delete('lang');
      else u.searchParams.set('lang', lang);
      history.replaceState(null, '', u.pathname + (u.search || '') + (u.hash || ''));
    } catch (e) {}
    syncUI();
    scan(document.body);
    scanAttrs(document);
    render();
    applyMeta();
    try {
      document.dispatchEvent(new CustomEvent('aidodo:lang', { detail: { lang: lang } }));
    } catch (e) {}
  }

  function wire() {
    var btns = document.querySelectorAll('.lang-switch [data-lang]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].addEventListener('click', function () {
        setLang(this.getAttribute('data-lang'));
      });
    }
    var sel = document.getElementById('langSelect');
    if (sel) sel.addEventListener('change', function () { setLang(this.value); });
  }

  /* ---------- 공개 API ---------- */
  window.AIDODO_T = t;
  window.AIDODO_T2 = t2;
  window.AIDODO_LANG = function () { return lang; };
  window.AIDODO_SET_LANG = setLang;
  window.AIDODO_TITLE = function (view) {
    if (lang === 'ko') return null;
    var m = meta();
    return (m && m.title && m.title[view]) || null;
  };

  /* ---------- 시작 ---------- */
  function boot() {
    if (booted) return;
    booted = true;
    document.documentElement.setAttribute('lang', HTML_LANG[lang]);
    scan(document.body);
    scanAttrs(document);
    render();
    syncUI();
    wire();
    applyMeta();
    document.documentElement.classList.remove('i18n-hide');
    document.addEventListener('aidodo:lang', applyMeta);
    if (lang !== 'ko') {
      try { document.dispatchEvent(new CustomEvent('aidodo:lang', { detail: { lang: lang } })); } catch (e) {}
    }
  }

  function maybeBoot() {
    if (booted || !domReady) return;
    if (!hasDict(lang)) return;
    boot();
  }

  if (lang !== 'ko' && !hasDict(lang)) loadDict(lang, function () { maybeBoot(); });
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { domReady = true; maybeBoot(); });
  } else {
    domReady = true;
    maybeBoot();
  }
  setTimeout(function () {
    try { document.documentElement.classList.remove('i18n-hide'); } catch (e) {}
  }, 1500);
})();
