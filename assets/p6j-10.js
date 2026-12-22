
/* ============ AI 상담원 연결 — 이용법·요금·크레딧·판크 연결을 바로 묻는다 ============ */
(function () {
  function openCs(text) {
    var w = window.AIDODOCS;
    if (w && typeof w.open === 'function') {
      w.open();
      if (text && typeof w.ask === 'function') setTimeout(function () { try { w.ask(text); } catch (e) {} }, 320);
      return true;
    }
    return false;
  }
  window.AIDODO_ASK_CS = openCs;
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-cs-ask]') : null;
    if (!b) return;
    e.preventDefault();
    var key = b.getAttribute('data-cs-ask') || '';
    var q = window.AIDODO_T ? window.AIDODO_T(key) : key;
    if (openCs(q)) return;
    window.location.href = 'https://cs.aidodo.kr/?site=pro';
  });
})();
