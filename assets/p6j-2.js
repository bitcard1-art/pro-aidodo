
/* ============ 화면 전환 (AI 분신 마켓 / 어떻게 돈이 되나? / 리노 패키지 신청) ============ */
(function () {
  var VIEW_OF = {
    market: 'market', money: 'money', packages: 'packages', drawer: 'drawer', amateur: 'amateur', amMeter: 'amMeter',
    apply: 'apply', guide: 'guide', trade: 'trade',
    /* 뷰 안의 섹션 해시 → 뷰 (옛 해시도 통합 신청·판크 명함으로 잇는다) */
    experts: 'market', join: 'money',
    products: 'packages', process: 'packages', run: 'packages',
    terms: 'packages', faq: 'packages', compare: 'packages',
    preview: 'apply', who: 'apply', 'join-apply': 'apply', 'apply-form': 'apply',
    shelf: 'drawer', family: 'drawer', myshelf: 'drawer',
    amPeople: 'amateur', amGrid: 'amateur', amGreat: 'amateur',
    'trd-flow': 'trade', 'trd-industry': 'trade', 'trd-connect': 'trade', 'trd-note': 'trade'
  };
  var TITLES = {
    market: '전문가 상담 · AX 진단 상담 — 오픈테스트 무료 · 리노 AX 진단 상담 | AIDODO PRO',
    money: '전문가 수익 구조 · 정산 (전문가용) | AIDODO PRO',
    packages: '상담 뒤 심화 과정 | AIDODO PRO',
    drawer: '내 서랍 · 가족 보관함 (완전 비공개) | AIDODO PRO',
    amateur: '🪪 판크 실제 명함 (성인·위인 10인은 예시·비상담) | AIDODO PRO',
    amMeter: '⏱ 아마추어 대화 · 초당 0.1원 (테스트 포인트 · 실제 결제 아님) | AIDODO PRO',
    apply: '통합 신청 — 전문가 신청 · 기업 도입 · 상담 심화 | AIDODO PRO',
    guide: '서비스 안내 · 요금·상품 (상담 고객용) | AIDODO PRO',
    trade: 'Trade 수출 업종별 오프라인 전문가 연결 | AIDODO PRO',
    amMeter: '⏱ 아마추어 대화 · 초당 0.1원 (테스트 포인트 · 실제 결제 아님) | AIDODO PRO'
  };
  var links = [].slice.call(document.querySelectorAll('.side-nav a[data-nav]'));

  /* 사이드 메뉴 현재 위치 표시 — 뷰 항목이 있으면 그 항목, 없으면(#terms 등) 뷰 항목 */
  function markActive(view, target) {
    var hasTargetItem = !!target && links.some(function (a) { return a.getAttribute('data-nav') === target; });
    /* #amateur 뷰는 '🏛️ 성인·위인 10인' 메뉴 항목을 현재 위치로 본다 */
    var activeNav = hasTargetItem ? target : (view === 'amateur' ? 'amPeople' : view);
    links.forEach(function (a) {
      var on = a.getAttribute('data-nav') === activeNav;
      if (on) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
  }

  function show(view, target) {
    ['market', 'money', 'packages', 'drawer', 'amateur', 'amMeter', 'apply', 'guide', 'trade'].forEach(function (v) {
      var el = document.getElementById('view-' + v);
      if (el) el.hidden = (v !== view);
    });
    if (view === 'amateur' && window.AIDODO_AMATEUR_VIEW) {
      try { window.AIDODO_AMATEUR_VIEW(); } catch (e) {}
    }
    if (view === 'amMeter' && window.AIDODO_AMMETER_VIEW) {
      try { window.AIDODO_AMMETER_VIEW(); } catch (e) {}
    }
    markActive(view, target);
    var ttl = window.AIDODO_TITLE ? window.AIDODO_TITLE(view) : null;
    document.title = ttl || TITLES[view] || TITLES.market;
    if (target) {
      var t = document.getElementById(target);
      if (t) {
        /* 4차(2026-12-23): #publicCases 처럼 기본 접힌 <details> 로 이동하면 자동으로 펼친다 */
        if (t.tagName === 'DETAILS') t.open = true;
        setTimeout(function () { t.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 30); return;
      }
    }
    /* 뷰를 바꾸면 항상 맨 위부터 — CSS smooth를 잠깐 꺼서 즉시 이동 */
    var root = document.documentElement;
    var prev = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    root.style.scrollBehavior = prev;
  }

  function route() {
    var h = (location.hash || '').replace('#', '');
    var view = VIEW_OF[h] || 'market';
    var target = (h && h !== view) ? h : null;
    show(view, target);
    /* 브라우저가 해시를 늦게 처리해 화면이 밀리는 경우를 한 번 더 바로잡음 */
    if (!target) setTimeout(function () { window.scrollTo(0, 0); }, 260);
  }

  function go(hash) {
    if (('#' + hash) === location.hash) { route(); return; }
    location.hash = hash;
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[data-nav], a[data-product]') : null;
    if (!a) return;
    var nav = a.getAttribute('data-nav');
    var prod = a.getAttribute('data-product');
    if (nav) {
      e.preventDefault();
      var href = a.getAttribute('href') || '';
      go(href.replace('#', '') || 'market');
      closeSide(false);
    } else if (prod) {
      e.preventDefault();
      go('apply');
      var kin = document.querySelector('#applyForm input[name="apKind"][value="package"]');
      if (kin) kin.checked = true;
      var input = document.querySelector('#applyForm input[name="apProduct"][value="' + prod + '"]');
      if (input) input.checked = true;
      paintChoices();
      setTimeout(function () {
        var t = document.getElementById('apply-form');
        if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 60);
      closeSide(false);
    }
  });

  window.addEventListener('hashchange', route);

  /* ============ 사이드 메뉴 (☰ 슬라이드 드로어) ============ */
  var sideToggle = document.getElementById('sideToggle');
  var sideDrawer = document.getElementById('sideDrawer');
  var sideScrim = document.getElementById('sideScrim');
  var sideCloseBtn = document.getElementById('sideClose');
  var sideOpen = false;
  var sideLastFocus = null;
  function MENU(key) { return window.AIDODO_T ? window.AIDODO_T(key) : key; }

  function sheetIsOpen() {
    var sh = document.getElementById('installSheet');
    return !!(sh && !sh.hidden);
  }
  function lockScroll(on) {
    if (on) document.body.style.overflow = 'hidden';
    else if (!sheetIsOpen()) document.body.style.overflow = '';
  }
  function sideLabel() {
    if (sideToggle) sideToggle.setAttribute('aria-label', MENU(sideOpen ? '닫기' : '메뉴 열기'));
  }
  /* 드로어가 열린 동안 뒤 화면은 키보드·포인터에서 제외 */
  function backgroundInert(on) {
    ['main#top', '.site-header', 'footer.site'].forEach(function (sel) {
      var el = document.querySelector(sel);
      if (!el) return;
      try { if (on) el.setAttribute('inert', ''); else el.removeAttribute('inert'); } catch (e) {}
    });
  }
  function closeSide(back) {
    if (!sideOpen) return;
    sideOpen = false;
    sideDrawer.classList.remove('is-open');
    sideDrawer.setAttribute('aria-hidden', 'true');
    try { sideDrawer.setAttribute('inert', ''); } catch (e) {}
    if (sideScrim) sideScrim.classList.remove('is-on');
    if (sideToggle) sideToggle.setAttribute('aria-expanded', 'false');
    sideLabel();
    lockScroll(false);
    backgroundInert(false);
    if (back !== false && sideLastFocus && sideLastFocus.focus) {
      try { sideLastFocus.focus({ preventScroll: true }); } catch (e) {}
    }
    setTimeout(function () { if (!sideOpen && sideScrim) sideScrim.hidden = true; }, 320);
  }
  function openSide() {
    if (sideOpen || !sideDrawer) return;
    sideOpen = true;
    sideLastFocus = document.activeElement;
    if (sideScrim) sideScrim.hidden = false;
    sideDrawer.removeAttribute('inert');
    sideDrawer.setAttribute('aria-hidden', 'false');
    if (sideToggle) sideToggle.setAttribute('aria-expanded', 'true');
    sideLabel();
    lockScroll(true);
    backgroundInert(true);
    var raf = window.requestAnimationFrame || function (f) { return setTimeout(f, 16); };
    raf(function () {
      sideDrawer.classList.add('is-open');
      if (sideScrim) sideScrim.classList.add('is-on');
    });
    var first = sideDrawer.querySelector('.side-link');
    if (first) setTimeout(function () { try { first.focus({ preventScroll: true }); } catch (e) {} }, 80);
  }
  if (sideToggle && sideDrawer) {
    sideToggle.addEventListener('click', function () { if (sideOpen) closeSide(); else openSide(); });
  }
  var sdInstall = document.getElementById('installBtn');
  if (sideCloseBtn) sideCloseBtn.addEventListener('click', function () { closeSide(); });
  if (sideScrim) sideScrim.addEventListener('click', function () { closeSide(); });
  /* 사이드 메뉴에서 앱 설치를 누르면 메뉴는 닫고 설치 안내로 */
  if (sdInstall) sdInstall.addEventListener('click', function () { closeSide(false); });
  /* 드로어의 내 계정(통합 회원) — 새 탭으로 열고 메뉴는 닫는다 */
  var sdAccount = document.getElementById('sideAccount');
  if (sdAccount) sdAccount.addEventListener('click', function () { closeSide(false); });

  document.addEventListener('keydown', function (e) {
    if (!sideOpen) return;
    if (e.key === 'Escape') { e.preventDefault(); closeSide(); return; }
    if (e.key === 'Tab') {
      var items = [].slice.call(sideDrawer.querySelectorAll('a[href], button:not([disabled])')).filter(function (el) {
        return el.offsetParent !== null;
      });
      if (!items.length) return;
      var i = items.indexOf(document.activeElement);
      if (e.shiftKey && (i <= 0)) { e.preventDefault(); items[items.length - 1].focus(); }
      else if (!e.shiftKey && (i === items.length - 1 || i < 0)) { e.preventDefault(); items[0].focus(); }
    }
  });
  document.addEventListener('aidodo:lang', sideLabel);

  /* 상품 선택 표시 (신청서) */
  function paintChoices() {
    if (window.AIDODO_APPLY_PAINT) { window.AIDODO_APPLY_PAINT(); return; }
    var wrap = document.getElementById('productChoice');
    if (!wrap) return;
    [].slice.call(wrap.querySelectorAll('label')).forEach(function (label) {
      var input = label.querySelector('input');
      label.classList.toggle('is-picked', !!(input && input.checked));
    });
  }
  window.paintChoices = paintChoices;
  paintChoices();

  route();
})();
