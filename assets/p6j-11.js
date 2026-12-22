
/* ============ 입점 자격 문의 · mailto 가드 ============
 * 앱(Android WebView)에는 메일 앱이 없어 mailto: 를 누르면 화면이 멈춘다.
 * 1) 앱 안에서는 mailto: 클릭을 막고 주소와 내용을 복사해 안내한다. (PC 브라우저는 그대로 메일 앱)
 * 2) 「입점 자격」의 문의 버튼은 메일 대신 AI 상담(도리) 창을 연다.
 */
(function () {
  'use strict';
  var MAIL = 'godori@aidodo.kr';
  var ua = navigator.userAgent || '';
  var inApp = !!window.AIDODO_NATIVE || /;\s*wv\b|\bwv\)/i.test(ua);

  function toast(msg, ok) {
    if (typeof window.AIDODO_TOAST === 'function') { window.AIDODO_TOAST(msg, ok); return; }
    try { window.alert(msg); } catch (e) {}
  }
  function legacyCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:-1000px;left:-1000px;opacity:0';
      document.body.appendChild(ta);
      ta.select();
      try { ta.setSelectionRange(0, ta.value.length); } catch (e) {}
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return !!ok;
    } catch (e) { return false; }
  }
  function copyText(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () { return legacyCopy(text); });
    }
    return Promise.resolve(legacyCopy(text));
  }

  /* 앱 안에서만 mailto 를 가로챈다. (PC 브라우저는 메일 앱을 그대로 쓴다) */
  window.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href^="mailto:"]') : null;
    if (!a || !inApp) return;
    var href = a.getAttribute('href') || '';
    var addr = href.replace(/^mailto:/i, '').split('?')[0] || MAIL;
    e.preventDefault();
    e.stopPropagation();
    copyText(addr).then(function (ok) {
      toast((ok ? '메일 주소를 복사했습니다 — ' : '메일 주소 — ') + addr + (ok ? '. 메일 앱에서 붙여넣어 보내 주세요.' : ' (앱에서는 메일 앱이 열리지 않습니다)'), ok);
    });
  }, true);

  /* 다른 스크립트(스크립트에서 직접 mailto 로 이동하는 곳)가 쓸 수 있는 안전한 길 */
  window.AIDODO_MAILTO = function (url, bodyText) {
    var addr = String(url || '').replace(/^mailto:/i, '').split('?')[0] || MAIL;
    if (!inApp) {
      try { window.location.href = url; } catch (e) {}
      return 'mail';
    }
    var text = bodyText ? (addr + '\n\n' + bodyText) : addr;
    copyText(text).then(function (ok) {
      toast(ok ? '메일 주소와 내용을 복사했습니다 — 메일 앱에서 붙여넣어 보내 주세요.' : '메일 주소 — ' + addr, ok);
    });
    return 'copied';
  };
  window.AIDODO_IN_APP = inApp;

  /* #who「입점 자격」— AI 상담(도리) 위젯 열기 */
  var askBtn = document.getElementById('whoAskBtn');
  var askNote = document.getElementById('whoAskNote');
  function openDori(tries) {
    var w = window.AIDODOCS;
    if (w && typeof w.open === 'function') { w.open(); return; }
    if ((tries || 0) < 20) { setTimeout(function () { openDori((tries || 0) + 1); }, 150); return; }
    if (askNote) {
      var noteText = 'AI 상담 창을 열지 못했습니다. 위의 「입점 신청 · 서류 제출하기」에서 바로 접수하시거나, 오른쪽 아래 상담 버튼을 눌러 주세요.';
      askNote.textContent = window.AIDODO_T ? window.AIDODO_T(noteText) : noteText;
    }
  }
  if (askBtn) {
    askBtn.addEventListener('click', function () { openDori(0); });
  }
})();
