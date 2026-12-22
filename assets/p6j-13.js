
/* ============ ⏱️ 아마추어 대화 · 초당 0.1원 테스트 과금 (x402_test_points · realMoney:false) ============
   · 대화 중 경과 시간과 누적 금액을 0.25초마다 다시 계산해 화면에 보여 준다(00:42 · 4.2원).
   · 종료하면 서버가 잰 경과 초 × 0.1원으로 정산하고 테스트 포인트에서 차감한다(실제 결제 아님).
   · 모든 정산·원장·세션 payload 에 meteringMode:"per_second", rateKrwPerSec:0.1, settlementRail:"x402_test_points", realMoney:false 가 남는다. */
(function () {
  'use strict';
  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  var TV = function (k, v) { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : k; };
  var API = (window.AIDODO_PRO_API || 'https://api.aidodo.kr').replace(/\/+$/, '');
  var STORE_KEY = 'aidodo.pro.meter.wallet.v1';
  var view = document.getElementById('view-amMeter');
  if (!view) return;

  function lang() {
    var l = window.AIDODO_LANG ? window.AIDODO_LANG() : ((document.documentElement.getAttribute('lang') || 'ko').slice(0, 2));
    return ['ko', 'en', 'vi', 'ja', 'zh'].indexOf(l) >= 0 ? l : 'ko';
  }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function el(id) { return document.getElementById(id); }
  function fmtClock(total) {
    var s = Math.max(0, Math.floor(Number(total) || 0));
    var m = Math.floor(s / 60), sec = s % 60;
    return (m < 10 ? '0' : '') + m + ':' + (sec < 10 ? '0' : '') + sec;
  }
  function krwUnit() { return lang() === 'ko' ? '원' : ' KRW'; }
  function when(iso) {
    try {
      var d = new Date(iso);
      return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + (d.getHours() < 10 ? '0' : '') + d.getHours() + ':' + (d.getMinutes() < 10 ? '0' : '') + d.getMinutes();
    } catch (e) { return ''; }
  }
  function readWalletId() {
    try { var raw = localStorage.getItem(STORE_KEY); if (!raw) return ''; var o = JSON.parse(raw); return (o && o.walletId) || ''; } catch (e) { return ''; }
  }
  function saveWalletId(id) { try { localStorage.setItem(STORE_KEY, JSON.stringify({ walletId: id })); } catch (e) {} }

  function api(path, opts) {
    opts = opts || {};
    var headers = { Accept: 'application/json' };
    if (opts.body) headers['Content-Type'] = 'application/json';
    if (opts.token) headers['X-Meter-Token'] = opts.token;
    return fetch(API + path, {
      method: opts.method || 'GET',
      headers: headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    }).then(function (r) {
      return r.json().then(function (d) { return { status: r.status, d: d || {} }; }).catch(function () { return { status: r.status, d: {} }; });
    });
  }

  var balanceEl = el('ammBalance'), walletIdEl = el('ammWalletId'), ledgerEl = el('ammLedger');
  var cardsEl = el('ammCards'), viewStatusEl = el('ammStatus'), grantBtn = el('ammGrant');
  var sheet = el('meterSheet'), liveEl = el('meterLive'), clockEl = el('meterClock'), liveBalEl = el('meterLiveBal');
  var msgsEl = el('meterMsgs'), inputEl = el('meterInput'), sendBtn = el('meterSend'), endBtn = el('meterEnd');
  var statusEl = el('meterStatus'), formEl = el('meterForm'), receiptEl = el('meterReceipt');
  var nameEl = el('meterName'), roleEl = el('meterRole'), avaEl = el('meterAva'), rateNoteEl = el('meterRateNote'), closeBtn = el('meterClose');

  var A = {
    config: null, personas: [], wallet: null, walletLoading: false,
    session: null, token: '', startedMs: 0, skewMs: 0, timer: null, ended: false, busy: false,
    history: [], chatPersona: null, settlement: null,
  };

  function setViewStatus(text, kind) {
    if (!viewStatusEl) return;
    viewStatusEl.textContent = text || '';
    viewStatusEl.className = 'amm-status' + (kind === 'err' ? ' is-err' : kind === 'ok' ? ' is-ok' : '');
  }
  function setChatStatus(text, kind) {
    if (!statusEl) return;
    statusEl.textContent = text || '';
    statusEl.className = 'consult-status' + (kind === 'err' ? ' is-err' : kind === 'ok' ? ' is-ok' : '');
  }

  /* ---------- 지갑 · 원장 ---------- */
  function renderWallet() {
    var w = A.wallet;
    if (balanceEl) balanceEl.textContent = w ? w.balanceText : '—';
    if (walletIdEl) walletIdEl.textContent = w ? (T('테스트 지갑') + ' ' + w.walletId + ' · ' + T('실제 결제 아님')) : '';
    if (!ledgerEl) return;
    if (!w) { ledgerEl.innerHTML = ''; return; }
    var list = (w.ledger || []).slice(0, 8);
    if (!list.length) {
      ledgerEl.innerHTML = '<li class="amm-ledger-empty">' + esc(T('아직 적립·차감 내역이 없습니다.')) + '</li>';
      return;
    }
    ledgerEl.innerHTML = list.map(function (e) {
      var label = e.type === 'grant' ? T('테스트 포인트 적립')
        : (e.seconds != null ? TV('아마추어 대화 {s}초 사용', { s: e.seconds }) : T('아마추어 대화 사용'));
      var cls = e.type === 'usage' ? 'is-usage' : 'is-grant';
      return '<li class="' + cls + '"><span>' + esc(label) + ' · ' + esc(when(e.at)) + '</span>' +
        '<span class="amm-l-amt">' + esc(e.amountText) + ' → ' + esc(e.balanceAfterText) + '</span></li>';
    }).join('');
  }

  /* ---------- 아마추어 카드 ---------- */
  function loc(p, field) {
    var m = (p && p.i18n && p.i18n[field]) || null;
    if (m && m[lang()]) return m[lang()];
    return (p && p[field]) || '';
  }
  function renderPersonas() {
    if (!cardsEl) return;
    if (!A.personas.length) {
      cardsEl.innerHTML = '<p class="amm-loading">' + esc(T('아마추어 카드를 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.')) + '</p>';
      return;
    }
    cardsEl.innerHTML = A.personas.map(function (p) {
      var meta = [loc(p, 'city'), loc(p, 'country'), (p.age ? TV('{n}세', { n: p.age }) : '')].filter(Boolean).join(' · ');
      return '<article class="amm-card" data-amm-persona="' + esc(p.id) + '">' +
        '<div class="amm-card-top"><span class="amm-card-ava" aria-hidden="true">' + esc(p.emoji || '🙂') + '</span>' +
          '<div class="amm-card-id"><p class="amm-card-name">' + esc(p.name || '') + '</p>' +
          '<p class="amm-card-loc">' + esc(meta) + '</p></div></div>' +
        '<p class="amm-card-tag">' + esc(loc(p, 'tagline')) + '</p>' +
        '<button class="btn btn-primary btn-sm" type="button" data-amm-start="' + esc(p.id) + '">' + esc(T('대화 시작 · 초당 0.1원')) + '</button>' +
      '</article>';
    }).join('');
  }

  /* ---------- 불러오기 ---------- */
  function loadConfig(force) {
    if (A.config && !force) { renderPersonas(); return Promise.resolve(); }
    return api('/v1/pro/amateur-meter/config?lang=' + encodeURIComponent(lang()))
      .then(function (res) {
        if (res.status !== 200 || !res.d.ok) {
          A.personas = []; renderPersonas();
          setViewStatus(T('설정을 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err');
          return;
        }
        A.config = res.d; A.personas = res.d.personas || [];
        renderPersonas();
      })
      .catch(function () {
        A.personas = []; renderPersonas();
        setViewStatus(T('연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err');
      });
  }
  function ensureWallet() {
    if (A.wallet) { renderWallet(); return Promise.resolve(); }
    if (A.walletLoading) return Promise.resolve();
    A.walletLoading = true;
    return api('/v1/pro/amateur-meter/wallet/ensure', { method: 'POST', body: { walletId: readWalletId() } })
      .then(function (res) {
        A.walletLoading = false;
        if ((res.status !== 200 && res.status !== 201) || !res.d.ok) {
          setViewStatus(T('테스트 지갑을 열지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err');
          return;
        }
        A.wallet = res.d.wallet;
        if (A.wallet && A.wallet.walletId) saveWalletId(A.wallet.walletId);
        renderWallet();
      })
      .catch(function () { A.walletLoading = false; });
  }
  function viewInit() {
    loadConfig(false);
    ensureWallet();
  }
  function grant() {
    if (!A.wallet) { ensureWallet().then(function () { if (A.wallet) grant(); }); return; }
    if (grantBtn) grantBtn.disabled = true;
    setViewStatus(T('테스트 포인트를 적립하는 중…'));
    api('/v1/pro/amateur-meter/wallet/grant', { method: 'POST', body: { walletId: A.wallet.walletId } })
      .then(function (res) {
        if (grantBtn) grantBtn.disabled = false;
        if (res.status !== 200 || !res.d.ok) { setViewStatus(T('테스트 포인트를 받지 못했습니다.'), 'err'); return; }
        A.wallet = res.d.wallet; renderWallet();
        if (res.d.capped && res.d.grantedTenths === 0) setViewStatus(T('이미 잔액이 최대입니다. (1,000.0P)'), '');
        else setViewStatus(TV('테스트 포인트 {a}를 받았습니다.', { a: res.d.grantedText }), 'ok');
      })
      .catch(function () { if (grantBtn) grantBtn.disabled = false; setViewStatus(T('연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err'); });
  }

  /* ---------- 대화 시트 ---------- */
  function openSheet() {
    if (!sheet) return;
    sheet.hidden = false;
    document.body.style.overflow = 'hidden';
    document.body.setAttribute('data-sheet', '1');
  }
  function hideSheet() {
    stopTimer();
    if (sheet) sheet.hidden = true;
    var any = [].slice.call(document.querySelectorAll('.sheet, .demo-sheet, .consult-sheet')).some(function (x) { return !x.hidden; });
    if (!any) { document.body.style.overflow = ''; document.body.removeAttribute('data-sheet'); }
  }
  function stopTimer() { if (A.timer) { clearInterval(A.timer); A.timer = null; } }
  function elapsedNow() {
    if (A.ended && A.settlement) return Math.max(0, Math.floor(Number(A.settlement.elapsedSeconds) || 0));
    return Math.max(0, Math.floor((Date.now() + A.skewMs - A.startedMs) / 1000));
  }
  function paintClock() {
    var e = elapsedNow();
    if (clockEl) clockEl.textContent = fmtClock(e) + ' · ' + (e / 10).toFixed(1) + krwUnit();
    if (liveBalEl) liveBalEl.textContent = A.wallet ? TV('잔액 {b}', { b: A.wallet.balanceText }) : '';
  }
  function addMsg(who, text) {
    if (!msgsEl) return;
    var mine = who === 'me';
    var wrap = document.createElement('div');
    wrap.className = 'consult-msg' + (mine ? ' is-me' : '') + (who === 'system' ? ' is-sys' : '');
    if (who !== 'system') {
      var av = document.createElement('span'); av.className = 'av';
      av.textContent = mine ? T('나') : ((A.chatPersona && A.chatPersona.emoji) || '🙂');
      wrap.appendChild(av);
    }
    var bub = document.createElement('div'); bub.className = 'bub';
    var p = document.createElement('p'); p.textContent = text; bub.appendChild(p);
    wrap.appendChild(bub);
    msgsEl.appendChild(wrap);
    msgsEl.scrollTop = msgsEl.scrollHeight;
  }
  function resetSheetUi() {
    if (msgsEl) msgsEl.innerHTML = '';
    if (receiptEl) { receiptEl.hidden = true; receiptEl.innerHTML = ''; }
    if (formEl) formEl.hidden = false;
    if (inputEl) { inputEl.value = ''; inputEl.disabled = false; }
    if (sendBtn) sendBtn.disabled = false;
    if (endBtn) endBtn.disabled = false;
    if (liveEl) liveEl.classList.remove('is-ended');
    setChatStatus('');
  }
  function paintSheetHeader() {
    var p = A.chatPersona || {};
    if (nameEl) nameEl.textContent = p.name || T('아마추어 대화');
    if (roleEl) roleEl.textContent = T('아마추어 · 초당 0.1원 테스트');
    if (avaEl) avaEl.textContent = p.emoji || '🙂';
    if (rateNoteEl) rateNoteEl.textContent = T('초당 0.1원 · 테스트 포인트 차감 (실제 결제 아님)');
    paintClock();
  }

  function startSession(personaId) {
    if (A.busy) return;
    var p = null;
    for (var i = 0; i < A.personas.length; i++) if (A.personas[i].id === personaId) p = A.personas[i];
    if (!p) return;
    A.busy = true;
    setViewStatus(T('대화를 시작하는 중…'));
    if (!A.wallet) { A.busy = false; ensureWallet().then(function () { startSession(personaId); }); return; }
    api('/v1/pro/amateur-meter/sessions', { method: 'POST', body: { walletId: A.wallet.walletId, personaId: personaId, lang: lang() } })
      .then(function (res) {
        A.busy = false;
        if (res.status !== 201 || !res.d.ok || !res.d.session) {
          setViewStatus(T('대화를 시작하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err');
          return;
        }
        var d = res.d;
        A.session = d.session; A.token = d.token || '';
        A.skewMs = Date.parse(d.serverTime) - Date.now();
        A.startedMs = Date.parse(d.session.startedAt);
        A.ended = false; A.settlement = null; A.history = [];
        A.chatPersona = d.partner || p;
        if (d.wallet) { A.wallet = d.wallet; saveWalletId(d.wallet.walletId); renderWallet(); }
        resetSheetUi();
        paintSheetHeader();
        addMsg('expert', d.greeting || (A.chatPersona && A.chatPersona.greet) || '');
        openSheet();
        stopTimer(); A.timer = setInterval(paintClock, 250); paintClock();
        setViewStatus(T('대화가 시작되었습니다 · 초당 0.1원 테스트 포인트'), 'ok');
        setTimeout(function () { if (inputEl) inputEl.focus(); }, 80);
      })
      .catch(function () { A.busy = false; setViewStatus(T('연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err'); });
  }

  function sendMessage() {
    if (!A.session || A.ended || A.busy) return;
    var text = (inputEl && inputEl.value || '').trim();
    if (!text) { if (inputEl) inputEl.focus(); return; }
    inputEl.value = '';
    addMsg('me', text);
    A.history.push({ role: 'user', text: text });
    A.busy = true;
    if (sendBtn) sendBtn.disabled = true;
    if (inputEl) inputEl.disabled = true;
    setChatStatus(T('답을 쓰는 중…'));
    api('/v1/pro/amateur-meter/sessions/' + encodeURIComponent(A.session.id) + '/messages', {
      method: 'POST', token: A.token, body: { message: text, lang: lang(), history: A.history.slice(-12) },
    }).then(function (res) {
      A.busy = false;
      if (sendBtn) sendBtn.disabled = false;
      if (inputEl) { inputEl.disabled = false; inputEl.focus(); }
      if (res.status !== 200 || !res.d.ok || !res.d.reply) {
        var msg = res.status === 429 ? T('잠시 요청이 많습니다. 1분 뒤 다시 시도해 주세요.')
          : (res.d.error === 'session_ended' ? T('종료된 대화입니다.') : T('답을 받지 못했습니다. 잠시 뒤 다시 시도해 주세요.'));
        setChatStatus(msg, 'err'); return;
      }
      addMsg('expert', res.d.reply);
      A.history.push({ role: 'assistant', text: res.d.reply });
      if (res.d.session) A.session = res.d.session;
      paintClock();
      setChatStatus(res.d.replySource === 'gemini' ? T('아마추어 응답 · Gemini · 초당 0.1원 테스트') : T('아마추어 응답 · 초당 0.1원 테스트'), 'ok');
    }).catch(function () {
      A.busy = false;
      if (sendBtn) sendBtn.disabled = false;
      if (inputEl) inputEl.disabled = false;
      setChatStatus(T('연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err');
    });
  }

  function renderReceipt(s) {
    if (!receiptEl) return;
    var rows = [
      { k: T('사용 시간'), v: s.elapsedText + ' (' + TV('{s}초', { s: s.elapsedSeconds }) + ')', big: true },
      { k: T('단가'), v: T('초당 0.1원 (분당 6원 · 시간당 360원)') },
      { k: T('계산'), v: TV('{s}초 × 0.1원/초 = {a}', { s: s.elapsedSeconds, a: Number(s.amountKrw).toFixed(1) + krwUnit() }) },
      { k: T('테스트 포인트 차감'), v: s.pointsChargedText + ' (' + TV('잔액 {b} → {a}', { b: s.pointsBeforeText, a: s.pointsAfterText }) + ')' },
      { k: T('정산 레일'), v: 'x402_test_points · meteringMode: per_second · realMoney: false' },
    ];
    receiptEl.innerHTML =
      '<div class="meter-receipt-head"><span class="meter-receipt-badge">🧾 ' + esc(T('정산 영수증')) + '</span>' +
        '<span class="meter-receipt-warn">' + esc(T('실제 결제가 아닌 테스트 포인트입니다')) + '</span></div>' +
      '<dl class="meter-receipt-rows">' + rows.map(function (r) {
        return '<div><dt>' + esc(r.k) + '</dt><dd' + (r.big ? ' class="is-big"' : '') + '>' + esc(r.v) + '</dd></div>';
      }).join('') + '</dl>' +
      '<p class="meter-receipt-note">' + esc(T('실제 결제가 아닌 테스트 포인트입니다. 실제 금액은 청구·이체되지 않습니다.')) + '</p>' +
      '<p class="meter-receipt-meta">receipt ' + esc(s.receiptId || '') + ' · session ' + esc(s.sessionId || '') + '</p>' +
      '<div class="meter-receipt-acts">' +
        '<button class="btn btn-primary btn-sm" type="button" id="meterReceiptClose">' + esc(T('확인')) + '</button>' +
        '<button class="btn btn-outline btn-sm" type="button" id="meterAgain">' + esc(T('다시 대화하기')) + '</button>' +
      '</div>';
    var rc = el('meterReceiptClose');
    if (rc) rc.addEventListener('click', hideSheet);
    var ag = el('meterAgain');
    if (ag) ag.addEventListener('click', function () {
      var pid = A.chatPersona && A.chatPersona.id;
      hideSheet();
      if (pid) startSession(pid);
    });
  }

  function endSession() {
    if (!A.session) { hideSheet(); return; }
    if (A.ended) return;
    if (A.busy) return;
    A.busy = true;
    if (endBtn) endBtn.disabled = true;
    if (sendBtn) sendBtn.disabled = true;
    if (inputEl) inputEl.disabled = true;
    setChatStatus(T('정산하는 중…'));
    api('/v1/pro/amateur-meter/sessions/' + encodeURIComponent(A.session.id) + '/end', { method: 'POST', token: A.token, body: {} })
      .then(function (res) {
        A.busy = false;
        if (res.status !== 200 || !res.d.ok || !res.d.settlement) {
          if (endBtn) endBtn.disabled = false;
          if (sendBtn) sendBtn.disabled = false;
          if (inputEl) inputEl.disabled = false;
          setChatStatus(T('정산하지 못했습니다. 다시 시도해 주세요.'), 'err');
          return;
        }
        var d = res.d;
        A.ended = true; A.settlement = d.settlement; A.session = d.session || A.session;
        if (d.wallet) { A.wallet = d.wallet; saveWalletId(d.wallet.walletId); renderWallet(); }
        stopTimer();
        if (liveEl) liveEl.classList.add('is-ended');
        if (clockEl) clockEl.textContent = fmtClock(d.settlement.elapsedSeconds) + ' · ' + Number(d.settlement.amountKrw).toFixed(1) + krwUnit();
        if (liveBalEl) liveBalEl.textContent = A.wallet ? TV('잔액 {b}', { b: A.wallet.balanceText }) : '';
        if (formEl) formEl.hidden = true;
        addMsg('system', d.notice || d.settlement.notice || T('실제 결제가 아닌 테스트 포인트입니다.'));
        renderReceipt(d.settlement);
        if (receiptEl) receiptEl.hidden = false;
        setViewStatus(T('정산 완료 — 실제 결제가 아닌 테스트 포인트로 차감되었습니다.'), 'ok');
      })
      .catch(function () {
        A.busy = false;
        if (endBtn) endBtn.disabled = false;
        if (sendBtn) sendBtn.disabled = false;
        if (inputEl) inputEl.disabled = false;
        setChatStatus(T('정산하지 못했습니다. 다시 시도해 주세요.'), 'err');
      });
  }

  function onCloseClick() {
    if (!sheet || sheet.hidden) return;
    if (A.session && !A.ended && (A.session.status === 'open')) { endSession(); return; }
    hideSheet();
  }

  if (cardsEl) cardsEl.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-amm-start]') : null;
    if (b) startSession(b.getAttribute('data-amm-start'));
  });
  if (grantBtn) grantBtn.addEventListener('click', grant);
  if (sendBtn) sendBtn.addEventListener('click', sendMessage);
  if (inputEl) inputEl.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } });
  if (endBtn) endBtn.addEventListener('click', endSession);
  if (closeBtn) closeBtn.addEventListener('click', onCloseClick);
  if (sheet) sheet.addEventListener('click', function (e) { if (e.target === sheet) onCloseClick(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sheet && !sheet.hidden) onCloseClick(); });
  document.addEventListener('aidodo:lang', function () {
    renderPersonas();
    renderWallet();
    if (sheet && !sheet.hidden) paintSheetHeader();
    if (A.ended && A.settlement) renderReceipt(A.settlement);
  });

  window.AIDODO_AMMETER_VIEW = viewInit;
  if (!view.hidden) viewInit();
})();
