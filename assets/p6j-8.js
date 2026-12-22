
/* 로그인 버튼 글자 라벨 — 좁은 화면(430px 이하)에서도 '로그인'을 유지한다 (T06) */
(function () {
  var host = document.getElementById('aidodoAccount');
  if (!host) return;
  var css = "@media (max-width:430px){:host([data-aidodo-site='pro']) .aw-btn{padding:0 6px;gap:3px;}" +
    ":host([data-aidodo-site='pro']) .aw-lbl{display:inline;font-size:12px;letter-spacing:0;}" +
    ":host([data-aidodo-site='pro']) .aw-ico{display:none;}" +
    ":host([data-aidodo-site='pro']) .aw-my{font-size:9px;padding:1px 4px;letter-spacing:0;}" +
    ":host([data-aidodo-site='pro']) .aw-av{width:18px;height:18px;font-size:9px;}}";
  var tries = 0;
  (function paint() {
    var root = host.shadowRoot;
    if (root && root.querySelector('.aw-root')) {
      if (!root.querySelector('style[data-pro-login-label]')) {
        var st = document.createElement('style');
        st.setAttribute('data-pro-login-label', '1');
        st.textContent = css;
        root.appendChild(st);
      }
      return;
    }
    if (tries++ < 80) setTimeout(paint, 100);
  })();
})();
/* AI 상담 위젯(cs.aidodo.kr) — 언어가 바뀌면 해당 언어로 다시 초기화한다 (버튼 라벨·응답 언어) */
(function () {
  document.addEventListener('aidodo:lang', function (e) {
    var lang = (e && e.detail && e.detail.lang) || (window.AIDODO_LANG ? window.AIDODO_LANG() : 'ko');
    var old = document.querySelector('[data-aidodo-cs]');
    if (old) old.remove();
    var sc = document.querySelector('script[src*="cs.aidodo.kr/widget.js"]');
    if (sc) sc.remove();
    try { window.__AIDODO_CS_WIDGET__ = false; window.AIDODOCS = null; } catch (err) {}
    var ns = document.createElement('script');
    ns.src = 'https://cs.aidodo.kr/widget.js?v=20261219foot1';
    ns.setAttribute('data-site', 'pro');
    ns.setAttribute('data-mobile-fab', 'hide');
    ns.setAttribute('data-lang', lang || 'ko');
    ns.defer = true;
    document.body.appendChild(ns);
  });
})();
