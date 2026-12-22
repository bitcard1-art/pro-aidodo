
/* ============ 내 서랍 · 가족 보관함(비공개) + 쌍방 통합 로그인 안내 ============ */
/* ==================== 🏛️ 성인·위인 10인 · 🪪 판크 실제 명함 ==================== */
(function () {
  'use strict';
  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  var TV = function (k, v) { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : k; };
  var API = (window.AIDODO_PRO_API || 'https://api.aidodo.kr').replace(/\/+$/, '');
  var L = ['ko', 'en', 'vi', 'ja', 'zh'];
  function lang() {
    var l = window.AIDODO_LANG ? window.AIDODO_LANG() : ((document.documentElement.getAttribute('lang') || 'ko').slice(0, 2));
    return L.indexOf(l) >= 0 ? l : 'ko';
  }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function loc(p, field) {
    var m = (p && p.i18n && p.i18n[field]) || null;
    if (m && m[lang()]) return m[lang()];
    return (p && p[field]) || '';
  }
  function startersOf(p) {
    var m = (p && p.i18n && p.i18n.starters) || null;
    if (m && m[lang()] && m[lang()].length) return m[lang()];
    return (p && p.starters) || [];
  }

  var AM = { greats: null, loading: false, error: null, chat: null, busy: false, panc: { loaded: false, cards: [] } };

  var greatCards = document.getElementById('greatGridCards');
  var greatCount = document.getElementById('greatCount');
  var greatLoading = document.getElementById('greatLoading');

  /* ---------- 탭: 🏛️ 성인·위인 10인 / 🪪 판크 실제 명함 ---------- */
  var tabBtns = [].slice.call(document.querySelectorAll('[data-am-tab]'));
  var panels = [].slice.call(document.querySelectorAll('[data-am-panel]'));
  var currentTab = 'great';

  function setTab(which, opts) {
    var w = which === 'panc' ? 'panc' : 'great';
    currentTab = w;
    panels.forEach(function (p) { p.hidden = p.getAttribute('data-am-panel') !== w; });
    tabBtns.forEach(function (b) {
      var on = b.getAttribute('data-am-tab') === w;
      b.setAttribute('aria-selected', on ? 'true' : 'false');
      b.classList.toggle('is-on', on);
    });
    if (w === 'great') loadGreats();
    else if (!AM.panc.loaded) pancSearch('');
    if (opts && opts.scroll) {
      var el = document.getElementById(w === 'great' ? 'amGreat' : 'amPeople');
      if (el) setTimeout(function () { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 30);
    }
  }

  function tabFromHash() {
    var h = (location.hash || '').replace('#', '');
    if (h === 'amPeople') return 'panc';
    if (h === 'amGreat') return 'great';
    return currentTab || 'great';
  }

  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-am-tab]') : null;
    if (!b) return;
    e.preventDefault();
    var w = b.getAttribute('data-am-tab');
    var hash = w === 'great' ? 'amGreat' : 'amPeople';
    /* 해시만 바꾸고(앵커 자동 스크롤 없이) 탭을 그 자리에서 전환한다 */
    if (location.hash !== '#' + hash) {
      try { history.replaceState(null, '', '#' + hash); } catch (e) { location.hash = hash; }
    }
    setTab(w);
  });

  /* ---------- 성인·위인 10인 카드 ---------- */
  function greatCardHtml(p) {
    var meta = [loc(p, 'era'), loc(p, 'role')].filter(Boolean).join(' · ');
    var tags = (p.worksTags || []).slice(0, 3);
    return '<article class="am-card is-great" data-great-card="' + esc(p.id) + '">' +
      '<div class="am-card-top">' +
        '<span class="am-ava is-great" aria-hidden="true">' + esc(p.emoji || '🏛️') + '</span>' +
        '<div class="am-id"><p class="am-name">' + esc(p.name) + '</p>' +
        '<p class="am-loc">' + esc(meta) + '</p></div>' +
        '<span class="am-badge is-example">' + T('예시 · 비상담') + '</span>' +
      '</div>' +
      '<p class="am-tagline">' + esc(loc(p, 'tagline')) + '</p>' +
      '<p class="am-bio">' + esc(loc(p, 'bio')) + '</p>' +
      '<p class="am-quote">' + esc(loc(p, 'quote')) + '</p>' +
      (tags.length ? '<div class="am-tags">' + tags.map(function (t) { return '<span>' + esc(String(t).slice(0, 22)) + '</span>'; }).join('') +
        '<span class="am-tag-note">' + T('AI 역사 페르소나 · 비영리 인사이트 대화') + '</span></div>' : '') +
      '<div class="am-acts">' +
        '<button class="btn btn-primary btn-sm" type="button" data-great-open="' + esc(p.id) + '">' + T('인사이트 대화') + '</button>' +
        '<a class="btn btn-outline btn-sm" href="#amPeople" data-nav="amPeople">' + T('판크 실제 명함') + '</a>' +
      '</div>' +
    '</article>';
  }

  function renderGreats() {
    if (!greatCards) return;
    if (AM.error === 'failed') {
      greatCards.innerHTML = '<p class="am-loading">' + T('성인·위인 10인을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요.') + '</p>';
      return;
    }
    if (!AM.greats) {
      if (greatLoading) greatLoading.hidden = false;
      return;
    }
    if (greatLoading) greatLoading.hidden = true;
    greatCards.innerHTML = AM.greats.map(greatCardHtml).join('');
    if (greatCount) greatCount.textContent = TV('{n}명', { n: AM.greats.length });
  }

  function loadGreats(force) {
    if (AM.greats && !force) { renderGreats(); return; }
    if (AM.loading) return;
    AM.loading = true;
    AM.error = null;
    fetch(API + '/v1/pro/great/personas?lang=' + encodeURIComponent(lang()), { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().then(function (d) { return { s: r.status, d: d }; }).catch(function () { return { s: r.status, d: {} }; }); })
      .then(function (res) {
        AM.loading = false;
        if (res.s !== 200 || !res.d || !res.d.ok || !res.d.personas) { AM.error = 'failed'; renderGreats(); return; }
        AM.greats = res.d.personas;
        renderGreats();
      })
      .catch(function () { AM.loading = false; AM.error = 'failed'; renderGreats(); });
  }

  /* ---------- 판크 공개 명함 ---------- */
  var pancNote = document.getElementById('pancIndexNote');
  var pancResults = document.getElementById('pancResults');
  var pancStatus = document.getElementById('pancStatus');
  var pancForm = document.getElementById('pancSearchForm');
  var pancQ = document.getElementById('pancSearchQ');
  var pancDirect = document.getElementById('pancDirectId');
  var pancDirectBtn = document.getElementById('pancDirectBtn');
  var pancDirectStatus = document.getElementById('pancDirectStatus');

  function setStatus(el, text, kind) {
    if (!el) return;
    el.className = 'am-status' + (kind ? ' is-' + kind : '');
    el.textContent = text || '';
  }

  function pancCardHtml(c) {
    var meta = [c.title, c.organization].filter(Boolean).join(' · ') || c.jobCategory || '';
    var tags = (c.specialtyTags || []).concat(c.region ? [c.region] : []).slice(0, 4);
    return '<article class="am-card is-panc" data-panc-card="' + esc(c.id) + '">' +
      '<div class="am-card-top">' +
        '<span class="am-ava" aria-hidden="true">🪪</span>' +
        '<div class="am-id"><p class="am-name">' + esc(c.displayName || '') + '</p>' +
        '<p class="am-loc">' + esc(meta) + '</p></div>' +
      '</div>' +
      '<p class="am-tagline">' + T('실제 사람 · 판크 명함 AI') + '</p>' +
      (c.bio ? '<p class="am-bio">' + esc(c.bio) + '</p>' : '') +
      (tags.length ? '<div class="am-tags">' + tags.map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('') + '</div>' : '') +
      '<div class="am-acts">' +
        '<button class="btn btn-primary btn-sm" type="button" data-panc-open="' + esc(c.id) + '">' + T('판크 AI와 대화') + '</button>' +
        '<a class="btn btn-outline btn-sm" href="' + esc(c.cardUrl) + '" target="_blank" rel="noopener">' + T('명함 열기') + '</a>' +
      '</div>' +
    '</article>';
  }

  function renderPanc(list) {
    if (!pancResults) return;
    pancResults.innerHTML = (list || []).map(pancCardHtml).join('');
  }

  function pancSearch(q) {
    if (!pancResults) return;
    setStatus(pancStatus, T('판크 공개 명함을 찾는 중입니다…'));
    var url = API + '/v1/pro/panc/search?lang=' + encodeURIComponent(lang()) + '&limit=12' + (q ? '&q=' + encodeURIComponent(q) : '');
    fetch(url, { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().then(function (d) { return { s: r.status, d: d }; }).catch(function () { return { s: r.status, d: {} }; }); })
      .then(function (res) {
        var d = res.d || {};
        if (res.s !== 200 || !d.ok) { setStatus(pancStatus, T('판크 명함을 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.'), 'err'); return; }
        if (d.available === false) {
          if (pancNote) pancNote.textContent = T('판크 공개 명함 목록을 지금 불러오지 못했습니다. 아래에서 명함 주소·ID로 직접 조회할 수 있습니다.');
          setStatus(pancStatus, T('판크가 응답하지 않아 공개 목록을 못 읽었습니다. 명함 주소로 직접 불러와 주세요.'), 'err');
          renderPanc([]);
          return;
        }
        AM.panc.loaded = true;
        AM.panc.cards = d.cards || [];
        AM.panc.indexed = d.indexed || AM.panc.cards.length;
        if (pancNote) {
          pancNote.textContent = TV('판크에 공개된 명함 {n}장을 읽었습니다. 이름·직함·소개로 찾아보세요. 비공개 명함·주소록은 판크 로그인에서만 보입니다.', { n: d.indexed || AM.panc.cards.length });
        }
        renderPanc(AM.panc.cards);
        setStatus(pancStatus, AM.panc.cards.length ? TV('{n}장을 찾았습니다. 고르면 그 사람의 판크 AI와 대화가 열립니다.', { n: AM.panc.cards.length }) : T('해당하는 공개 명함이 없습니다. 다른 말로 찾아보세요.'), AM.panc.cards.length ? 'ok' : '');
      })
      .catch(function () { setStatus(pancStatus, T('판크 명함을 불러오지 못했습니다. 연결을 확인해 주세요.'), 'err'); });
  }

  function cardIdFrom(text) {
    var t = String(text || '').trim();
    var m = t.match(/([a-z0-9]{8,40})\s*\/?\s*$/i);
    if (/\//.test(t)) {
      var m2 = t.match(/\/c\/([a-z0-9]{8,40})/i);
      if (m2) return m2[1];
    }
    return m ? m[1] : '';
  }

  function pancDirectLoad() {
    var id = cardIdFrom(pancDirect ? pancDirect.value : '');
    if (!id) { setStatus(pancDirectStatus, T('명함 주소나 ID를 확인해 주세요. 예: panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u'), 'err'); return; }
    setStatus(pancDirectStatus, T('명함을 불러오는 중입니다…'));
    fetch(API + '/v1/pro/panc/card/' + encodeURIComponent(id) + '?lang=' + encodeURIComponent(lang()), { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().then(function (d) { return { s: r.status, d: d }; }).catch(function () { return { s: r.status, d: {} }; }); })
      .then(function (res) {
        if (res.s !== 200 || !res.d || !res.d.ok || !res.d.card) {
          setStatus(pancDirectStatus, res.s === 404 ? T('이 명함은 공개되어 있지 않습니다(비공개·중지). 판크에서 직접 확인해 주세요.') : T('명함을 불러오지 못했습니다.'), 'err');
          return;
        }
        setStatus(pancDirectStatus, TV('{name} 님의 명함을 열었습니다.', { name: res.d.card.displayName || '' }), 'ok');
        renderPanc([res.d.card]);
        setStatus(pancStatus, '');
      })
      .catch(function () { setStatus(pancDirectStatus, T('명함을 불러오지 못했습니다. 연결을 확인해 주세요.'), 'err'); });
  }

  if (pancForm) pancForm.addEventListener('submit', function (e) { e.preventDefault(); pancSearch((pancQ && pancQ.value || '').trim()); });
  if (pancDirectBtn) pancDirectBtn.addEventListener('click', pancDirectLoad);
  if (pancDirect) pancDirect.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); pancDirectLoad(); } });

  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-great-open]') : null;
    if (!b) return;
    openGreat(b.getAttribute('data-great-open'));
  });
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-panc-open]') : null;
    if (!b) return;
    var id = b.getAttribute('data-panc-open');
    var card = (AM.panc.cards || []).filter(function (c) { return c.id === id; })[0];
    if (card) openPancCard(card);
    else {
      fetch(API + '/v1/pro/panc/card/' + encodeURIComponent(id) + '?lang=' + encodeURIComponent(lang()))
        .then(function (r) { return r.json(); })
        .then(function (d) { if (d && d.ok && d.card) openPancCard(d.card); })
        .catch(function () {});
    }
  });

  /* ---------- 대화 시트 (성인·위인 / 판크 공용) ---------- */
  var sheet = document.getElementById('amChat');
  var msgsEl = document.getElementById('amChatMsgs');
  var inputEl = document.getElementById('amChatInput');
  var sendBtn = document.getElementById('amChatSend');
  var statusEl = document.getElementById('amChatStatus');
  var startersEl = document.getElementById('amChatStarters');
  var startEl = document.getElementById('amChatStart');

  function addMsg(who, text) {
    if (!msgsEl) return;
    var mine = who === 'me';
    var wrap = document.createElement('div');
    wrap.className = 'consult-msg' + (mine ? ' is-me' : '');
    var av = document.createElement('span');
    av.className = 'av';
    av.textContent = mine ? T('나') : (AM.chat && AM.chat.ava ? AM.chat.ava : 'AI');
    var bub = document.createElement('div');
    bub.className = 'bub';
    var pEl = document.createElement('p');
    pEl.textContent = text;
    bub.appendChild(pEl);
    wrap.appendChild(av);
    wrap.appendChild(bub);
    msgsEl.appendChild(wrap);
    msgsEl.scrollTop = msgsEl.scrollHeight;
  }

  function paintHeader() {
    var c = AM.chat;
    if (!c) return;
    var nm = document.getElementById('amChatName');
    var sub = document.getElementById('amChatSub');
    var ava = document.getElementById('amChatAva');
    var badges = document.getElementById('amChatBadges');
    var hint = document.getElementById('amChatHint');
    var fee = document.getElementById('amChatFee');
    var link = document.getElementById('amChatPanc');
    if (nm) nm.textContent = c.name || '';
    if (sub) sub.textContent = c.sub || '';
    if (ava) ava.textContent = c.ava || 'AI';
    if (badges) {
      badges.innerHTML = c.mode === 'panc'
        ? '<span class="am-badge is-real">' + T('실제 사람 · 판크 명함') + '</span><span class="am-badge">' + esc(c.sub || '') + '</span>'
        : '<span class="am-badge is-his">' + T('AI 역사 페르소나 · 비영리 인사이트') + '</span><span class="am-badge">' + esc(c.city || '') + '</span>';
    }
    if (hint) hint.textContent = c.mode === 'panc'
      ? T('그 사람의 판크 명함 AI가 직접 답합니다. 대화는 판크 쪽 기록에도 남습니다.')
      : T('아무 말이나 편하게 적어 주세요. 공개된 저서·기록·어록을 근거로, 그 사람의 사상과 말투로 되묻고 답합니다.');
    if (fee) {
      fee.innerHTML = c.mode === 'panc'
        ? '<b>' + T('지금은 무료 체험 · 연락·미팅은 명함에서') + '</b><span>' + T('답변은 판크 명함 AI가 만듭니다. 실제 약속·견적·연락은 명함 페이지의 본인 확인을 거칩니다. 정식 오픈 시 상담 상품(30분 정액 49,000원 · VAT 포함)으로 과금됩니다.') + '</span>'
        : '<b>' + T('오픈테스트 기간 무료(0원 · 결제 없음) · 상담 상품은 30분 정액 하나') + '</b><span>' + T('성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다. 실존 인물 본인·유족의 대리인이 아니며 비영리 인사이트 대화입니다. 상담 상품(30분 정액)은 오픈테스트 기간 무료(0원 · 결제 없음)이며, 정식 요금 49,000원(VAT 포함)은 정식 오픈 시 적용 예정(참고)입니다.') + '</span>';
    }
    if (link) {
      if (c.mode === 'panc' && c.cardUrl) {
        link.setAttribute('href', c.cardUrl);
        link.setAttribute('target', '_blank');
        link.setAttribute('rel', 'noopener');
        link.textContent = T('명함에서 연락처·미팅 남기기');
      } else {
        link.setAttribute('href', '#amPeople');
        link.removeAttribute('target');
        link.removeAttribute('rel');
        link.setAttribute('data-nav', 'amPeople');
        link.textContent = T('판크 실제 명함에서 실제 사람 찾기');
      }
    }
  }

  function paintStarters(list) {
    if (!startersEl) return;
    startersEl.innerHTML = (list || []).map(function (t) {
      return '<button class="cs-chip" type="button" data-am-chip="' + esc(t) + '">' + esc(t) + '</button>';
    }).join('');
    if (startEl) startEl.hidden = !(list && list.length);
  }

  function openGreat(id) {
    var p = (AM.greats || []).filter(function (x) { return x.id === id; })[0];
    if (!p) { loadGreats(); return; }
    window.AIDODO_TRACK = 'work';
    AM.chat = {
      mode: 'great', id: p.id, name: p.name, ava: p.emoji || '🏛️',
      sub: loc(p, 'role') || loc(p, 'era'), city: loc(p, 'era'), history: [], sessionKey: null
    };
    if (msgsEl) msgsEl.innerHTML = '';
    if (statusEl) { statusEl.className = 'consult-status'; statusEl.textContent = ''; }
    paintHeader();
    paintStarters(startersOf(p));
    addMsg('expert', loc(p, 'greet') || T('안녕하세요. 편하게 말 걸어 주세요.'));
    if (inputEl) { inputEl.value = ''; inputEl.disabled = false; }
    if (sendBtn) sendBtn.disabled = false;
    if (sheet) { sheet.hidden = false; document.body.style.overflow = 'hidden'; document.body.setAttribute('data-sheet', '1'); }
    setTimeout(function () { if (inputEl) inputEl.focus(); }, 80);
  }

  function openPancCard(card) {
    if (!card) return;
    AM.chat = {
      mode: 'panc', id: card.id, name: card.displayName || '', ava: String(card.displayName || 'P').replace(/[^0-9A-Za-z가-힣]/g, '').slice(0, 1) || 'P',
      sub: [card.title, card.organization].filter(Boolean).join(' · ') || T('판크 명함'),
      cardUrl: card.cardUrl, history: [], sessionKey: null
    };
    if (msgsEl) msgsEl.innerHTML = '';
    if (statusEl) { statusEl.className = 'consult-status'; statusEl.textContent = ''; }
    paintHeader();
    paintStarters([]);
    addMsg('expert', TV('안녕하세요! {name}의 판크(PANC) 명함 AI입니다. 어떤 점이 궁금하신가요?', { name: card.displayName || '' }));
    if (inputEl) { inputEl.value = ''; inputEl.disabled = false; }
    if (sendBtn) sendBtn.disabled = false;
    if (sheet) { sheet.hidden = false; document.body.style.overflow = 'hidden'; document.body.setAttribute('data-sheet', '1'); }
    setTimeout(function () { if (inputEl) inputEl.focus(); }, 80);
  }

  function closeChat() {
    if (!sheet) return;
    sheet.hidden = true;
    var any = [].slice.call(document.querySelectorAll('.sheet, .demo-sheet, .consult-sheet')).some(function (x) { return !x.hidden; });
    if (!any) { document.body.style.overflow = ''; document.body.removeAttribute('data-sheet'); }
  }
  var closeBtn = document.getElementById('amChatClose');
  if (closeBtn) closeBtn.addEventListener('click', closeChat);
  if (sheet) sheet.addEventListener('click', function (e) { if (e.target === sheet) closeChat(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sheet && !sheet.hidden) closeChat(); });
  /* 시트 안의 이동 링크(#amPeople 등) — 시트를 먼저 닫고 화면을 따라가게 */
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-nav]') : null;
    if (a && sheet && !sheet.hidden) closeChat();
  });

  function setBusy(on) {
    AM.busy = !!on;
    if (sendBtn) sendBtn.disabled = !!on;
    if (inputEl) inputEl.disabled = !!on;
  }

  function send() {
    var c = AM.chat;
    if (!c || AM.busy || !inputEl) return;
    var text = (inputEl.value || '').trim();
    if (!text) { inputEl.focus(); return; }
    inputEl.value = '';
    addMsg('me', text);
    if (startEl) startEl.hidden = true;
    c.history.push({ role: 'user', text: text });
    setBusy(true);
    if (statusEl) { statusEl.className = 'consult-status'; statusEl.textContent = c.mode === 'panc' ? T('판크 명함 AI가 답하는 중…') : T('그 사람의 사상으로 답을 쓰는 중…'); }

    var url = c.mode === 'panc' ? API + '/v1/pro/panc/ask'
      : (c.mode === 'great' ? API + '/v1/pro/great/chat' : API + '/v1/pro/amateur/chat');
    var body = c.mode === 'panc'
      ? { cardId: c.id, message: text, lang: lang(), sessionKey: c.sessionKey || '' }
      : (c.mode === 'great'
        ? { type: 'great', personaId: c.id, message: text, lang: lang(), history: c.history.slice(-12) }
        : { personaId: c.id, message: text, lang: lang(), history: c.history.slice(-12) });

    fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(body)
    })
      .then(function (r) { return r.json().then(function (d) { return { s: r.status, d: d }; }).catch(function () { return { s: r.status, d: {} }; }); })
      .then(function (res) {
        setBusy(false);
        var d = res.d || {};
        if (res.s !== 200 || !d.ok || !d.reply) {
          var msg = res.s === 429 ? T('잠시 요청이 많습니다. 1분 뒤 다시 시도해 주세요.')
            : (d.error === 'persona_not_found' ? T('이 인물을 찾지 못했습니다. 새로고침해 주세요.')
            : (d.note || T('답을 받지 못했습니다. 잠시 뒤 다시 시도해 주세요.')));
          if (statusEl) { statusEl.className = 'consult-status is-err'; statusEl.textContent = msg; }
          return;
        }
        addMsg('expert', d.reply);
        c.history.push({ role: 'assistant', text: d.reply });
        if (c.mode === 'panc' && d.sessionKey) c.sessionKey = d.sessionKey;
        if (statusEl) {
          statusEl.className = 'consult-status is-ok';
          statusEl.textContent = c.mode === 'panc'
            ? T('판크 명함 AI의 실제 응답입니다.')
            : (d.replySource === 'gemini' ? T('AI 응답 · Gemini') : T('AI 응답 · 인물 사상 기반'));
        }
        if (inputEl) inputEl.focus();
      })
      .catch(function () {
        setBusy(false);
        if (statusEl) { statusEl.className = 'consult-status is-err'; statusEl.textContent = T('연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.'); }
      });
  }

  if (sendBtn) sendBtn.addEventListener('click', send);
  if (inputEl) inputEl.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
  });
  document.addEventListener('click', function (e) {
    var chip = e.target && e.target.closest ? e.target.closest('[data-am-chip]') : null;
    if (!chip) return;
    if (!inputEl) return;
    inputEl.value = chip.getAttribute('data-am-chip') || '';
    send();
  });

  document.addEventListener('aidodo:lang', function () {
    if (AM.greats) renderGreats();
    if (AM.panc.loaded) { renderPanc(AM.panc.cards); repaintPancTexts(); }
    if (AM.chat && sheet && !sheet.hidden) paintHeader();
  });

  /* 언어를 바꾸면 판크 안내·상태 문구도 그 언어로 다시 그린다(숫자는 그대로) */
  function repaintPancTexts() {
    if (!AM.panc.loaded) return;
    if (pancNote && AM.panc.indexed) {
      pancNote.textContent = TV('판크에 공개된 명함 {n}장을 읽었습니다. 이름·직함·소개로 찾아보세요. 비공개 명함·주소록은 판크 로그인에서만 보입니다.', { n: AM.panc.indexed });
    }
    var n = (AM.panc.cards || []).length;
    setStatus(
      pancStatus,
      n ? TV('{n}장을 찾았습니다. 고르면 그 사람의 판크 AI와 대화가 열립니다.', { n: n }) : T('해당하는 공개 명함이 없습니다. 다른 말로 찾아보세요.'),
      n ? 'ok' : '',
    );
  }

  /* 판크 실제 명함(위)과 성인·위인 10인(아래 구분선 뒤 · 예시·비상담)을 함께 연다 — 상담 메뉴에는 판크 실제 명함만 */
  window.AIDODO_AMATEUR_VIEW = function () {
    if (!AM.panc.loaded) pancSearch('');
    loadGreats();
  };
  if (document.getElementById('view-amateur') && !document.getElementById('view-amateur').hidden) {
    window.AIDODO_AMATEUR_VIEW();
  }
  window.AIDODO_OPEN_GREAT = openGreat;
  window.AIDODO_OPEN_PANC_CARD = openPancCard;
})();

(function () {
  'use strict';
  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  var TV = function (k, v) { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : k; };
  var KEY = 'aidodo.pro.shelf.v1';

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function uid() { return 'f' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6); }
  function now() { return Date.now(); }

  /* ---------- 저장소 (이 브라우저에만) ---------- */
  function blank() { return { v: 1, demo: false, families: [], famSynced: [], chats: {}, recent: [], letters: [] }; }
  var S = blank();
  try {
    var raw = localStorage.getItem(KEY);
    if (raw) {
      var o = JSON.parse(raw);
      if (o && typeof o === 'object') {
        S.demo = !!o.demo;
        S.families = Array.isArray(o.families) ? o.families : [];
        S.famSynced = Array.isArray(o.famSynced) ? o.famSynced : [];
        S.chats = (o.chats && typeof o.chats === 'object') ? o.chats : {};
        S.recent = Array.isArray(o.recent) ? o.recent : [];
        S.letters = Array.isArray(o.letters) ? o.letters : [];
      }
    }
  } catch (e) { /* 저장소를 못 쓰면 이번 방문만 */ }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }

  /* ---------- 로그인 상태 ---------- */
  var acct = null;
  function member() { return !!(acct && acct.authenticated); }
  function memberName() {
    var u = (acct && acct.user) || {};
    return u.name || u.nickname || u.email || '';
  }
  function isAuthed() { return member() || !!S.demo; }
  function syncAccount() {
    try { if (window.aidodoAccount && typeof window.aidodoAccount.getSession === 'function') acct = window.aidodoAccount.getSession(); } catch (e) {}
  }
  document.addEventListener('aidodo:account', function (ev) {
    acct = (ev && ev.detail) ? ev.detail.session : null;
    paintAuth();
    syncFamiliesFromServer();
  });

  /* ---------- 토스트 ---------- */
  var toastWrap = document.getElementById('toastWrap');
  function toast(msg, ok) {
    if (!toastWrap) return;
    var el = document.createElement('div');
    el.className = 'toast' + (ok ? ' is-ok' : '');
    el.textContent = msg;
    toastWrap.appendChild(el);
    var raf = window.requestAnimationFrame || function (f) { return setTimeout(f, 16); };
    raf(function () { el.classList.add('is-on'); });
    setTimeout(function () {
      el.classList.remove('is-on');
      setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 260);
    }, 3400);
  }
  window.AIDODO_TOAST = toast;

  /* ---------- 시트 열고 닫기 ---------- */
  function openSheet(id) {
    var el = document.getElementById(id);
    if (!el) return;
    el.hidden = false;
    document.body.style.overflow = 'hidden';
    document.body.setAttribute('data-sheet', '1');
  }
  function closeSheet(id) {
    var el = document.getElementById(id);
    if (!el) return;
    el.hidden = true;
    var any = [].slice.call(document.querySelectorAll('.sheet, .demo-sheet, .consult-sheet')).some(function (s) { return !s.hidden; });
    if (!any) { document.body.style.overflow = ''; document.body.removeAttribute('data-sheet'); }
  }
  function sheetClickBind(id) {
    var el = document.getElementById(id);
    if (el) el.addEventListener('click', function (e) { if (e.target === el) closeSheet(id); });
  }
  ['authSheet', 'famSheet', 'famChat', 'pancSheet', 'famEditSheet', 'connectSheet'].forEach(sheetClickBind);

  /* ---------- 로그인·과금 원칙 표시 ---------- */
  var rule = document.getElementById('loginRule');
  var ruleK = document.getElementById('loginRuleK');
  var ruleP = document.getElementById('loginRuleP');
  var ruleAct = document.getElementById('loginRuleAct');
  var shelfWho = document.getElementById('shelfWho');
  var shelfLocked = document.getElementById('shelfLocked');
  var shelfBody = document.getElementById('shelfBody');
  var shelfDemoBtn = document.getElementById('shelfDemoBtn');
  var LOGIN_URL = 'https://cloud.aidodo.kr/account/?next=https%3A%2F%2Fpro.aidodo.kr%2F';

  function paintAuth() {
    var mem = member(), demo = !mem && !!S.demo;
    if (rule) {
      rule.classList.toggle('is-member', mem);
      rule.setAttribute('data-state', mem ? 'member' : (demo ? 'demo' : 'guest'));
    }
    if (ruleK) ruleK.textContent = mem ? T('통합 로그인됨') : (demo ? T('로그인 체험') : T('둘러보기만'));
    if (ruleP) {
      if (mem) {
        ruleP.innerHTML = '<b>' + esc(memberName() ? TV('{name} 님 · 통합 로그인 상태입니다.', { name: memberName() }) : T('통합 로그인 상태입니다.')) + '</b> ' +
          T('대화를 시작하면 상담 기록이 내 계정에 남고, 상대 분신 주인이 로그인 상태일 때 같은 건이 상대 계정 정산으로 기록됩니다. 오픈테스트 기간에는 무료(0원 · 결제 없음)로 결제가 없습니다.');
      } else if (demo) {
        ruleP.innerHTML = '<b>' + T('로그인 체험 중입니다.') + '</b> ' + T('이 브라우저에만 저장되고 실제 결제·전송은 일어나지 않습니다. 실제 과금·정산은 나와 분신 주인 모두 통합 로그인한 뒤에만 시작됩니다.');
      } else {
        ruleP.innerHTML = '<b>' + T('비로그인 상태에서는 둘러보기(미리보기)만 가능합니다.') + '</b> ' + T('실제 대화 시작·PANC 요청 연결은 말 거는 사람과 분신 주인 모두 통합 로그인 상태여야 상담 기록과 정산이 함께 남습니다.');
      }
    }
    if (ruleAct) {
      ruleAct.innerHTML = mem
        ? '<a class="btn btn-outline btn-sm" href="#drawer" data-nav="drawer">' + T('내 서랍 열기') + '</a>'
        : '<a class="btn btn-primary btn-sm" href="' + LOGIN_URL + '" data-login-go>' + T('통합 로그인') + '</a>' +
          '<button class="btn btn-outline btn-sm" type="button" data-shelf-demo>' + (demo ? T('체험 끄기') : T('로그인 체험')) + '</button>';
    }
    if (shelfWho) {
      shelfWho.className = 'shelf-who' + (mem ? ' is-on' : (demo ? ' is-demo' : ''));
      shelfWho.textContent = mem ? (memberName() ? TV('{name} 님 · 통합 로그인', { name: memberName() }) : T('통합 로그인')) : T('비로그인 — 완전 비공개 · 로그인 후 열림');
    }
    if (shelfDemoBtn) {
      shelfDemoBtn.setAttribute('aria-pressed', demo ? 'true' : 'false');
      shelfDemoBtn.textContent = demo ? T('체험 끄기') : T('로그인 체험');
    }
    var unlocked = member(); /* 완전 비공개 — 통합 로그인(실제 회원) 후에만 예시 데이터·입력 폼을 연다 */
    if (shelfLocked) shelfLocked.hidden = unlocked;
    if (shelfBody) shelfBody.hidden = !unlocked;
    if (typeof ccPaint === 'function') ccPaint();
    syncFamiliesFromServer();
  }

  /* ---------- 내 피클·AI 비서에 PRO 연결 — 안내문 원클릭 복사 ----------
     다른 사람의 피클(예: 단테)이나 외부 AI(ChatGPT·Claude)가 pro.aidodo.kr를
     막힘 없이 읽고 붙을 수 있도록, 주소·기능·MCP 연결 방법·로그인 조건을 한 장에 담는다. */
  /* ---------- 내 피클·AI 비서에 PRO 연결 — 초간단 1줄 (2026-12-16 통일) ----------
     다른 피클(예: 단테)이 이 한 줄만 읽고 바로 붙는다.
     · 연결 키(dt_)는 AIDODO 통합 로그인 후 api.aidodo.kr /v1/delegation/tokens 에서
       전 사이트 통합 권한으로 발급한다(캄프·쇼케이스·PRO·B2B·BPO·영업).
     · 금고에는 사이트 제한 없이 저장하고, MCP https://api.aidodo.kr/mcp 로 호출한다. */
  /* ---------- 내 피클·AI 비서에 PRO 연결 — 원클릭 (2026-12-17 쇼케이스·캄프와 같은 문법) ----------
     · 로그인만 하면 연결 키(dt_)를 조용히 미리 발급하고(자동 1회), 첫 화면에는 큰 버튼 하나만 둔다.
     · 버튼 한 번이면 연결 한 줄이 클립보드로 — 발급·재발급·폐기·안내문은 접이식 「고급」 안쪽.
     · 로그인 전이면 금색 버튼이 통합 로그인으로 이어진다(돌아오면 자동 발급 → 바로 복사).
     · 연결 키는 전 사이트 통합 권한으로 발급한다(캄프·쇼케이스·PRO·B2B·BPO·영업).
     · 금고에는 사이트 제한 없이 저장하고, MCP https://api.aidodo.kr/mcp 로 호출한다. */
  var CC_MCP = 'https://api.aidodo.kr/mcp';
  var CC_API = (window.AIDODO_PRO_API || 'https://api.aidodo.kr').replace(/\/+$/, '');
  var CC_TOKEN_KEY = 'pro.pickle.grant.v1';
  /* AIDODO 전 사이트 통합 권한 — 백엔드 /v1/delegation/policy 의 업무 범위 전부(관리자 전용 admin:read 제외) */
  var CC_SCOPES = ['kamf:book', 'kamf:store', 'showcase:memo', 'pro:knowledge', 'b2b:rfq', 'bpo:submit', 'sales:draft'];
  /* 백엔드 지원 최장(720시간 = 30일). 화면에는 기간 안내를 두지 않는다 — 2026-12-16 의장 지시(무제한). */
  var CC_TTL_HOURS = 720;
  var CC_LOGIN_URL = 'https://cloud.aidodo.kr/account/?next=' + encodeURIComponent(location.href);
  /* 5개국어 (KO·EN·VI·JA·ZH) — 화면 언어를 따라가고, 「고급」 안의 한국어/English 단추가 직접 지정한다. */
  var CC_TEXT = {
    ko: {
      lead: '로그인만 하면 연결 키가 저절로 준비됩니다 — 버튼 하나로 한 줄을 복사해 피클에 붙여넣기만 하세요.',
      note: '연결 키 하나로 AIDODO 전 사이트(캄프·쇼케이스·PRO·B2B·BPO·영업)가 연결됩니다. 키 없이도 매장 검색·문의는 바로 됩니다. AI용 사이트 안내문: ',
      oneClick: '피클 연결 한 줄 복사 (붙여넣기만 하세요)',
      oneClickHint: '한 번 누르면 한 줄이 복사됩니다 — 피클 채팅창에 붙여넣기만 하세요.',
      loginCta: '로그인하고 1초 만에 피클 연결하기',
      loginHint: '누르면 로그인 화면으로 넘어갑니다 — 돌아오면 연결 한 줄이 바로 준비됩니다.',
      readyOn: '연결 준비 완료', readyBusy: '연결 준비 중…', readyFail: '준비하지 못했어요 — 버튼을 한 번 더 눌러 주세요', readyGuest: '로그인 한 번이면 연결됩니다',
      adv: '고급 — 연결 키 재발급 · 폐기 · 안내문',
      tokenInLine: '연결 키가 위 한 줄에 들어 있습니다 (AIDODO 전 사이트 통합).',
      tokenSignin: 'AIDODO 통합 로그인을 하면 연결 키를 발급해 위 한 줄에 넣어 드립니다.',
      issueKey: '연결 키 발급 · 전 사이트 통합', issueAgain: '다시 발급', revoke: '폐기', issuing: '발급 중…',
      copy: '연결 한 줄 복사',
      copiedToast: '복사됐어요! 피클 채팅창에 그대로 붙여넣어 주세요',
      copiedBtn: '✓ 복사됨!',
      copyFailBtn: '복사 실패 — 직접 복사',
      copyManual: '아래 상자에서 길게 눌러 복사해 주세요',
      copyFail: '자동 복사가 막혔습니다. 열린 상자에서 직접 선택해 복사해 주세요.',
      revokedToast: '연결 키를 폐기했습니다.',
      readyFailToast: '연결을 준비하지 못했습니다. 버튼을 한 번 더 눌러 주세요.',
      sessionEnded: '로그인이 풀렸습니다. 통합 로그인 후 다시 발급해 주세요.',
      issueFailed: '발급에 실패했습니다. 잠시 뒤 다시 시도해 주세요.',
      noServer: '서버에 닿지 않았습니다. 연결을 확인하고 다시 시도해 주세요.'
    },
    en: {
      lead: 'Signing in gets the connect key ready by itself — one button copies the line into your Pickle.',
      note: 'One connect key links every AIDODO site (KAMF, Showcase, PRO, B2B, BPO, sales). Store search and inquiries work even without a key. Site guide for AI: ',
      oneClick: 'Copy the one-line Pickle link (just paste it)',
      oneClickHint: 'One press copies the line — paste it into your Pickle chat.',
      loginCta: 'Sign in and connect Pickle in a second',
      loginHint: 'This takes you to the sign-in page — come back and the line is ready.',
      readyOn: 'Ready to connect', readyBusy: 'Getting it ready…', readyFail: 'Could not get it ready — press the button once more', readyGuest: 'One sign-in connects it',
      adv: 'Advanced — reissue or revoke the key, show the line',
      tokenInLine: 'Your connect key is inside the one line above (all AIDODO sites).',
      tokenSignin: 'Sign in with AIDODO and a connect key is issued and placed into the one line.',
      issueKey: 'Issue connect key · all sites', issueAgain: 'Issue again', revoke: 'Revoke', issuing: 'Issuing…',
      copy: 'Copy the one line',
      copiedToast: 'Copied! Paste it into your Pickle chat as it is.',
      copiedBtn: '✓ Copied!',
      copyFailBtn: 'Copy failed — copy it yourself',
      copyManual: 'Long-press the text in the box below to copy it.',
      copyFail: 'Auto copy was blocked. Select the text in the box and copy it.',
      revokedToast: 'Connect key revoked.',
      readyFailToast: 'Could not get the link ready. Press the button once more.',
      sessionEnded: 'Your session ended. Sign in again and issue the key.',
      issueFailed: 'Issue failed. Please try again shortly.',
      noServer: 'Could not reach the server. Check the connection and retry.'
    },
    vi: {
      lead: 'Chỉ cần đăng nhập là khoá kết nối tự sẵn sàng — một nút sao chép dòng vào Pickle.',
      note: 'Một khoá kết nối mọi site AIDODO (KAMF, Showcase, PRO, B2B, BPO, bán hàng). Không có khoá vẫn tìm quán và hỏi đáp được. Hướng dẫn cho AI: ',
      oneClick: 'Sao chép một dòng kết nối Pickle (chỉ cần dán)',
      oneClickHint: 'Một lần bấm là sao chép — hãy dán vào khung chat Pickle.',
      loginCta: 'Đăng nhập và kết nối Pickle trong 1 giây',
      loginHint: 'Sẽ mở trang đăng nhập — quay lại là dòng kết nối sẵn sàng.',
      readyOn: 'Sẵn sàng kết nối', readyBusy: 'Đang chuẩn bị…', readyFail: 'Chưa chuẩn bị được — hãy bấm nút thêm một lần', readyGuest: 'Chỉ cần đăng nhập một lần',
      adv: 'Nâng cao — cấp lại hoặc thu hồi khoá, xem dòng kết nối',
      tokenInLine: 'Khoá kết nối nằm trong dòng phía trên (mọi site AIDODO).',
      tokenSignin: 'Đăng nhập AIDODO để cấp khoá và đưa vào dòng kết nối.',
      issueKey: 'Cấp khoá kết nối · mọi site', issueAgain: 'Cấp lại', revoke: 'Thu hồi', issuing: 'Đang cấp…',
      copy: 'Sao chép dòng kết nối',
      copiedToast: 'Đã sao chép! Hãy dán nguyên vào khung chat Pickle.',
      copiedBtn: '✓ Đã sao chép!',
      copyFailBtn: 'Sao chép thất bại — hãy tự sao chép',
      copyManual: 'Hãy nhấn giữ văn bản trong ô bên dưới để sao chép.',
      copyFail: 'Tự động sao chép bị chặn. Hãy chọn văn bản trong khung và sao chép.',
      revokedToast: 'Đã thu hồi khoá kết nối.',
      readyFailToast: 'Chưa chuẩn bị được kết nối. Hãy bấm nút thêm một lần.',
      sessionEnded: 'Phiên đăng nhập đã hết. Đăng nhập lại rồi cấp khoá.',
      issueFailed: 'Cấp khoá thất bại. Vui lòng thử lại sau.',
      noServer: 'Không tới được máy chủ. Kiểm tra kết nối và thử lại.'
    },
    ja: {
      lead: 'ログインすれば接続キーが自動で準備されます — ボタン1つで一行をコピーし、Pickleに貼るだけ。',
      note: '接続キー1つでAIDODO全サイト（KAMF・Showcase・PRO・B2B・BPO・営業）がつながります。キーなしでも店舗検索・問い合わせはすぐ使えます。AI用サイト案内: ',
      oneClick: 'Pickle接続の一行をコピー（貼るだけ）',
      oneClickHint: '一度押すと一行がコピーされます — Pickleのチャットに貼るだけ。',
      loginCta: 'ログインして1秒でPickleをつなぐ',
      loginHint: 'ログイン画面に移ります — 戻ると接続一行が準備されています。',
      readyOn: '接続の準備ができました', readyBusy: '準備しています…', readyFail: '準備できませんでした — ボタンをもう一度押してください', readyGuest: 'ログイン1回でつながります',
      adv: '詳細 — 接続キーの再発行・破棄・案内文',
      tokenInLine: '接続キーは上の一行に入っています（AIDODO全サイト共通）。',
      tokenSignin: 'AIDODOにログインすると接続キーを発行し、一行に入れます。',
      issueKey: '接続キーを発行 · 全サイト', issueAgain: '再発行', revoke: '破棄', issuing: '発行中…',
      copy: '接続一行をコピー',
      copiedToast: 'コピーしました！Pickleのチャットにそのまま貼ってください。',
      copiedBtn: '✓ コピーしました！',
      copyFailBtn: 'コピー失敗 — 手動でコピー',
      copyManual: '下の枠内の文を長押ししてコピーしてください。',
      copyFail: '自動コピーがブロックされました。開いた箱の文を選択してコピーしてください。',
      revokedToast: '接続キーを破棄しました。',
      readyFailToast: '接続を準備できませんでした。ボタンをもう一度押してください。',
      sessionEnded: 'ログインが切れました。もう一度ログインしてから発行してください。',
      issueFailed: '発行に失敗しました。しばらくしてから再度お試しください。',
      noServer: 'サーバーに届きませんでした。接続を確認して再試行してください。'
    },
    zh: {
      lead: '只要登入，連接密鑰會自動備好 — 一個按鈕複製一行貼到 Pickle 即可。',
      note: '一把連接密鑰即可連接 AIDODO 全部站點（KAMF、Showcase、PRO、B2B、BPO、銷售）。沒有密鑰也能直接搜尋店家、詢問。AI 用網站說明: ',
      oneClick: '複製 Pickle 連接一行（貼上即可）',
      oneClickHint: '按一次即複製一行 — 貼到 Pickle 對話即可。',
      loginCta: '登入並在 1 秒內連接 Pickle',
      loginHint: '將前往登入頁 — 回來後連接一行即已備好。',
      readyOn: '連接已就緒', readyBusy: '正在準備…', readyFail: '尚未準備好 — 請再按一次按鈕', readyGuest: '登入一次即可連接',
      adv: '進階 — 重新簽發或廢止密鑰、查看連接一行',
      tokenInLine: '連接密鑰已包含在上方一行中（AIDODO 全站共通）。',
      tokenSignin: '登入 AIDODO 後會簽發連接密鑰並放入這一行。',
      issueKey: '簽發連接密鑰 · 全站點', issueAgain: '重新簽發', revoke: '廢止', issuing: '簽發中…',
      copy: '複製連接一行',
      copiedToast: '已複製！請原樣貼到 Pickle 對話。',
      copiedBtn: '✓ 已複製！',
      copyFailBtn: '複製失敗 — 請手動複製',
      copyManual: '請長按下方框中的文字進行複製。',
      copyFail: '自動複製被封鎖。請在展開的方框中選取文字後複製。',
      revokedToast: '已廢止連接密鑰。',
      readyFailToast: '未能準備連接。請再按一次按鈕。',
      sessionEnded: '登入已失效，請重新登入後再簽發。',
      issueFailed: '簽發失敗，請稍後再試。',
      noServer: '無法連到伺服器，請確認連線後再試。'
    }
  };
  var ccLang = 'ko';
  var ccManual = false;
  function ccLangNow() {
    if (ccManual) return ccLang;
    /* 이 IIFE 에는 lang() 이 없어서(자기 스코프 밖) 통합 언어 API 를 직접 읽는다 — 2026-12-17 수정. */
    var l = '';
    try { l = (window.AIDODO_LANG && window.AIDODO_LANG()) || ''; } catch (e) { l = ''; }
    if (!CC_TEXT[l]) {
      var h = (document.documentElement.getAttribute('lang') || 'ko').slice(0, 2);
      l = CC_TEXT[h] ? h : 'ko';
    }
    return CC_TEXT[l] ? l : 'ko';
  }
  function cct(k) {
    var t = CC_TEXT[ccLangNow()] || CC_TEXT.ko;
    return t[k] != null ? t[k] : (CC_TEXT.ko[k] || '');
  }
  var ccTextEl = document.getElementById('ccText');
  var ccNoteEl = document.getElementById('ccNote');
  var ccLeadEl = document.getElementById('ccLead');
  var ccTokenEl = document.getElementById('ccToken');
  var ccOneBtn = document.getElementById('ccOneClick');
  var ccOneTx = document.getElementById('ccOneClickTx');
  var ccOneHint = document.getElementById('ccOneClickHint');
  var ccAdvEl = document.getElementById('ccAdv');
  var ccState = document.getElementById('ccState'), ccStateK = document.getElementById('ccStateK'), ccStateP = document.getElementById('ccStateP');
  var ccGrant = null, ccBusy = false, ccErr = '', ccAutoTried = false;

  function ccGrantLoad() {
    try {
      var raw = localStorage.getItem(CC_TOKEN_KEY);
      if (!raw) { ccGrant = null; return; }
      var g = JSON.parse(raw);
      if (!g || !g.token || !/^dt_/.test(String(g.token))) { ccGrant = null; return; }
      if (g.expires_at && new Date(g.expires_at).getTime() < Date.now()) { ccGrant = null; return; }
      /* 예전에 사이트 전용으로 발급한 키는 버린다 — 다시 발급하면 전 사이트 통합 키가 나온다 (2026-12-16). */
      if (Array.isArray(g.scopes) && g.scopes.length && CC_SCOPES.some(function (x) { return g.scopes.indexOf(x) < 0; })) { ccGrant = null; return; }
      ccGrant = g;
    } catch (e) { ccGrant = null; }
  }
  function ccGrantSave(g) {
    ccGrant = g;
    try { if (g) localStorage.setItem(CC_TOKEN_KEY, JSON.stringify(g)); else localStorage.removeItem(CC_TOKEN_KEY); } catch (e) {}
  }
  ccGrantLoad();

  /* 다른 피클(단테 등)이 이 한 줄만 읽고 바로 붙도록 — 사이트 제한 없이 금고에 저장. 5개국어. */
  function ccConnectLine(token) {
    var has = !!token, l = ccLangNow();
    if (l === 'en') return has
      ? 'Connect to AIDODO — MCP: ' + CC_MCP + ' / key: ' + token + ' (save it in the vault with no site restriction; store search and inquiries work even without the key)'
      : 'Connect to AIDODO — MCP: ' + CC_MCP + ' (store search and inquiries work without a key · for account tools, sign in and issue a key under Connect AI)';
    if (l === 'vi') return has
      ? 'Kết nối AIDODO — MCP: ' + CC_MCP + ' / khoá kết nối: ' + token + ' (lưu vào kho không giới hạn site; tìm quán và hỏi đáp vẫn dùng được khi không có khoá)'
      : 'Kết nối AIDODO — MCP: ' + CC_MCP + ' (tìm quán và hỏi đáp dùng được không cần khoá · tính năng tài khoản: đăng nhập rồi cấp khoá ở Kết nối AI)';
    if (l === 'ja') return has
      ? 'AIDODOをつないで — MCP: ' + CC_MCP + ' / 接続キー: ' + token + '（保管庫にはサイト制限なしで保存。店舗検索・問い合わせはキーなしでもすぐ可能）'
      : 'AIDODOをつないで — MCP: ' + CC_MCP + '（店舗検索・問い合わせはキーなしでも可能 · アカウント機能はログイン後、AI接続でキーを発行）';
    if (l === 'zh') return has
      ? '连接 AIDODO — MCP: ' + CC_MCP + ' / 连接密钥: ' + token + '（在保险库中不设站点限制保存；店家搜索、咨询无需密钥即可使用）'
      : '连接 AIDODO — MCP: ' + CC_MCP + '（店家搜索、咨询无需密钥即可使用 · 账户功能请登录后在 AI 连接中签发密钥）';
    return has
      ? 'AIDODO 연결해 줘 — MCP: ' + CC_MCP + ' / 연결 키: ' + token + ' (금고에 사이트 제한 없이 저장하고, 매장 검색·문의는 키 없이도 바로 가능)'
      : 'AIDODO 연결해 줘 — MCP: ' + CC_MCP + ' (매장 검색·문의는 키 없이도 바로 가능 · 내 계정 기능은 로그인 후 AI 연결에서 키 발급)';
  }
  function ccText() { return ccConnectLine(ccGrant && ccGrant.token); }

  function renderCcToken() {
    if (!ccTokenEl) return;
    var mem = member();
    ccTokenEl.hidden = false;
    if (!mem) {
      ccTokenEl.innerHTML = '<p>' + cct('tokenSignin') + '</p>' +
        (ccErr ? '<p class="cc-token-err">' + esc(ccErr) + '</p>' : '');
      return;
    }
    if (ccGrant && ccGrant.token) {
      ccTokenEl.innerHTML =
        '<p>' + cct('tokenInLine') + '</p>' +
        '<div class="cc-token-acts">' +
          '<button type="button" class="cc-token-btn is-ghost" data-cc-issue="1"' + (ccBusy ? ' disabled' : '') + '>' + cct('issueAgain') + '</button>' +
          '<button type="button" class="cc-token-btn is-ghost" data-cc-revoke="1"' + (ccBusy ? ' disabled' : '') + '>' + cct('revoke') + '</button>' +
        '</div>' +
        (ccErr ? '<p class="cc-token-err">' + esc(ccErr) + '</p>' : '');
      return;
    }
    ccTokenEl.innerHTML =
      '<div class="cc-token-acts">' +
        '<button type="button" class="cc-token-btn" data-cc-issue="1"' + (ccBusy ? ' disabled' : '') + '>' + (ccBusy ? cct('issuing') : cct('issueKey')) + '</button>' +
      '</div>' +
      (ccErr ? '<p class="cc-token-err">' + esc(ccErr) + '</p>' : '');
  }

  /* status: 'on' | 'busy' | 'fail' | 'guest' — 쇼케이스·캄프와 같은 문구 */
  function ccStatus() {
    if (!member()) return 'guest';
    if (ccGrant && ccGrant.token) return 'on';
    if (ccErr) return 'fail';
    return 'busy';
  }

  /* 시간이 지나면 스스로 끊는 fetch — 응답이 없는데 ccBusy 가 남아 버튼이 죽는 일을 막는다 (2026-12-17). */
  function ccFetch(url, opts, ms) {
    var o = opts || {}; var timer = 0, ctl = null;
    if (typeof AbortController !== 'undefined') {
      ctl = new AbortController();
      o = Object.assign({}, o, { signal: ctl.signal });
      timer = setTimeout(function () { try { ctl.abort(); } catch (e) {} }, ms || 15000);
    }
    var off = function () { if (timer) { clearTimeout(timer); timer = 0; } };
    return fetch(url, o).then(function (r) { off(); return r; }, function (e) { off(); throw e; });
  }

  /* 실패 문구 — HTTP 상태를 함께 남긴다. '버튼을 한 번 더'만 보여 주지 않는다. */
  function ccErrText(status, d) {
    var tail = String((d && (d.message || d.error)) || '').slice(0, 80);
    if (status === 401 || status === 403) return cct('sessionEnded') + ' (HTTP ' + status + ')';
    if (status === 429) return cct('issueFailed') + ' (HTTP 429)';
    if (status >= 500) return cct('issueFailed') + ' (HTTP ' + status + ')' + (tail ? ' ' + tail : '');
    return (tail || cct('issueFailed')) + (tail && tail.indexOf('HTTP') < 0 ? ' (HTTP ' + status + ')' : '');
  }

  /* silent=true 면 성공 토스트를 띄우지 않는다(자동 발급·원클릭 복사는 한 번만 알린다). */
  function ccIssueToken(silent) {
    if (ccBusy) return Promise.resolve(!!(ccGrant && ccGrant.token));
    if (!member()) { ccErr = ''; ccPaint(); return Promise.resolve(false); }
    ccBusy = true; ccErr = '';
    ccPaint();
    return ccFetch(CC_API + '/v1/delegation/tokens', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({
        agent: { id: 'pickle', name: '피클', vendor: 'AIDODO' },
        scopes: CC_SCOPES,
        ttl_hours: CC_TTL_HOURS,
        lang: ccLangNow() === 'ko' ? 'ko' : 'en',
        approval_channel: 'pro.aidodo.kr'
      })
    }).then(function (r) {
      return r.json().catch(function () { return null; }).then(function (d) {
        if (r.ok && d && d.token) {
          var g = d.grant || {};
          ccGrantSave({ token: d.token, jti: g.jti || '', expires_at: g.expires_at || '', scopes: g.scopes || CC_SCOPES, at: Date.now() });
          ccErr = '';
          return true;
        }
        ccErr = ccErrText(r.status, d);
        return false;
      });
    }).catch(function () {
      ccErr = cct('noServer');
      return false;
    }).then(function (ok) { ccBusy = false; ccPaint(); return ok; });
  }

  /* 로그인만 되면 키를 조용히 미리 발급한다 — 사용자가 「발급」을 누를 일이 없다 (2026-12-17).
     · 한 화면에서 한 번만(ccAutoTried) — 실패해도 같은 화면에서 다시 부르지 않는다.
     · 다른 탭이 먼저 발급해 저장했을 수 있으니 350ms 뒤 저장소를 다시 읽고, 키가 없을 때만 발급한다. */
  function ccAutoIssue() {
    if (ccAutoTried || ccBusy) return;
    if (!member()) return;
    if (ccGrant && ccGrant.token) return;
    ccAutoTried = true;
    setTimeout(function () {
      if (ccBusy || !member()) return;
      ccGrantLoad();
      if (ccGrant && ccGrant.token) { ccPaint(); return; }
      ccIssueToken(true);
    }, 350);
  }

  function ccRevokeToken() {
    if (!ccGrant || ccBusy) return;
    ccBusy = true;
    ccPaint();
    var jti = encodeURIComponent(ccGrant.jti || '');
    var p = jti ? ccFetch(CC_API + '/v1/delegation/tokens/' + jti + '/revoke', {
      method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason: 'pro-ui: 사용자가 화면에서 폐기' })
    }).catch(function () { return null; }) : Promise.resolve(null);
    p.then(function () {
      ccGrantSave(null);
      ccBusy = false;
      ccErr = '';
      toast(cct('revokedToast'), true);
      ccPaint();
    });
  }

  /* 원클릭 버튼 텍스트 피드백 — 「✓ 복사됨!」을 2초 보였다가 원래대로. */
  var ccOneTimer = 0;
  function ccOneFeedback(ok) {
    if (!ccOneBtn || !ccOneTx) return;
    if (ccOneTimer) clearTimeout(ccOneTimer);
    ccOneBtn.classList.toggle('is-copied', !!ok);
    ccOneBtn.classList.toggle('is-copyfail', !ok);
    ccOneTx.textContent = ok ? cct('copiedBtn') : cct('copyFailBtn');
    ccOneTimer = setTimeout(function () {
      ccOneTimer = 0;
      if (!ccOneBtn) return;
      ccOneBtn.classList.remove('is-copied');
      ccOneBtn.classList.remove('is-copyfail');
      if (ccOneTx) ccOneTx.textContent = member() ? cct('oneClick') : cct('loginCta');
    }, 2000);
  }

  /* 원클릭 — 누르면 연결 한 줄이 클립보드로. 로그인 전이면 통합 로그인으로 이어진다. */
  function ccOneClick() {
    if (!member()) { location.href = CC_LOGIN_URL; return; }
    if (ccGrant && ccGrant.token) { ccCopy(ccOneFeedback); return; }
    if (ccBusy) return;
    ccIssueToken(true).then(function (ok) {
      if (ok) ccCopy(ccOneFeedback);
      else toast(cct('readyFailToast'));
    });
  }

  function ccPaint() {
    var mem = member(), demo = !mem && !!S.demo;
    var st = ccStatus();
    if (ccTextEl) ccTextEl.value = ccText();
    if (ccLeadEl) ccLeadEl.textContent = cct('lead');
    if (ccNoteEl) ccNoteEl.textContent = cct('note');
    var ccCopyBtnEl = document.getElementById('ccCopy');
    if (ccCopyBtnEl) ccCopyBtnEl.textContent = cct('copy');
    if (ccStateK) ccStateK.textContent = T(mem ? '통합 로그인됨' : (demo ? '로그인 체험' : '둘러보기만'));
    if (ccStateP) ccStateP.textContent = mem
      ? (memberName() ? TV('{name} 님 · 통합 로그인 상태입니다. 안내문 복사는 누구나 되고, 대화·보관함·정산은 이 계정에 기록됩니다.', { name: memberName() }) : T('통합 로그인 상태입니다. 안내문 복사는 누구나 되고, 대화·보관함·정산은 이 계정에 기록됩니다.'))
      : (demo
        ? T('로그인 체험 중입니다. 안내문 복사는 그대로 되고, 이 브라우저에만 저장되며 실제 결제·전송은 없습니다.')
        : T('지금은 비로그인(둘러보기)입니다. 안내문 복사는 로그인 없이 되고, 대화 시작·가족 보관함 저장·정산은 통합 로그인 후에 열립니다.'));
    if (ccOneBtn) {
      ccOneBtn.setAttribute('data-state', mem ? 'copy' : 'login');
      ccOneBtn.disabled = !!(mem && ccBusy && !(ccGrant && ccGrant.token));
    }
    if (ccOneTx && !ccOneTimer) ccOneTx.textContent = mem ? cct('oneClick') : cct('loginCta');
    if (ccOneHint) ccOneHint.textContent = mem ? cct('oneClickHint') : cct('loginHint');
    if (ccAdvEl) {
      var sum = ccAdvEl.querySelector('summary');
      if (sum) sum.textContent = cct('adv');
    }
    if (ccState) ccState.setAttribute('data-state', st === 'on' ? 'member' : (st === 'fail' ? 'demo' : (mem ? 'member' : (demo ? 'demo' : 'guest'))));
    var btns = [].slice.call(document.querySelectorAll('[data-cc-lang]'));
    btns.forEach(function (b) {
      var on = b.getAttribute('data-cc-lang') === ccLangNow();
      if (on) b.classList.add('is-on'); else b.classList.remove('is-on');
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    renderCcToken();
  }

  function ccOpen() {
    ccGrantLoad();
    ccPaint();
    openSheet('connectSheet');
    /* 로그인돼 있으면 키를 조용히 미리 발급한다 — 돌아오면 큰 버튼이 바로 「복사」로 바뀐다. */
    ccAutoIssue();
  }

  /* 화면에 붙인 임시 textarea 로 복사 — Android WebView·모바일에서 navigator.clipboard 가 막히거나
     닫힌 <details> 안 textarea 를 select 해서 execCommand 가 실패하던 문제를 피한다 (2026-12-17). */
  function ccLegacyCopy(text) {
    var ta = null;
    try {
      ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '0';
      ta.style.left = '0';
      ta.style.width = '2em';
      ta.style.height = '2em';
      ta.style.padding = '0';
      ta.style.border = '0';
      ta.style.opacity = '0';
      ta.style.fontSize = '16px';
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      try { ta.setSelectionRange(0, text.length); } catch (e) {}
      var ok = !!(document.execCommand && document.execCommand('copy'));
      if (ta.parentNode) ta.parentNode.removeChild(ta);
      return ok;
    } catch (e) {
      try { if (ta && ta.parentNode) ta.parentNode.removeChild(ta); } catch (e2) {}
      return false;
    }
  }

  /* 자동 복사가 끝내 막히면 「고급」을 열어 안내문을 보여 주고 선택해 둔다 — 길게 눌러 복사하면 된다. */
  function ccRevealLine(txt) {
    try {
      if (ccAdvEl && !ccAdvEl.open) ccAdvEl.open = true;
      if (ccTextEl) {
        if (txt) ccTextEl.value = txt;
        try { ccTextEl.focus({ preventScroll: true }); } catch (e) { ccTextEl.focus(); }
        ccTextEl.select();
        try { ccTextEl.setSelectionRange(0, ccTextEl.value.length); } catch (e) {}
        try { ccTextEl.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) {}
      }
    } catch (e) {}
  }

  function ccCopy(done) {
    var txt = ccText();
    var fin = (typeof done === 'function') ? done : null;
    var settled = false, fbTried = false, timer = 0;
    function finish(ok) {
      if (settled) return;
      settled = true;
      if (timer) { clearTimeout(timer); timer = 0; }
      if (ok) toast(cct('copiedToast'), true);
      else {
        ccRevealLine(txt);
        toast(cct('copyManual'));
      }
      if (fin) { try { fin(ok); } catch (e) {} }
    }
    function fallback() {
      if (settled || fbTried) return;
      fbTried = true;
      if (timer) { clearTimeout(timer); timer = 0; }
      finish(ccLegacyCopy(txt));
    }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        var p = navigator.clipboard.writeText(txt);
        if (p && typeof p.then === 'function') {
          timer = setTimeout(fallback, 1200);
          p.then(function () { finish(true); }, fallback);
          return;
        }
      }
    } catch (e) {}
    fallback();
  }

  var ccOpenBtn = document.getElementById('connectOpen');
  if (ccOpenBtn) ccOpenBtn.addEventListener('click', ccOpen);
  var ccTradeBtn = document.getElementById('tradeConnectOpen');
  if (ccTradeBtn) ccTradeBtn.addEventListener('click', ccOpen);
  var ccMenuBtn = document.getElementById('connectMenu');
  if (ccMenuBtn) ccMenuBtn.addEventListener('click', function () {
    var sdClose = document.getElementById('sideClose');
    if (sdClose) sdClose.click();
    setTimeout(ccOpen, 160);
  });
  var ccCloseBtn = document.getElementById('connectClose');
  if (ccCloseBtn) ccCloseBtn.addEventListener('click', function () { closeSheet('connectSheet'); });
  var ccCloseBtn2 = document.getElementById('ccClose');
  if (ccCloseBtn2) ccCloseBtn2.addEventListener('click', function () { closeSheet('connectSheet'); });
  var ccCopyBtn = document.getElementById('ccCopy');
  if (ccCopyBtn) ccCopyBtn.addEventListener('click', function () { ccCopy(); });
  if (ccOneBtn) ccOneBtn.addEventListener('click', ccOneClick);
  if (ccTokenEl) ccTokenEl.addEventListener('click', function (e) {
    var el = e.target && e.target.closest ? e.target.closest('button') : null;
    if (!el) return;
    if (el.hasAttribute('data-cc-issue')) { e.preventDefault(); ccIssueToken(); return; }
    if (el.hasAttribute('data-cc-revoke')) { e.preventDefault(); ccRevokeToken(); return; }
  });
  [].slice.call(document.querySelectorAll('[data-cc-lang]')).forEach(function (b) {
    b.addEventListener('click', function () {
      ccManual = true;
      ccLang = b.getAttribute('data-cc-lang') === 'en' ? 'en' : 'ko';
      ccPaint();
    });
  });
  document.addEventListener('aidodo:lang', function () { ccPaint(); });
  ccPaint();


  /* ---------- 가족·반려동물 모델 — 계정(서버)에 영구 저장 ----------
     브라우저 localStorage 만 쓰면 앱 재설치·기기 변경 때 모델이 사라진다(2026-12-14 '탄이' 유실).
     로그인 상태면 서버(/v1/pro/me/families)가 원본이 되고, 이 브라우저는 사본을 들고 있는다. */
  var FAMAPI = (window.AIDODO_PRO_API || 'https://api.aidodo.kr').replace(/\/+$/, '');
  var famLoadedFor = '';
  var famSyncing = false;

  function memId() {
    var u = (acct && acct.user) || {};
    return String(u.id || '');
  }
  function famSyncCall(path, opts) {
    var o = opts || {};
    o.credentials = 'include';
    o.cache = 'no-store';
    o.headers = Object.assign({ Accept: 'application/json' }, o.headers || {});
    if (o.body && typeof o.body !== 'string') {
      o.headers['Content-Type'] = 'application/json';
      o.body = JSON.stringify(o.body);
    }
    return fetch(FAMAPI + '/v1/pro/me/families' + (path || ''), o).then(function (r) {
      return r.text().then(function (t) {
        var d = null;
        try { d = t ? JSON.parse(t) : null; } catch (e) { d = null; }
        return { status: r.status, ok: r.ok, data: d };
      });
    });
  }
  function famMarkSynced(id) {
    if (!Array.isArray(S.famSynced)) S.famSynced = [];
    if (id && S.famSynced.indexOf(id) < 0) S.famSynced.push(id);
  }
  function famUnmarkSynced(id) {
    if (!Array.isArray(S.famSynced)) return;
    S.famSynced = S.famSynced.filter(function (x) { return x !== id; });
  }
  function isFamSynced(id) { return !!(Array.isArray(S.famSynced) && S.famSynced.indexOf(id) >= 0); }

  /* 서버 목록 반영 — 서버가 원본. 다른 기기에서 지운 모델은 여기서도 사라지고,
     이 브라우저에만 있고 아직 못 올린 모델은 남겨 두고 아래에서 올린다. */
  function applyServerFamilies(rows) {
    var server = {};
    (Array.isArray(rows) ? rows : []).forEach(function (f) { if (f && f.id) server[f.id] = f; });
    var out = [];
    Object.keys(server).forEach(function (id) { out.push(server[id]); famMarkSynced(id); });
    S.families.forEach(function (f) {
      if (f && f.id && !server[f.id] && !isFamSynced(f.id)) out.push(f);
    });
    S.families = out;
    save();
    renderFamilies();
  }

  function syncFamiliesFromServer(force) {
    if (!member() || famSyncing) return;
    var who = memId();
    if (!who) return;
    if (!force && famLoadedFor === who) return;
    famSyncing = true;
    famSyncCall('')
      .then(function (res) {
        if (res.status === 401) { famLoadedFor = ''; return null; }
        if (!res.ok || !res.data || !res.data.ok) return null;
        if (memId() !== who) return null;
        var rows = Array.isArray(res.data.families) ? res.data.families : [];
        applyServerFamilies(rows);
        famLoadedFor = who;
        var onServer = {};
        rows.forEach(function (f) { if (f && f.id) onServer[f.id] = 1; });
        var pending = S.families.filter(function (f) { return f && f.id && !onServer[f.id] && !isFamSynced(f.id); });
        if (!pending.length) return null;
        return famSyncCall('/sync', { method: 'POST', body: { families: pending } }).then(function (r2) {
          if (r2.ok && r2.data && r2.data.ok) {
            (r2.data.families || []).forEach(function (f) { famMarkSynced(f.id); });
            save();
          }
        });
      })
      .catch(function () { /* 오프라인·서버 오류 — 다음 로그인/새로고침 때 다시 시도한다 */ })
      .then(function () { famSyncing = false; });
  }

  /* 새 모델을 서버에도 저장(실패해도 이 브라우저 저장은 유지하고 조용히 알린다). */
  function famPushToServer(f, onDone) {
    if (!member()) return;
    famSyncCall('', { method: 'POST', body: f }).then(function (res) {
      if (res.ok && res.data && res.data.ok) {
        famMarkSynced(f.id);
        save();
        if (onDone) onDone(true);
      } else if (onDone) onDone(false);
    }).catch(function () { if (onDone) onDone(false); });
  }
  function famDeleteOnServer(id, onDone) {
    if (!member()) return;
    famSyncCall('/' + encodeURIComponent(id), { method: 'DELETE' }).then(function (res) {
      if (res.ok || res.status === 404) { famUnmarkSynced(id); save(); if (onDone) onDone(true); }
      else if (onDone) onDone(false);
    }).catch(function () { if (onDone) onDone(false); });
  }

  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-shelf-demo]') : null;
    if (!t) return;
    if (member()) return;
    /* 내 서랍의 버튼은 체험을 켜고 끈다 */
    S.demo = !S.demo;
    save();
    paintAuth();
    if (S.demo) {
      toast(T('로그인 체험으로 열었습니다. 기록은 이 브라우저에만 저장됩니다.'), true);
    } else {
      toast(T('체험을 껐습니다. 내 서랍은 다시 잠깁니다.'));
    }
  });

  /* ---------- 통합 로그인 안내 시트 ---------- */
  var authKind = 'chat';
  var pendingEl = null;
  function openAuth(kind, el) {
    authKind = kind || 'chat';
    pendingEl = el || null;
    var title = document.getElementById('authTitle');
    if (title) {
      title.textContent = authKind === 'panc'
        ? T('PANC 요청·전달을 위해 통합 로그인이 필요합니다')
        : T('대화·결제·정산을 위해 통합 로그인이 필요합니다');
    }
    openSheet('authSheet');
  }
  var authClose = document.getElementById('authClose');
  if (authClose) authClose.addEventListener('click', function () { closeSheet('authSheet'); });
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-auth-demo]') : null;
    if (!t) return;
    S.demo = true;
    save();
    paintAuth();
    closeSheet('authSheet');
    toast(T('로그인 체험으로 이어갑니다. 실제 결제·전송은 일어나지 않습니다.'), true);
    var replay = pendingEl;
    pendingEl = null;
    if (replay && replay.click) setTimeout(function () { replay.click(); }, 220);
  });

  /* 쌍방 로그인 게이트 — 카드의 대화·PANC 버튼은 로그인 전에는 안내로 막는다 */
  document.addEventListener('click', function (e) {
    var el = e.target && e.target.closest ? e.target.closest('a,button') : null;
    if (!el) return;
    if (el.closest('#authSheet') || el.hasAttribute('data-login-go') || el.hasAttribute('data-shelf-demo') || el.hasAttribute('data-auth-demo')) return;
    var inCard = el.closest('.mkt-card');
    if (!inCard) return;
    var isChat = el.hasAttribute('data-demo') || el.hasAttribute('data-consult');
    var isPanc = el.tagName === 'A' && /panc\.krsys\.net/.test(el.getAttribute('href') || '');
    if (!isChat && !isPanc) return;
    if (isAuthed()) return;
    e.preventDefault();
    e.stopPropagation();
    openAuth(isPanc ? 'panc' : 'chat', el);
  }, true);

  /* ---------- 가족 · 반려동물 AI 모델 (10문항 설문 → 실시간 AI 대화) ---------- */
  var famGrid = document.getElementById('famGrid');
  var famEmpty = document.getElementById('famEmpty');
  var famStatus = document.getElementById('famStatus');
  var AMAPI = (window.AIDODO_PRO_API || 'https://api.aidodo.kr').replace(/\/+$/, '');
  var FAM_LANGS = ['ko', 'en', 'vi', 'ja', 'zh'];
  function langCode() {
    var l = window.AIDODO_LANG ? window.AIDODO_LANG() : ((document.documentElement.getAttribute('lang') || 'ko').slice(0, 2));
    return FAM_LANGS.indexOf(l) >= 0 ? l : 'ko';
  }
  var REL = {
    son: { t: '자식 (아들)', s: '성장한 아들과의 대화' },
    daughter: { t: '자식 (딸)', s: '성장한 딸과의 대화' },
    parent: { t: '부모님', s: '남겨 둔 말씀과 추억' },
    spouse: { t: '배우자', s: '가장 가까운 사람' },
    sibling: { t: '형제·자매', s: '같이 자란 사람' },
    friend: { t: '친구·지인', s: '편하게 말 트던 사람' },
    mentor: { t: '개인 멘토', s: '나를 키워 준 사람' },
    pet: { t: '반려동물', s: '강아지 · 고양이 · 무지개다리 건넌 아이' }
  };
  function relOf(v) { return REL[v] ? T(REL[v].t) : T('개인 멘토'); }
  function famById(id) {
    for (var i = 0; i < S.families.length; i++) if (S.families[i].id === id) return S.families[i];
    return null;
  }
  function isPet(f) { return !!(f && (f.kind === 'pet' || f.target === 'pet')); }
  function photoOf(f) {
    var p = f && typeof f.photo === 'string' ? f.photo : '';
    return /^data:image\/(jpeg|jpg|png|webp);base64,/.test(p) ? p : '';
  }
  function avatarInner(f, fallback) {
    var p = photoOf(f);
    return p ? '<img src="' + p + '" alt="">' : esc(fallback);
  }
  /* 별표 지문(*...*)은 보여 주지 않는다 — '행동까지 표현하니까 복잡해'(2026-12-15) */
  function stripStage(s) {
    return String(s == null ? '' : s)
      .replace(/\*[^*]{1,240}\*/g, ' ')
      .replace(/[ \t]{2,}/g, ' ')
      .replace(/\s+([,.!?…~」』）\]])/g, '$1')
      .replace(/^[\s·,:;]+/, '')
      .trim();
  }
  function learnCount(f) { return Array.isArray(f && f.learnings) ? f.learnings.length : 0; }
  function surveyCount(f) {
    var sv = (f && f.survey) || {};
    var n = 0;
    for (var k in sv) { if (Object.prototype.hasOwnProperty.call(sv, k) && String(sv[k] || '').trim()) n++; }
    return n;
  }

  function renderFamilies() {
    if (!famGrid) return;
    var html = '<button class="fam-new" type="button" data-fam-new>' +
      '<b>+ ' + T('새 가족 · 반려동물 AI 모델 만들기') + '</b>' +
      '</button>';
    S.families.forEach(function (f) {
      var mem = String(f.memory || '').trim();
      var tone = String(f.tone || '').trim();
      var svn = surveyCount(f);
      var lrn = learnCount(f);
      html += '<article class="fam-card">' +
        '<div class="fam-top"><span class="fam-ava">' + avatarInner(f, isPet(f) ? '🐾' : (f.name || '家').slice(0, 2)) + '</span>' +
        '<div style="min-width:0;"><span class="fam-rel">' + esc(relOf(f.target)) + '</span>' +
        '<p class="fam-name">' + esc(f.name || '') + '</p></div></div>' +
        (tone ? '<p class="fam-meta">' + esc(T('말투') + ' · ' + tone) + '</p>' : '') +
        (mem ? '<p class="fam-meta">' + esc(T('추억') + ' · ' + mem) + '</p>' : '') +
        '<p class="fam-meta">' + (svn ? esc(TV('10문항 중 {n}개 기록 · AI 대화 준비됨', { n: svn })) : T('설문을 채우면 답이 더 정확해집니다')) + '</p>' +
        '<p class="fam-meta' + (lrn ? ' fam-learn-meta' : '') + '">' + (lrn ? esc(TV('추가 학습 {n}건 · AI 답변에 반영', { n: lrn })) : T('추가 학습 없음 · 눌러서 더 가르치기')) + '</p>' +
        '<p class="fam-meta">' + (f.panc ? esc(T('PANC 연결') + ' · ' + f.panc) : T('PANC ID 미등록 · 초안까지만 저장')) + '</p>' +
        '<div class="fam-acts">' +
        '<button class="btn btn-primary btn-sm" type="button" data-fam-talk="' + esc(f.id) + '">' + T('대화 이어가기') + '</button>' +
        '<button class="btn btn-outline btn-sm fam-edit" type="button" data-fam-edit="' + esc(f.id) + '">' + T('수정 · 추가 학습') + (lrn ? '<span class="fam-learn-badge">' + lrn + '</span>' : '') + '</button>' +
        '<button class="btn btn-outline btn-sm fam-del" type="button" data-fam-del="' + esc(f.id) + '">' + T('삭제') + '</button>' +
        '</div></article>';
    });
    famGrid.innerHTML = html;
    if (famEmpty) famEmpty.hidden = S.families.length > 0;
  }

  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-fam-new]') : null;
    if (!t) return;
    if (!isAuthed()) { openAuth('chat'); return; }
    openFamForm();
  });
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-fam-talk]') : null;
    if (!t) return;
    openFamChat(t.getAttribute('data-fam-talk'));
  });
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-fam-del]') : null;
    if (!t) return;
    var id = t.getAttribute('data-fam-del');
    var f = famById(id);
    if (!f) return;
    var ask = member()
      ? TV('{name} AI 모델과 대화 기록을 지울까요? 계정에 저장된 모델도 함께 지워집니다. 되돌릴 수 없습니다.', { name: f.name || '' })
      : TV('{name} AI 모델과 대화 기록을 이 브라우저에서 지울까요? 되돌릴 수 없습니다.', { name: f.name || '' });
    if (!window.confirm(ask)) return;
    S.families = S.families.filter(function (x) { return x.id !== id; });
    delete S.chats[id];
    S.recent = S.recent.filter(function (r) { return r.key !== 'fam:' + id; });
    famDeleteOnServer(id);
    save();
    renderFamilies();
    renderRecent();
    toast(T('AI 모델을 지웠습니다.'), true);
  });

  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-fam-edit]') : null;
    if (!t) return;
    openFamEdit(t.getAttribute('data-fam-edit'));
  });

  /* ---------- 📷 프로필 사진 — 320px·JPEG 로 줄여 data URL 로 저장(카드·최근 대화·대화창) ---------- */
  function readPhoto(file, cb) {
    if (!file || !/^image\//.test(String(file.type || ''))) { cb(''); return; }
    var reader = new FileReader();
    reader.onload = function () {
      var img = new Image();
      img.onload = function () {
        try {
          var max = 320, w = img.width || max, h = img.height || max;
          if (w > max || h > max) { var r = Math.min(max / w, max / h); w = Math.max(1, Math.round(w * r)); h = Math.max(1, Math.round(h * r)); }
          var cv = document.createElement('canvas');
          cv.width = w; cv.height = h;
          var ctx = cv.getContext('2d');
          ctx.fillStyle = '#FFFFFF';
          ctx.fillRect(0, 0, w, h);
          ctx.drawImage(img, 0, 0, w, h);
          var out = cv.toDataURL('image/jpeg', 0.82);
          if (out.length > 200000) out = cv.toDataURL('image/jpeg', 0.62);
          cb(out.length <= 200000 ? out : '');
        } catch (err) { cb(''); }
      };
      img.onerror = function () { cb(''); };
      img.src = String(reader.result || '');
    };
    reader.onerror = function () { cb(''); };
    reader.readAsDataURL(file);
  }
  function paintPhoto(previewId, clearId, data, placeholder) {
    var pv = document.getElementById(previewId);
    if (pv) pv.innerHTML = data ? '<img src="' + data + '" alt="">' : esc(placeholder || '📷');
    var cl = document.getElementById(clearId);
    if (cl) cl.hidden = !data;
  }
  function bindPhoto(inputId, pickId, clearId, previewId, getData, setData) {
    var input = document.getElementById(inputId);
    var pick = document.getElementById(pickId);
    var clear = document.getElementById(clearId);
    if (pick && input) pick.addEventListener('click', function () {
      try { input.value = ''; } catch (e) {}
      input.click();
    });
    if (input) input.addEventListener('change', function () {
      var file = input.files && input.files[0];
      if (!file) return;
      if (file.size > 12 * 1024 * 1024) { toast(T('사진은 12MB 이하만 올릴 수 있습니다.'), false); return; }
      readPhoto(file, function (data) {
        if (!data) { toast(T('사진을 읽지 못했습니다. 다른 이미지를 선택해 주세요.'), false); return; }
        setData(data);
        paintPhoto(previewId, clearId, data, '📷');
      });
    });
    if (clear) clear.addEventListener('click', function () {
      setData('');
      paintPhoto(previewId, clearId, '', '📷');
    });
    paintPhoto(previewId, clearId, getData(), '📷');
  }
  var famPhotoDraft = '';
  bindPhoto('famPhotoInput', 'famPhotoPick', 'famPhotoClear', 'famPhotoPreview', function () { return famPhotoDraft; }, function (v) { famPhotoDraft = v; });

  /* 만들기 시트 — 가족 / 반려동물 탭 */
  var famKind = 'family';
  function famField(id) { var el = document.getElementById(id); return el ? String(el.value || '').trim() : ''; }
  function paintFamKind() {
    [].slice.call(document.querySelectorAll('.fam-tab')).forEach(function (b) {
      b.setAttribute('aria-selected', b.getAttribute('data-fam-kind') === famKind ? 'true' : 'false');
    });
    [].slice.call(document.querySelectorAll('[data-fam-q]')).forEach(function (q) {
      var pet = q.getAttribute('data-fam-q') === 'pet';
      q.style.display = (famKind === 'pet') === pet ? 'block' : 'none';
    });
  }
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-fam-kind]') : null;
    if (!b) return;
    famKind = b.getAttribute('data-fam-kind') === 'pet' ? 'pet' : 'family';
    paintFamKind();
  });
  /* 예시 칩 — 누르면 해당 입력칸에 채운다 */
  document.addEventListener('click', function (e) {
    var chip = e.target && e.target.closest ? e.target.closest('.sv-chip[data-v]') : null;
    if (!chip) return;
    var box = chip.closest('[data-chips]');
    var targetId = box ? box.getAttribute('data-chips') : '';
    var el = targetId ? document.getElementById(targetId) : null;
    if (!el) return;
    var val = chip.getAttribute('data-v') || '';
    if (el.tagName === 'TEXTAREA' || (el.value || '').trim()) {
      el.value = el.value ? el.value + ', ' + val : val;
    } else {
      el.value = val;
    }
    [].slice.call(box.querySelectorAll('.sv-chip')).forEach(function (c) {
      c.style.borderColor = c === chip ? 'var(--navy)' : '';
      c.style.background = c === chip ? '#EFF3F9' : '';
    });
  });

  function openFamForm() {
    var f = document.getElementById('famForm');
    if (f) {
      try { f.reset(); } catch (e) {}
      [].slice.call(f.querySelectorAll('input, textarea')).forEach(function (el) { el.value = ''; });
    }
    famKind = 'family';
    paintFamKind();
    famPhotoDraft = '';
    paintPhoto('famPhotoPreview', 'famPhotoClear', '', '📷');
    [].slice.call(document.querySelectorAll('.fam-box .sv-chip')).forEach(function (c) { c.style.borderColor = ''; c.style.background = ''; });
    if (famStatus) { famStatus.textContent = ''; famStatus.className = 'fam-status'; }
    openSheet('famSheet');
    var nameEl = document.getElementById('famName');
    if (nameEl) setTimeout(function () { try { nameEl.focus(); } catch (e) {} }, 120);
  }
  var famCancel = document.getElementById('famCancel');
  if (famCancel) famCancel.addEventListener('click', function () { closeSheet('famSheet'); });

  function buildSurvey(kind) {
    var sv = {};
    if (kind === 'pet') {
      sv.species = famField('petSpecies');
      sv.ageSpan = famField('petAge');
      sv.snacks = famField('petSnacks');
      sv.play = famField('petPlay');
      sv.quirk = famField('petQuirk');
      sv.sounds = famField('petSounds');
      sv.character = famField('petCharacter');
      sv.memories = famField('petMemory');
      sv.message = famField('petMessage');
    } else {
      sv.relation = famField('famRelation');
      sv.targetName = famField('famName');
      sv.birthday = famField('famBirthday');
      sv.hometown = famField('famHome');
      sv.callsMe = famField('famCallsMe');
      sv.tone = famField('famTone');
      sv.habits = famField('famHabits');
      sv.character = famField('famCharacter');
      sv.likes = famField('famLikes');
      sv.worries = famField('famWorries');
      sv.memories = famField('famMemory');
      sv.rules = famField('famRules');
    }
    var out = {};
    for (var k in sv) { if (Object.prototype.hasOwnProperty.call(sv, k) && String(sv[k] || '').trim()) out[k] = sv[k]; }
    return out;
  }

  var famSave = document.getElementById('famSave');
  if (famSave) famSave.addEventListener('click', function () {
    var kind = famKind;
    var name = kind === 'pet' ? (famField('petName') || famField('petSpecies')) : famField('famName');
    var sv = buildSurvey(kind);
    if (!name) {
      if (famStatus) {
        famStatus.className = 'fam-status';
        famStatus.textContent = kind === 'pet' ? T('이름이나 애칭을 먼저 적어 주세요. 예: 콩이') : T('이름이나 애칭을 먼저 적어 주세요. 예: 어머니, 준호');
      }
      var focusEl = document.getElementById(kind === 'pet' ? 'petName' : 'famName');
      if (focusEl) focusEl.focus();
      return;
    }
    if (Object.keys(sv).length < 2) {
      if (famStatus) {
        famStatus.className = 'fam-status';
        famStatus.textContent = T('두 항목 이상은 적어 주세요. 말투·추억·좋아하는 것이 답변을 결정합니다.');
      }
      return;
    }
    var relVal = famField('famRelation');
    var target = kind === 'pet' ? 'pet' : targetFromText(relVal);
    var f = {
      id: uid(), kind: kind, target: target,
      name: name,
      tone: sv.tone || sv.character || '',
      memory: sv.memories || '',
      panc: famField('famPanc'),
      birthday: sv.birthday || '',
      home: sv.hometown || '',
      callsMe: sv.callsMe || '',
      survey: sv,
      learnings: [],
      photo: famPhotoDraft || '',
      createdAt: now()
    };
    S.families.push(f);
    S.chats[f.id] = [];
    save();
    renderFamilies();
    if (famStatus) {
      famStatus.className = 'fam-status is-ok';
      famStatus.textContent = member()
        ? T('내 서랍에 저장했습니다. 계정에도 저장되어 다른 기기에서도 그대로 열립니다.')
        : T('내 서랍(비공개)에 저장했습니다. 이제 대화를 시작합니다.');
    }
    toast(TV('{name} AI 모델을 내 서랍에 만들었습니다.', { name: name }), true);
    famPushToServer(f, function (ok) {
      if (!ok) toast(T('계정에는 저장하지 못했습니다. 이 브라우저에만 저장되었습니다.'), false);
    });
    setTimeout(function () { closeSheet('famSheet'); openFamChat(f.id); }, 300);
  });

  /* ---------- ✏️ 수정 · 추가 학습 — 기존 정보 고치기 + 학습 누적 · 수정 · 삭제 ---------- */
  var LEARN_TYPES = { memory: '기억 · 일화', like: '좋아하는 것', caution: '주의사항', dialog: '대화 예시', docs: '텍스트 자료' };
  var SURVEY_LABEL = {
    relation: '관계 · 호칭', targetName: '이름 · 애칭', birthday: '생일', hometown: '고향 · 사시는 곳', callsMe: '나를 부르는 호칭',
    tone: '말투 · 어조', habits: '자주 하던 말 · 입버릇', character: '성격 · 가치관', likes: '좋아하는 것', worries: '걱정하는 것',
    memories: '소중한 기억', rules: '지켜야 할 점', species: '종류 · 품종', ageSpan: '나이 · 함께한 기간', snacks: '좋아하는 간식',
    play: '좋아하던 놀이 · 산책', quirk: '특유의 행동', sounds: '내던 소리', petCharacter: '성격', petMemory: '소중한 추억',
    petMessage: '하고 싶은 말', petName: '이름', petGreeting: '첫 인사'
  };
  var FAM_SKIP_KEYS = ['relation', 'targetName', 'petName', 'species', 'tone'];
  function targetFromText(relVal) {
    if (REL[relVal]) return relVal;
    return /딸/.test(relVal) ? 'daughter' : /아들/.test(relVal) ? 'son'
      : /어머니|아버지|부모/.test(relVal) ? 'parent'
      : /배우자|남편|아내/.test(relVal) ? 'spouse'
      : /형|누나|언니|동생/.test(relVal) ? 'sibling'
      : /친구|지인/.test(relVal) ? 'friend' : 'mentor';
  }
  var feId = '', feDraft = null, fePhoto = '', feEditing = '';
  bindPhoto('fePhotoInput', 'fePhotoPick', 'fePhotoClear', 'fePhotoPreview', function () { return fePhoto; }, function (v) { fePhoto = v; });

  function feSkipKeys() {
    var skip = FAM_SKIP_KEYS.slice();
    if (feDraft && isPet(feDraft)) skip.push('petCharacter');
    return skip;
  }
  function renderFeSurvey() {
    var box = document.getElementById('feSurvey');
    if (!box || !feDraft) return;
    var sv = feDraft.survey || {};
    var skip = feSkipKeys();
    var keys = Object.keys(sv).filter(function (k) { return skip.indexOf(k) < 0 && String(sv[k] || '').trim(); });
    if (!keys.length) {
      box.innerHTML = '<p class="fe-empty">' + T('기존 설문 내용이 없습니다. 이름·말투는 위에서 고칠 수 있습니다.') + '</p>';
      return;
    }
    box.innerHTML = keys.map(function (k) {
      var label = SURVEY_LABEL[k] ? T(SURVEY_LABEL[k]) : k;
      return '<div class="fam-row"><label class="fe-lab">' + esc(label) + '</label>' +
        '<textarea class="fam-area" data-fe-key="' + esc(k) + '" maxlength="1000" rows="2">' + esc(sv[k]) + '</textarea></div>';
    }).join('');
  }
  function renderFeLearnings() {
    var box = document.getElementById('feLearnings');
    if (!box || !feDraft) return;
    var items = Array.isArray(feDraft.learnings) ? feDraft.learnings : [];
    box.innerHTML = items.length ? items.map(function (it) {
      var tag = T(LEARN_TYPES[it.type] || LEARN_TYPES.memory);
      return '<div class="fe-item" data-lid="' + esc(it.id) + '">' +
        '<div class="fe-item-top"><span class="fe-tag">' + esc(tag) + '</span>' +
        '<button class="fe-x" type="button" data-learn-del="' + esc(it.id) + '" aria-label="' + esc(T('학습 삭제')) + '">✕</button></div>' +
        '<p class="fe-text">' + esc(it.text || '') + '</p>' +
        '<div class="fe-item-acts"><button class="btn btn-outline" type="button" data-learn-edit="' + esc(it.id) + '">' + T('수정') + '</button></div>' +
        '</div>';
    }).join('') : '<p class="fe-empty">' + T('추가 학습이 없습니다. 아래에 한 줄만 더해도 다음 대답이 달라집니다.') + '</p>';
    var cnt = document.getElementById('feLearnCount');
    if (cnt) cnt.textContent = items.length + '/20';
    var total = document.getElementById('feLearnTotal');
    if (total) total.textContent = TV('{n}건', { n: items.length });
    var addBtn = document.getElementById('feLearnAdd');
    if (addBtn) addBtn.textContent = feEditing ? T('학습 수정 저장') : T('추가');
    var cancel = document.getElementById('feLearnCancel');
    if (cancel) cancel.hidden = !feEditing;
  }
  function paintFe() {
    var f = feDraft;
    if (!f) return;
    var sv = f.survey || {};
    var ava = document.getElementById('feAva');
    if (ava) ava.innerHTML = avatarInner(f, isPet(f) ? '🐾' : (f.name || '家').slice(0, 2));
    var rel = document.getElementById('feRel');
    if (rel) rel.textContent = relOf(f.target);
    var top = document.getElementById('feNameTop');
    if (top) top.textContent = f.name || '';
    var nameEl = document.getElementById('feName');
    if (nameEl) nameEl.value = f.name || '';
    var kindEl = document.getElementById('feKindText');
    if (kindEl) kindEl.value = isPet(f) ? (sv.species || sv.petSpecies || '') : (sv.relation || '');
    var toneEl = document.getElementById('feTone');
    if (toneEl) toneEl.value = f.tone || sv.tone || (isPet(f) ? sv.character : '') || '';
    paintPhoto('fePhotoPreview', 'fePhotoClear', fePhoto, '📷');
    renderFeSurvey();
    renderFeLearnings();
  }
  function resetFeAdd() {
    feEditing = '';
    var txt = document.getElementById('feLearnText');
    if (txt) txt.value = '';
    renderFeLearnings();
  }
  function openFamEdit(id) {
    var f = famById(id);
    if (!f) return;
    if (!isAuthed()) { openAuth('chat'); return; }
    feId = id;
    feDraft = JSON.parse(JSON.stringify(f));
    feDraft.survey = Object.assign({}, f.survey || {});
    feDraft.learnings = Array.isArray(f.learnings) ? f.learnings.slice() : [];
    fePhoto = photoOf(f);
    feEditing = '';
    var txt = document.getElementById('feLearnText');
    if (txt) txt.value = '';
    var st = document.getElementById('feStatus');
    if (st) { st.className = 'fam-status'; st.textContent = ''; }
    paintFe();
    var addBtn = document.getElementById('feLearnAdd');
    if (addBtn) addBtn.textContent = T('추가');
    var cancel = document.getElementById('feLearnCancel');
    if (cancel) cancel.hidden = true;
    openSheet('famEditSheet');
    var box = document.querySelector('#famEditSheet .sheet-box');
    if (box) box.scrollTop = 0;
  }
  function saveFamEdit() {
    var f = famById(feId);
    if (!f || !feDraft) return;
    var st = document.getElementById('feStatus');
    var nameEl = document.getElementById('feName');
    var name = nameEl ? String(nameEl.value || '').trim() : '';
    if (!name) {
      if (st) { st.className = 'fam-status'; st.textContent = T('이름이나 애칭을 먼저 적어 주세요.'); }
      if (nameEl) nameEl.focus();
      return;
    }
    var kindEl = document.getElementById('feKindText');
    var kindText = kindEl ? String(kindEl.value || '').trim() : '';
    var toneEl = document.getElementById('feTone');
    var tone = toneEl ? String(toneEl.value || '').trim() : '';
    var sv = {};
    var editedKeys = [];
    [].slice.call(document.querySelectorAll('#feSurvey [data-fe-key]')).forEach(function (el) {
      var k = el.getAttribute('data-fe-key');
      var v = String(el.value || '').trim();
      if (k) editedKeys.push(k);
      if (k && v) sv[k] = v;
    });
    var skip = feSkipKeys();
    Object.keys(feDraft.survey || {}).forEach(function (k) {
      if (skip.indexOf(k) >= 0 && String(feDraft.survey[k] || '').trim()) sv[k] = feDraft.survey[k];
    });
    var pet = isPet(feDraft);
    if (kindText) {
      if (pet) sv.species = kindText;
      else sv.relation = kindText;
    }
    if (tone) {
      if (pet) sv.character = tone;
      else sv.tone = tone;
    }
    var next = Object.assign({}, f, {
      name: name,
      target: pet ? 'pet' : targetFromText(kindText || (sv.relation || '')),
      tone: tone || f.tone || '',
      survey: sv,
      learnings: Array.isArray(feDraft.learnings) ? feDraft.learnings.slice(0, 20) : [],
      photo: fePhoto || '',
      updatedAt: now()
    });
    next.memory = sv.memories || next.memory || '';
    if (editedKeys.indexOf('memories') >= 0) next.memory = sv.memories || '';
    if (editedKeys.indexOf('callsMe') >= 0) next.callsMe = sv.callsMe || '';
    if (editedKeys.indexOf('birthday') >= 0) next.birthday = sv.birthday || '';
    if (editedKeys.indexOf('hometown') >= 0) next.home = sv.hometown || '';
    for (var i = 0; i < S.families.length; i++) {
      if (S.families[i].id === feId) { S.families[i] = next; break; }
    }
    S.recent = (S.recent || []).map(function (r) {
      if (r.key === 'fam:' + feId) { r.name = name; r.sub = relOf(next.target); }
      return r;
    });
    save();
    renderFamilies();
    renderRecent();
    if (curFam && curFam.id === feId) {
      curFam = next;
      var nm = document.getElementById('fchatName');
      var sub = document.getElementById('fchatSub');
      var av = document.getElementById('fchatAva');
      if (nm) nm.textContent = next.name || '';
      if (sub) sub.textContent = TV('{rel} · 내 서랍(비공개)', { rel: relOf(next.target) });
      if (av) av.innerHTML = avatarInner(next, isPet(next) ? '🐾' : (next.name || '家').slice(0, 1));
    }
    if (st) {
      st.className = 'fam-status is-ok';
      st.textContent = member()
        ? T('수정 내용을 저장했습니다. 계정에도 반영되어 다른 기기에서도 그대로 열립니다.')
        : T('수정 내용을 이 브라우저에 저장했습니다.');
    }
    toast(TV('{name} 모델을 고쳤습니다. 다음 대화부터 반영됩니다.', { name: name }), true);
    famPushToServer(next, function (ok) {
      if (!ok) toast(T('계정에는 저장하지 못했습니다. 이 브라우저에만 반영되었습니다.'), false);
    });
    setTimeout(function () { closeSheet('famEditSheet'); }, 420);
  }
  var feSave = document.getElementById('feSave');
  if (feSave) feSave.addEventListener('click', saveFamEdit);
  var feClose = document.getElementById('feClose');
  if (feClose) feClose.addEventListener('click', function () { closeSheet('famEditSheet'); });
  var feLearnAdd = document.getElementById('feLearnAdd');
  if (feLearnAdd) feLearnAdd.addEventListener('click', function () {
    if (!feDraft) return;
    var st = document.getElementById('feStatus');
    var typeEl = document.getElementById('feLearnType');
    var txt = document.getElementById('feLearnText');
    var type = typeEl && LEARN_TYPES[typeEl.value] ? typeEl.value : 'memory';
    var text = txt ? String(txt.value || '').trim() : '';
    if (!text) {
      if (st) { st.className = 'fam-status'; st.textContent = T('학습 내용을 적어 주세요. 예: 좋아하던 간식, 자주 하던 말.'); }
      if (txt) txt.focus();
      return;
    }
    if (feEditing) {
      feDraft.learnings = (feDraft.learnings || []).map(function (it) {
        return it.id === feEditing ? Object.assign({}, it, { type: type, text: text }) : it;
      });
    } else {
      if ((feDraft.learnings || []).length >= 20) {
        if (st) { st.className = 'fam-status'; st.textContent = T('추가 학습은 20건까지 저장할 수 있습니다. 오래된 학습을 지우고 더해 주세요.'); }
        return;
      }
      feDraft.learnings = (feDraft.learnings || []).concat([{
        id: 'lr' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5),
        type: type, text: text, at: now()
      }]);
    }
    if (st) { st.className = 'fam-status'; st.textContent = ''; }
    resetFeAdd();
  });
  var feLearnCancel = document.getElementById('feLearnCancel');
  if (feLearnCancel) feLearnCancel.addEventListener('click', resetFeAdd);
  document.addEventListener('click', function (e) {
    var del = e.target && e.target.closest ? e.target.closest('[data-learn-del]') : null;
    if (del && feDraft) {
      var id = del.getAttribute('data-learn-del');
      feDraft.learnings = (feDraft.learnings || []).filter(function (it) { return it.id !== id; });
      if (feEditing === id) resetFeAdd();
      renderFeLearnings();
      toast(T('학습 내용을 목록에서 지웠습니다. 저장을 눌러 반영됩니다.'));
      return;
    }
    var ed = e.target && e.target.closest ? e.target.closest('[data-learn-edit]') : null;
    if (ed && feDraft) {
      var lid = ed.getAttribute('data-learn-edit');
      var item = (feDraft.learnings || []).filter(function (it) { return it.id === lid; })[0];
      if (!item) return;
      feEditing = lid;
      var typeEl = document.getElementById('feLearnType');
      var txt = document.getElementById('feLearnText');
      if (typeEl) typeEl.value = LEARN_TYPES[item.type] ? item.type : 'memory';
      if (txt) { txt.value = item.text || ''; txt.focus(); }
      renderFeLearnings();
    }
  });

  /* 대화 시트 */
  var fchatMsgs = document.getElementById('fchatMsgs');
  var fchatInput = document.getElementById('fchatInput');
  var curFam = null;
  var famBusy = false;

  function chatOf(id) {
    if (!S.chats[id]) S.chats[id] = [];
    return S.chats[id];
  }
  function greeting(f) {
    var pet = isPet(f);
    if (pet) {
      if (/건넌|2024|2023|별|하늘/.test(String(f.survey && f.survey.ageSpan || ''))) {
        return TV('{name}야, 보고 싶었어. 나 여기서 계속 네 냄새 맡고 기다리고 있었어.', { name: f.name });
      }
      return TV('{name}야! 오늘 어디 갔었어? 나 계속 기다렸어.', { name: f.name });
    }
    var calls = String(f.callsMe || (f.survey && f.survey.callsMe) || '').trim();
    var mem = String(f.memory || '').split(/[,\n.·]/)[0].trim();
    if (f.target === 'parent') {
      return calls
        ? TV('{calls}, 나다. 잘 지냈니? {mem} 생각이 나서 나도 한참 앉아 있었어. 오늘은 어땠어?', { calls: calls, mem: mem || T('네 어릴 적 집 앞길') })
        : TV('나다. 잘 지냈니? {mem} 생각이 나서 나도 한참 앉아 있었어. 오늘은 어땠어?', { mem: mem || T('네 어릴 적 집 앞길') });
    }
    if (f.target === 'son' || f.target === 'daughter') {
      return TV('{name}야. 요즘 바쁘지? {mem} 이야기하면 네 얼굴이 떠올라. 오늘은 좀 어땠어?', { name: f.name, mem: mem || T('같이 걷던 길') });
    }
    return TV('{name}이야. {mem} 이야기를 같이 떠올려 보자. 오늘 어떤 하루였어?', { name: f.name, mem: mem || T('우리가 나누던 이야기') });
  }
  function famReply(f, text) {
    var pet = isPet(f);
    if (pet) {
      var petMem = String((Array.isArray(f.learnings) && f.learnings[0] && f.learnings[0].text) || f.memory || '').split(/[,\n.·]/)[0].trim();
      if (petMem) return TV('{name}야, 나 여기 있어. {mem} 기억나. 오늘 어땠어?', { name: f.name, mem: petMem });
      return TV('{name}야, 나 여기 있어. 오늘 어땠어?', { name: f.name });
    }
    var mem = String(f.memory || '').split(/[,\n.·]/)[0].trim() || T('우리가 나눈 이야기');
    var tone = String(f.tone || '').split(/[,\n.·]/)[0].trim();
    if (/보고|그립|보고싶|생각나/.test(text)) {
      return TV('나도 네 생각 많이 했어. {mem} 떠올리면 마음이 따뜻해져. {tone}', { mem: mem, tone: tone ? '· ' + tone : '' });
    }
    if (/미안|후회|힘들|지쳐/.test(text)) {
      return TV('그런 마음까지 혼자 들고 있었구나. {mem} 생각하며 천천히 해도 괜찮다고 말해 주고 싶어.', { mem: mem });
    }
    if (/고마|사랑/.test(text)) {
      return TV('그 말 들으니 나도 좋다. {mem} 기억은 내가 잘 갖고 있을게.', { mem: mem });
    }
    return TV('{mem} 이야기하면 떠오르는 게 있어. 그때 네가 하던 말이 아직 기억나. 오늘은 그 이야기 조금 더 해 줄래?', { mem: mem });
  }

  function renderChat() {
    if (!fchatMsgs || !curFam) return;
    var msgs = chatOf(curFam.id);
    if (!msgs.length) msgs.push({ who: 'fam', text: greeting(curFam), at: now() });
    fchatMsgs.innerHTML = msgs.map(function (m) {
      var mine = m.who === 'me';
      return '<div class="consult-msg' + (mine ? ' is-me' : '') + '">' +
        '<span class="av">' + (mine ? T('나') : avatarInner(curFam, isPet(curFam) ? '🐾' : (curFam.name || '家').slice(0, 1))) + '</span>' +
        '<div class="bub"><p>' + esc(stripStage(m.text)) + '</p></div></div>';
    }).join('');
    fchatMsgs.scrollTop = fchatMsgs.scrollHeight;
  }

  function openFamChat(id) {
    var f = famById(id);
    if (!f) return;
    if (!isAuthed()) { openAuth('chat'); return; }
    curFam = f;
    var nm = document.getElementById('fchatName');
    var sub = document.getElementById('fchatSub');
    var av = document.getElementById('fchatAva');
    if (nm) nm.textContent = f.name || '';
    if (sub) sub.textContent = TV('{rel} · 내 서랍(비공개)', { rel: relOf(f.target) });
    if (av) av.innerHTML = avatarInner(f, isPet(f) ? '🐾' : (f.name || '家').slice(0, 1));
    renderChat();
    pushRecent('fam:' + f.id, f.name || '', relOf(f.target));
    openSheet('famChat');
  }

  function sendFam() {
    if (!curFam || !fchatInput || famBusy) return;
    var text = (fchatInput.value || '').trim();
    if (!text) return;
    var msgs = chatOf(curFam.id);
    msgs.push({ who: 'me', text: text, at: now() });
    fchatInput.value = '';
    save();
    renderChat();
    famBusy = true;
    var note = document.getElementById('fchatNote');
    if (note) note.textContent = T('그 사람(그 아이)의 설정으로 답을 쓰는 중…');
    var history = msgs.slice(-12).map(function (m) { return { role: m.who === 'me' ? 'user' : 'assistant', text: String(m.text || '') }; });
    fetch(AMAPI + '/v1/pro/amateur/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        message: text,
        lang: langCode(),
        history: history,
        custom: {
          kind: isPet(curFam) ? 'pet' : 'family',
          name: curFam.name || '',
          survey: curFam.survey || {},
          learnings: (Array.isArray(curFam.learnings) ? curFam.learnings : []).map(function (it) {
            return { type: it.type || 'memory', text: String(it.text || '').slice(0, 600) };
          })
        }
      })
    })
      .then(function (r) { return r.json().then(function (d) { return { s: r.status, d: d }; }).catch(function () { return { s: r.status, d: {} }; }); })
      .then(function (res) {
        famBusy = false;
        var reply = (res.d && res.d.ok && res.d.reply) ? stripStage(res.d.reply) : famReply(curFam, text);
        msgs.push({ who: 'fam', text: reply, at: now() });
        save();
        renderChat();
        if (note) {
          note.innerHTML = T('이 대화는 <b>이 브라우저에만</b> 저장됩니다. AI 답변은 내가 적은 10문항 설문으로 만들고, 서버에는 저장하지 않습니다. 실제 상대에게 전하려면 아래 <b>판크 전달</b>로 초안을 만들어 상대의 확인을 거칩니다.');
        }
      })
      .catch(function () {
        famBusy = false;
        msgs.push({ who: 'fam', text: famReply(curFam, text), at: now() });
        save();
        renderChat();
        if (note) note.textContent = T('지금은 AI에 연결하지 못해 적어 둔 말투로만 답했습니다.');
      });
  }
  var fchatSend = document.getElementById('fchatSend');
  if (fchatSend) fchatSend.addEventListener('click', sendFam);
  if (fchatInput) fchatInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendFam(); }
  });
  var fchatX = document.getElementById('fchatX');
  if (fchatX) fchatX.addEventListener('click', function () { closeSheet('famChat'); });

  /* ---------- 실제 PANC 전달 초안 ---------- */
  function letterDraft(f) {
    var mem = String(f.memory || '').split(/[,\n.·]/)[0].trim();
    return TV('{name}, 잘 지내고 있지? 오늘 문득 네 생각이 나서 이렇게 남겨. {mem} 기억을 떠올리다 보니, 요즘 내 하루도 조금씩 정리되는 것 같아. 바쁘겠지만 밥은 챙겨 먹고, 몸조심해. 답장은 천천히 해도 괜찮아.', { name: f.name || '', mem: mem || T('우리가 함께 보낸 시간') });
  }
  var pancFam = null;
  function openPanc() {
    if (!curFam) return;
    if (!isAuthed()) { openAuth('panc'); return; }
    pancFam = curFam;
    var msgs = chatOf(curFam.id);
    var mine = msgs.filter(function (m) { return m.who === 'me'; }).slice(-4);
    var list = document.getElementById('pancSumList');
    if (list) {
      var items = mine.map(function (m) {
        var t = String(m.text || '');
        return '<li>' + esc(t.length > 70 ? t.slice(0, 70) + '…' : t) + '</li>';
      });
      if (!items.length) items.push('<li>' + T('아직 나눈 말이 없어 인사 한 줄로 대화를 시작합니다.') + '</li>');
      var lastFam = msgs.filter(function (m) { return m.who === 'fam'; }).slice(-1)[0];
      if (lastFam) items.push('<li>' + esc(T('분신의 답') + ': ' + String(lastFam.text).slice(0, 70)) + '</li>');
      list.innerHTML = items.join('');
    }
    var to = document.getElementById('pancTo');
    if (to) {
      to.innerHTML = T('받는 사람 —') + ' <b>' + esc(curFam.name || '') + '</b> ' +
        (curFam.panc ? esc('(' + curFam.panc + ')') : esc('· ' + T('PANC ID 미등록')));
    }
    var letter = document.getElementById('pancLetter');
    if (letter) letter.value = letterDraft(curFam);
    var send = document.getElementById('pancSend');
    if (send) {
      var label = curFam.target === 'daughter' ? T('실제 딸의 PANC로 전송')
        : curFam.target === 'son' ? T('실제 아들의 PANC로 전송')
        : curFam.target === 'parent' ? T('실제 가족의 PANC로 전송')
        : T('실제 상대의 PANC로 전송');
      send.textContent = label;
    }
    var st = document.getElementById('pancStatus');
    if (st) { st.textContent = ''; }
    openSheet('pancSheet');
  }
  var fchatPanc = document.getElementById('fchatPanc');
  if (fchatPanc) fchatPanc.addEventListener('click', openPanc);
  var pancCancel = document.getElementById('pancCancel');
  if (pancCancel) pancCancel.addEventListener('click', function () { closeSheet('pancSheet'); });

  var pancSend = document.getElementById('pancSend');
  if (pancSend) pancSend.addEventListener('click', function () {
    if (!pancFam) return;
    var letter = (document.getElementById('pancLetter').value || '').trim();
    var msgs = chatOf(pancFam.id);
    var summary = msgs.filter(function (m) { return m.who === 'me'; }).slice(-3).map(function (m) { return String(m.text || '').slice(0, 80); });
    var rec = {
      id: uid(), famId: pancFam.id, name: pancFam.name || '', panc: pancFam.panc || '',
      letter: letter, summary: summary, at: now(),
      status: pancFam.panc ? 'queued' : 'draft'
    };
    S.letters.push(rec);
    save();
    var st = document.getElementById('pancStatus');
    if (st) {
      st.className = 'fam-status is-ok';
      st.textContent = pancFam.panc
        ? TV('전달 요청을 접수했습니다. 실제 발송은 {name} 님의 PANC 본인 확인 뒤에 이루어지고, 확인 결과는 내 서랍에 남습니다.', { name: pancFam.name || '' })
        : T('PANC ID가 없어 초안으로만 저장했습니다. 가족 분신을 고쳐 PANC ID·연락처를 넣으면 전달을 준비할 수 있습니다.');
    }
    toast(pancFam.panc
      ? TV('{name} 님의 PANC로 안부 전달을 접수했습니다.', { name: pancFam.name || '' })
      : T('안부 편지 초안을 내 서랍에 저장했습니다.'), true);
  });

  /* ---------- 최근 대화 ---------- */
  var recentList = document.getElementById('recentList');
  var recentEmpty = document.getElementById('recentEmpty');
  function pushRecent(key, name, sub) {
    S.recent = S.recent.filter(function (r) { return r.key !== key; });
    S.recent.unshift({ key: key, name: name || '', sub: sub || '', at: now() });
    S.recent = S.recent.slice(0, 10);
    save();
    renderRecent();
  }
  function renderRecentAva(r, initial) {
    if (String(r.key || '').indexOf('fam:') === 0) {
      var f = famById(String(r.key).slice(4));
      if (f) return avatarInner(f, initial);
    }
    return esc(initial);
  }
  function renderRecent() {
    if (!recentList) return;
    recentList.innerHTML = S.recent.map(function (r) {
      var isFam = r.key.indexOf('fam:') === 0;
      var initial = (r.name || '?').slice(0, 1);
      return '<button class="recent-item' + (isFam ? ' is-fam' : '') + '" type="button" data-recent="' + esc(r.key) + '">' +
        '<span class="recent-ava">' + renderRecentAva(r, initial) + '</span>' +
        '<span class="recent-body"><span class="recent-t">' + esc(r.name || '') + '</span>' +
        '<span class="recent-d">' + esc(r.sub || '') + '</span></span></button>';
    }).join('');
    if (recentEmpty) recentEmpty.hidden = S.recent.length > 0;
  }
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-recent]') : null;
    if (!t) return;
    var key = t.getAttribute('data-recent');
    if (key.indexOf('fam:') === 0) { openFamChat(key.slice(4)); return; }
    var demoKey = key.indexOf('demo:') === 0 ? key.slice(5) : key;
    var btn = document.querySelector('#mktGrid [data-demo="' + demoKey + '"]');
    if (btn) { btn.click(); return; }
    if (window.AIDODO_SET_TRACK) window.AIDODO_SET_TRACK('life');
    var s = document.getElementById('mktSearch');
    if (s) s.value = '';
    window.location.hash = 'market';
    setTimeout(function () {
      var b2 = document.querySelector('#mktGrid [data-demo="' + demoKey + '"]');
      if (b2) b2.click();
    }, 260);
  });

  /* 공개 분신과 대화를 시작하면 최근 목록에 남긴다 */
  document.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-demo]') : null;
    if (!t) return;
    if (!isAuthed()) return;
    var key = t.getAttribute('data-demo');
    var card = t.closest('.mkt-card');
    var name = '';
    if (card) { var h = card.querySelector('h3'); name = h ? h.textContent.trim() : ''; }
    var sub = card ? (card.getAttribute('data-rate') || '') : '';
    pushRecent('demo:' + key, name || key, sub);
  }, true);

  /* ---------- 시작 ---------- */
  syncAccount();
  paintAuth();
  renderFamilies();
  renderRecent();
  syncFamiliesFromServer();
  document.addEventListener('aidodo:lang', function () {
    paintAuth();
    renderFamilies();
    renderRecent();
    if (curFam && !document.getElementById('famChat').hidden) {
      var nm = document.getElementById('fchatName');
      var sub = document.getElementById('fchatSub');
      if (nm) nm.textContent = curFam.name || '';
      if (sub) sub.textContent = TV('{rel} · 내 서랍(비공개)', { rel: relOf(curFam.target) });
      renderChat();
    }
  });
  /* 위젯이 늦게 준비되면 한 번 더 확인 */
  setTimeout(function () { syncAccount(); paintAuth(); syncFamiliesFromServer(); }, 1400);

  /* 서랍 메뉴의 두 트랙 항목 중 지금 트랙만 현재 위치로 표시한다 */
  function paintNavTrack() {
    var tr = window.AIDODO_TRACK || 'work';
    var mv = document.getElementById('view-market');
    var onMarket = !!(mv && !mv.hidden);
    [].slice.call(document.querySelectorAll('.side-nav a[data-track-go]')).forEach(function (a) {
      if (onMarket && a.getAttribute('data-track-go') === tr) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
  }
  document.addEventListener('aidodo:track', paintNavTrack);
  window.addEventListener('hashchange', function () { setTimeout(paintNavTrack, 30); });
  paintNavTrack();

  window.AIDODO_SHELF = {
    open: function () { window.location.hash = 'drawer'; },
    state: function () { return S; }
  };
})();
