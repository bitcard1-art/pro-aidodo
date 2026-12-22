
/* ============ PWA: 설치 버튼 + 서비스 워커 ============ */
(function () {
  var btn = document.getElementById('installBtn');
  var sheet = document.getElementById('installSheet');
  var closeBtn = document.getElementById('installClose');
  var footLink = document.getElementById('footInstall');
  var deferred = null;

  var standalone = false;
  try {
    standalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  } catch (e) {}

  function openSheet() { if (sheet) { sheet.hidden = false; document.body.style.overflow = 'hidden'; } }
  function closeSheet() { if (sheet) { sheet.hidden = true; document.body.style.overflow = ''; } }

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
  });

  window.addEventListener('appinstalled', function () {
    deferred = null;
    closeSheet();
    if (btn) btn.hidden = true;
  });

  function tryInstall() {
    if (deferred) {
      deferred.prompt();
      deferred.userChoice.then(function () { deferred = null; }).catch(function () {});
    } else {
      openSheet();
    }
  }

  if (btn) {
    if (standalone) btn.hidden = true;
    btn.addEventListener('click', tryInstall);
  }
  if (footLink) footLink.addEventListener('click', function (e) { e.preventDefault(); tryInstall(); });
  if (closeBtn) closeBtn.addEventListener('click', closeSheet);
  if (sheet) sheet.addEventListener('click', function (e) { if (e.target === sheet) closeSheet(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeSheet(); });

  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/sw.js').catch(function () {});
    });
  }
})();
