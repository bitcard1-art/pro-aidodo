
/* ============ 실제 마켓 카드 · AI 분신 상담 · 입점 신청 (API 연동) ============ */
(function () {
  "use strict";
  var API = (window.AIDODO_PRO_API || "https://api.aidodo.kr").replace(/\/+$/, "");
  var grid = document.getElementById("mktGrid");
  if (!grid) return;

  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function money(n, cur) {
    var v = Math.max(0, Math.round(Number(n) || 0));
    if (String(cur || "KRW").toUpperCase() === "KRW") return "₩" + v.toLocaleString("ko-KR");
    return v.toLocaleString("en-US") + " " + String(cur).toUpperCase();
  }
  function curLang() {
    var l = (document.documentElement.getAttribute("lang") || "ko").slice(0, 2).toLowerCase();
    return ["ko", "en", "vi", "ja", "zh"].indexOf(l) >= 0 ? l : "ko";
  }
  function fmtClock(sec) {
    var m = Math.floor(sec / 60), s = sec % 60;
    return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
  }

  var CAT_TAB = { marketing: "sns" };
  var RATE_LABEL = { sec: "초 단위", time: "시간 과금", case: "건당" };
  var RATE_CLS = { sec: "is-second", time: "is-time", case: "is-case" };

  function cardHTML(e) {
    var rateMode = T(RATE_LABEL[e.rateMode] || "시간 과금");
    var rate = e.rateText ? T(e.rateText) : T("1차 소견 무료");
    return '<article class="mkt-card is-live" data-live="1" data-cat="' + esc(CAT_TAB[e.category] || e.category) + '" data-name="' + esc([e.displayName, e.roleTitle, e.categoryLabel, e.bio].join(" ")) + '" data-rate="' + esc(rate) + '">' +
      '<div class="mc-top">' +
        '<span class="mc-ava">' + esc(T(e.displayName || "AI").slice(0, 2)) + '</span>' +
        '<h3>' + esc(T(e.displayName)) + '</h3>' +
        '<span class="mc-tag is-live">' + T("상담 가능") + '</span>' +
      '</div>' +
      '<p class="mc-role">' + esc(T(e.roleTitle || e.categoryLabel)) + '</p>' +
      '<div class="mc-bot">' +
        '<span class="mc-rate">' + esc(rate) + '</span>' +
        '<button class="btn btn-primary btn-sm" type="button" data-consult="' + esc(e.slug) + '">' + T("대화하기") + '</button>' +
      '</div>' +
      '</article>';
  }

  fetch(API + "/v1/pro/experts", { credentials: "include", headers: { Accept: "application/json" } })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (!d || !d.ok || !d.experts || !d.experts.length) return;
      grid.insertAdjacentHTML("afterbegin", d.experts.map(cardHTML).join(""));
      // 같은 전문가가 정적 예시 카드로도 있으면 실카드만 남긴다(중복 방지).
      d.experts.forEach(function (e) {
        var dup = grid.querySelector('.mkt-card[data-static-slug="' + e.slug + '"]');
        if (dup) dup.remove();
      });
      if (window.AIDODO_MARKET_REFRESH) window.AIDODO_MARKET_REFRESH();
      var n = d.experts.length;
      var flag = document.querySelector(".mkt-flag");
      if (flag) flag.classList.add("is-live");
      var honest = document.querySelector(".mkt-honest");
      if (honest) {
        honest.innerHTML = "<b>" + esc(window.AIDODO_T2 ? window.AIDODO_T2("지금 마켓에 실제 게시된 전문가 {n}명은 관리자 승인을 통과한 카드이며, 상담·종료·정산이 실제로 기록됩니다. 나머지 카드는 마켓이 어떻게 보일지 보여 주는 가상 예시입니다.", { n: n }) : ("지금 마켓에 실제 게시된 전문가 " + n + "명은 관리자 승인을 통과한 카드입니다.")) + "</b>";
      }
    })
    .catch(function () { /* API 실패 시 정적 카드만 유지 */ });

  /* ── ♻️ 서버 추천 순위 (RSI 8단계) ─────────────────
     검색어가 있으면 서버(/v1/pro/match)가 학습된 순위를 돌려준다 —
     키워드 적합 × 실제 상담 성과(선택·완주·정산). 실제 카드 순서를 그 순위로 맞추고,
     방문자가 1위 대신 다른 전문가를 고르면 그 선택을 /v1/pro/match/selection 으로 되돌려
     다음 추천 순위가 스스로 보정된다. 서버가 없거나 실패하면 정적 순서 그대로 둔다. */
  var matchState = { order: [], seq: 0, timer: null };

  function searchQuery() {
    var el = document.getElementById('mktSearch');
    return el ? String(el.value || '').replace(/\s+/g, ' ').trim() : '';
  }

  /* 라이브 카드를 서버 순위대로 목록 맨 앞에 다시 놓는다 — 예시 카드 순서는 건드리지 않는다 */
  function orderLiveCards(slugs) {
    if (!slugs || !slugs.length) return false;
    var rank = {};
    slugs.forEach(function (s, i) { rank[s] = i; });
    var live = [].slice.call(grid.querySelectorAll('.mkt-card.is-live'));
    if (live.length < 2) return false;
    var keyed = live.map(function (card) {
      var btn = card.querySelector('[data-consult]');
      return { card: card, slug: btn ? btn.getAttribute('data-consult') : '' };
    });
    var sorted = keyed.slice().sort(function (a, b) {
      var ra = rank[a.slug] === undefined ? 999 : rank[a.slug];
      var rb = rank[b.slug] === undefined ? 999 : rank[b.slug];
      if (ra !== rb) return ra - rb;
      return keyed.indexOf(a) - keyed.indexOf(b);
    });
    var same = sorted.every(function (x, i) { return x.card === keyed[i].card; });
    if (same) return false;
    var frag = document.createDocumentFragment();
    sorted.forEach(function (x) { frag.appendChild(x.card); });
    grid.insertBefore(frag, grid.firstChild);
    return true;
  }

  function requestMatch() {
    var q = searchQuery();
    if (q.length < 2) { matchState.order = []; return; }
    var seq = ++matchState.seq;
    fetch(API + "/v1/pro/match?q=" + encodeURIComponent(q) + "&limit=10", { headers: { Accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.ok || seq !== matchState.seq) return;
        matchState.order = (d.experts || []).map(function (e) { return e.slug; });
        if (orderLiveCards(matchState.order) && window.AIDODO_MARKET_REFRESH) window.AIDODO_MARKET_REFRESH();
      })
      .catch(function () { /* 서버 추천 실패 → 정적 순서 유지 */ });
  }

  var matchSearch = document.getElementById('mktSearch');
  if (matchSearch) {
    matchSearch.addEventListener('input', function () {
      if (matchState.timer) clearTimeout(matchState.timer);
      matchState.timer = setTimeout(function () { matchState.timer = null; requestMatch(); }, 420);
    });
    matchSearch.addEventListener('change', requestMatch);
    matchSearch.addEventListener('search', requestMatch);
  }

  /* 추천 → 선택 관측 — 라이브 카드의 '대화하기'를 누른 순간, 그 검색어에서 누가 선택됐는지 */
  grid.addEventListener('click', function (e) {
    var el = e.target;
    while (el && el !== grid && !(el.getAttribute && el.getAttribute('data-consult'))) el = el.parentNode;
    if (!el || el === grid || !el.getAttribute) return;
    var card = el.parentNode;
    while (card && card !== grid && !(card.className && String(card.className).indexOf('is-live') !== -1)) card = card.parentNode;
    if (!card || card === grid) return;
    var q = searchQuery();
    if (q.length < 2) return;
    var slug = el.getAttribute('data-consult');
    var order = matchState.order;
    var idx = order.indexOf(slug);
    try {
      fetch(API + "/v1/pro/match/selection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, recommended: order, selected: slug, top: order[0] || null, rank: idx >= 0 ? idx + 1 : null }),
        keepalive: true
      }).catch(function () {});
    } catch (err) { /* 관측 실패는 상담 흐름을 막지 않는다 */ }
  });

  // ── AI 분신 상담 ─────────────────────────────────
  var sheet = document.getElementById("consultSheet");
  var msgsEl = document.getElementById("consultMsgs");
  var inputEl = document.getElementById("consultInput");
  var sendBtn = document.getElementById("consultSend");
  var endBtn = document.getElementById("consultEnd");
  var closeBtn = document.getElementById("consultX");
  var statusEl = document.getElementById("consultStatus");
  var timerEl = document.getElementById("consultTimer");
  if (!sheet) return;

  var st = { id: null, token: null, expert: null, started: 0, rateMode: "time", rateAmount: 0, currency: "KRW", mode: null, ended: true, timer: null, busy: false, chip: null, chipLabel: "", chipSent: false, cardKey: null };

  /* ---------- 첫 상담 개편 : 선택 칩 → 1차 소견 → 유료 단계 ---------- */
  var startEl = document.getElementById("consultStart");
  var chipsEl = document.getElementById("csChips");
  var payEl = document.getElementById("csPay");

  /* 스크립트가 만든 막대기 — 6개 업무의 1차 진단·확인 질문·케이알시스 사례 */
  var DIAG = {
    quote: {
      h: "1차 소견 · 견적 작성",
      b: "견적이 느린 이유는 대개 계산이 아니라, 무엇을 넣고 무엇을 빼는지를 매번 다시 정하기 때문입니다. 품목·수량·단가 기준을 표 한 장으로 고정하면 초안은 AI가 만들고, 사람은 마지막 확인만 하면 됩니다.",
      c: "케이알시스가 자사 영업에 붙인 견적 AI를 ‘품목 입력 → 초안 → 담당자 승인’으로 나눈 실증이 있고, 60분 특강 5장도 그 장면으로 시작합니다.",
      q1: "견적은 한 달에 몇 건쯤 만드세요?",
      q2: "지금은 무엇으로 만드세요? (엑셀·한글·수기·기존 ERP)",
      a1: "한 달 20건 정도, 엑셀로 만들어요.",
      a2: "한글 문서로 손으로 쓰고 있어요.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    },
    client: {
      h: "1차 소견 · 거래처 관리",
      b: "거래처 정보가 기억과 메신저에 흩어져 있으면 사람이 바뀔 때마다 처음부터 다시 시작합니다. 접수·1차 응대를 분신이 맡고 예외만 사람이 받는 구조로 나누면, 놓치는 문의가 줄어듭니다.",
      c: "케이알시스가 운영하는 판크 명함의 대화 57건을 분류해 45건이 데모·스팸이고 실제 문의는 6건임을 확인한 뒤, ‘접수는 AI, 예외는 사람’으로 나눴습니다.",
      q1: "거래처가 몇 곳쯤이고, 연락은 주로 어디로 오나요?",
      q2: "지금 담당자가 바뀌면 인수인계가 되나요?",
      a1: "거래처 40곳, 대부분 카톡과 전화로 옵니다.",
      a2: "담당자 한 명이 다 기억하고 있어서 인수인계가 안 됩니다.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    },
    delivery: {
      h: "1차 소견 · 납기·생산관리",
      b: "납기가 밀리는 곳은 대개 지금 어디서 멈춰 있는지가 한 화면에 없습니다. 공정을 다섯 단계로 쪼개 사람·AI·멈춤 지점을 나누면 확인 전화가 줄고, 약속한 날짜가 지켜집니다.",
      c: "케이알시스 EDC 콜센터 파일럿에서 하루 1,200건 중복보류를 상담사 8명이 처리하던 일을 네 역할(1차 자동·배분 원장·예외 확인·감사 기록)로 나누는 안을 만들었습니다.",
      q1: "한 달에 몇 건을 만들고, 어느 단계에서 가장 자주 멈추나요?",
      q2: "진행 상황은 지금 무엇으로 확인하세요? (엑셀·작업판·구두)",
      a1: "한 달 60건 정도, 후가공에서 자주 멈춥니다.",
      a2: "작업판에 손으로 적고, 전화로 확인합니다.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    },
    accounting: {
      h: "1차 소견 · 회계·증빙",
      b: "증빙은 금액보다 누가 무엇을 승인했는지가 안 남는 것이 문제입니다. 발행·수취·보관을 한 흐름으로 묶고 예외만 사람이 보게 하면, 마감 때 다시 뒤지지 않아도 됩니다.",
      c: "케이알시스는 공전소(공인전자문서센터)를 구축해 증빙을 원본과 이력으로 남기는 구조를 만들었고, 리노 상품도 세금계산서·선금 50% 흐름을 같은 원칙으로 적습니다.",
      q1: "증빙은 한 달에 몇 건이고, 누가 정리하나요?",
      q2: "세금계산서는 지금 어떻게 발행하세요?",
      a1: "한 달 60건, 경리 한 분이 하십니다.",
      a2: "홈택스에서 직접 발행합니다.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    },
    handover: {
      h: "1차 소견 · 인수인계",
      b: "인수인계가 안 되는 이유는 사람이 게울러서가 아니라, 판단 기준이 머릿속에만 있기 때문입니다. 왜 이렇게 처리했는지를 남기는 형식이 있으면, 새 사람이 같은 판단을 합니다.",
      c: "케이알시스 판크 명함에 PPR(업무 맥락)을 붙여 판단을 넘기는 구조를 쓰고, 리노 명함에는 세 권 878쪽을 색인해 ‘이 사람이 어떻게 판단하는지’를 AI가 이어받게 했습니다.",
      q1: "지금 인수인계는 무엇으로 하세요? (구두·엑셀·문서)",
      q2: "새로 온 사람이 가장 먼저 헷갈리는 일은 무엇인가요?",
      a1: "구두로 하고, 문서는 거의 없습니다.",
      a2: "견적에서 어디까지 깎아 줄 수 있는지 늘 헷갈립니다.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    },
    unknown: {
      h: "1차 소견 · 잘 모르겠음",
      b: "어디가 답답한지 모르는 게 가장 흔한 시작입니다. 세 가지만 물으면 병목 하나는 거의 항상 나옵니다 — 하루에 반복되는 일, 사람이 꼭 해야 하는 일, 자주 틀리는 일.",
      c: "케이알시스 진단은 항상 업무 하나를 골라 다섯 단계로 쪼개는 데서 시작합니다. $149 리포트도 병목 1건만 다룹니다.",
      q1: "하루에 가장 자주 반복하는 일은 무엇인가요?",
      q2: "그 일에서 자주 틀리거나 다시 하는 부분이 있나요?",
      a1: "주문 받아서 엑셀에 옮기는 일을 하루 종일 합니다.",
      a2: "금액을 잘못 적어서 다시 보낸 적이 있습니다.",
      n: "이어서 받는 상담 상품은 30분 정액 49,000원(VAT 포함)이고, 더 깊은 진단은 상담 뒤 별도 상품으로 안내합니다."
    }
  };

  function mk(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function renderDiagCard(key) {
    var d = DIAG[key] || DIAG.unknown;
    var live = !!st.id && !st.ended;
    var box = mk("div", "cc");
    box.setAttribute("data-card", key);
    box.appendChild(mk("p", "cc-k", T("무료 1차 소견")));
    box.appendChild(mk("h4", "cc-h", T(d.h)));
    box.appendChild(mk("p", "cc-b", T(d.b)));
    var cs = mk("p", "cc-case");
    cs.appendChild(mk("b", null, T("케이알시스 사례")));
    cs.appendChild(document.createTextNode(T(d.c)));
    box.appendChild(cs);
    box.appendChild(mk("p", "cc-qh", T("먼저 두 가지만 알려 주세요")));
    var q = mk("ol", "cc-q");
    q.appendChild(mk("li", null, T(d.q1)));
    q.appendChild(mk("li", null, T(d.q2)));
    box.appendChild(q);
    var ans = mk("div", "cc-ans");
    [d.a1, d.a2].forEach(function (a) {
      var b = mk("button", null, T(a));
      b.type = "button";
      b.setAttribute("data-ans", a);
      if (!live) b.disabled = true;
      ans.appendChild(b);
    });
    box.appendChild(ans);
    var nx = mk("div", "cc-next");
    var np = mk("p");
    np.appendChild(mk("b", null, T("다음 단계")));
    np.appendChild(document.createTextNode(" " + T(d.n)));
    nx.appendChild(np);
    var btns = mk("div", "cc-btns");
    var a1 = mk("a", "btn btn-outline", T("상품 비교표 보기"));
    a1.href = "#compare";
    a1.setAttribute("data-nav", "compare");
    a1.setAttribute("data-consult-goto", "1");
    var a2 = mk("a", "btn btn-primary", T("$149 진단서 보기"));
    a2.href = "https://bitcard.gumroad.com/l/lino-ai-triage";
    a2.target = "_blank";
    a2.rel = "noopener";
    a2.setAttribute("data-consult-goto", "1");
    btns.appendChild(a1);
    btns.appendChild(a2);
    nx.appendChild(btns);
    nx.appendChild(mk("p", "cc-note", live
      ? T("이 소견은 AI가 쓴 초안입니다. 금액·일정·계약은 대표 승인 뒤에 확정됩니다.")
      : T("지금은 상담 서버에 연결하지 못해 1차 소견만 보여 드립니다. 잠시 뒤 상담을 다시 열어 주세요.")));
    box.appendChild(nx);
    return box;
  }

  function chooseChip(key) {
    if (st.busy) return;
    if (st.ended && st.id) return;
    var chip = chipsEl ? chipsEl.querySelector('[data-chip="' + key + '"]') : null;
    if (!chip) return;
    var label = (chip.textContent || "").replace(/^[①-⑥\s]+/, "").trim();
    [].forEach.call(chipsEl.querySelectorAll(".cs-chip"), function (b) { b.classList.toggle("is-on", b === chip); });
    st.chip = key;
    st.chipLabel = label;
    st.chipSent = false;
    st.cardKey = key;
    addMessage("customer", label);
    var card = renderDiagCard(key);
    msgsEl.appendChild(card);
    var top = card.getBoundingClientRect().top - msgsEl.getBoundingClientRect().top + msgsEl.scrollTop;
    msgsEl.scrollTop = Math.max(0, top - 6);
    if (startEl) startEl.hidden = true;
    setStatus(st.id
      ? T("아래 예시를 누르거나, 직접 한 줄만 더 써 주세요. 그대로 이어서 범위·일정을 맞추겠습니다.")
      : T("지금은 상담 서버에 연결하지 못해 1차 소견만 보여 드립니다. 잠시 뒤 상담을 다시 열어 주세요."));
    if (inputEl) inputEl.focus();
  }

  function wireStart() {
    if (!chipsEl) return;
    chipsEl.addEventListener("click", function (ev) {
      var b = ev.target && ev.target.closest ? ev.target.closest(".cs-chip") : null;
      if (b) chooseChip(b.getAttribute("data-chip"));
    });
    msgsEl.addEventListener("click", function (ev) {
      var t = ev.target;
      if (!t || !t.closest) return;
      var ans = t.closest("[data-ans]");
      if (ans) { sendMessage(T(ans.getAttribute("data-ans"))); return; }
      var go = t.closest("[data-consult-goto]");
      if (go && st.id && !st.ended) completeConsult(true);
    });
  }

  /* 분야별 상담 질문 예시 — 도배 문구가 모든 분야에 고정되던 문제를 고친다(T07) */
  var PH = {
    tax: "예: 법인 전환 시 세금 부담이 어떻게 달라지나요?",
    legal: "예: 계약서 해지 조항에서 주의할 점이 있나요?",
    ax: "예: 우리 회사 업무 중 AI로 먼저 바꿀 만한 것은 무엇인가요?",
    marketing: "예: 신규 고객 문의를 늘리려면 무엇부터 해야 하나요?",
    sns: "예: 신규 고객 문의를 늘리려면 무엇부터 해야 하나요?",
    trade: "예: 수출 서류 중 무엇을 먼저 준비해야 하나요?",
    labor: "예: 근로계약서에서 꼭 확인해야 할 조항은 무엇인가요?",
    it: "예: 지금 시스템에서 먼저 손볼 곳은 어디인가요?",
    creative: "예: 로고 작업 범위와 수정 횟수는 어떻게 되나요?",
    field: "예: 24평 도배·장판 견적과 가능한 일정을 알려 주세요.",
    global: "예: 이 드라마 촬영지 근처 맛집을 알려 주세요."
  };
  var PH_DEFAULT = "메시지를 입력하세요";
  function setPlaceholder(cat) {
    if (!inputEl) return;
    inputEl.placeholder = T(PH_DEFAULT);
  }

  function setStatus(text, kind) {
    statusEl.textContent = text || "";
    statusEl.className = "consult-status" + (kind === "err" ? " is-err" : kind === "ok" ? " is-ok" : "");
  }
  function setBusy(v) {
    st.busy = !!v;
    if (sendBtn) sendBtn.disabled = !!v || st.ended;
    if (endBtn) endBtn.disabled = !!v || st.ended;
    if (inputEl) inputEl.disabled = !!v || st.ended;
    if (chipsEl) [].forEach.call(chipsEl.querySelectorAll(".cs-chip"), function (b) { b.disabled = !!v; });
  }
  function scrollMsgs() { msgsEl.scrollTop = msgsEl.scrollHeight; }
  function addMessage(role, text) {
    var wrap = document.createElement("div");
    var mine = role === "customer";
    var sys = role === "system";
    wrap.className = "consult-msg" + (mine ? " is-me" : "") + (sys ? " is-sys" : "");
    if (!sys) {
      var av = document.createElement("span");
      av.className = "av";
      av.textContent = mine ? T("나") : T((st.expert && st.expert.displayName) || "AI").slice(0, 1);
      wrap.appendChild(av);
    }
    var bub = document.createElement("div");
    bub.className = "bub";
    var p = document.createElement("p");
    p.textContent = text;
    bub.appendChild(p);
    wrap.appendChild(bub);
    msgsEl.appendChild(wrap);
    scrollMsgs();
  }
  function charge() {
    var elapsed = Math.max(0, Math.floor((Date.now() - st.started) / 1000));
    var unit = st.rateMode === "sec" ? 10 : st.rateMode === "time" ? 600 : 0;
    var units = unit ? Math.max(1, Math.ceil(elapsed / unit)) : 1;
    return { elapsed: elapsed, units: units, gross: units * st.rateAmount };
  }
  function paintTimer() {
    if (!timerEl) return;
    if (!st.id) return;
    var c = charge();
    var unitTxt = st.rateMode === "sec" ? "10초" : st.rateMode === "time" ? "10분" : "건";
    if (!st.rateAmount) {
      timerEl.innerHTML = st.ended
        ? T("종료됨") + " · " + T("경과") + " <b>" + fmtClock(c.elapsed) + "</b>"
        : T("경과") + " <b>" + fmtClock(c.elapsed) + "</b> " + T("· 무료 상담 (과금 없음)");
      return;
    }
    if (st.ended) {
      timerEl.innerHTML = T("종료됨") + " · " + T("경과") + " <b>" + fmtClock(c.elapsed) + "</b>";
      return;
    }
    timerEl.innerHTML = "경과 <b>" + fmtClock(c.elapsed) + "</b> · 예상 <b>" + c.units + " " + unitTxt + " · " + money(c.gross, st.currency) + "</b>" + (st.mode === "billable" ? " (정산 기록 대상)" : " (체험 · 과금 없음)");
  }
  function resetSheet() {
    if (st.timer) clearInterval(st.timer);
    st = { id: null, token: null, expert: null, started: 0, rateMode: "time", rateAmount: 0, currency: "KRW", mode: null, ended: true, timer: null, busy: false, chip: null, chipLabel: "", chipSent: false, cardKey: null };
    msgsEl.innerHTML = "";
    inputEl.value = "";
    setPlaceholder();
    inputEl.disabled = false;
    sendBtn.disabled = false;
    endBtn.disabled = false;
    if (startEl) startEl.hidden = false;
    if (payEl) payEl.open = false;
    if (chipsEl) [].forEach.call(chipsEl.querySelectorAll(".cs-chip"), function (b) { b.classList.remove("is-on"); b.disabled = false; });
    setStatus("");
    timerEl.textContent = "경과 00:00 · 예상 —";
    document.getElementById("consultName").textContent = "AI 분신 상담";
    document.getElementById("consultRole").textContent = "—";
    document.getElementById("consultAva").textContent = "AI";
    document.getElementById("consultMeta").innerHTML = "";
  }
  function closeSheet() {
    if (st.timer) clearInterval(st.timer);
    sheet.hidden = true;
    var any = [].slice.call(document.querySelectorAll(".sheet, .demo-sheet, .consult-sheet")).some(function (x) { return !x.hidden; });
    if (!any) { document.body.style.overflow = ""; document.body.removeAttribute("data-sheet"); }
  }
  function errText(res) {
    var d = res.d || {};
    if (res.status === 404) return "이 전문가 카드는 지금 마켓에 없습니다. 새로고침해 주세요.";
    if (res.status === 401) return "로그인이 필요합니다. 통합 로그인(cloud.aidodo.kr/account/) 후 다시 시도해 주세요.";
    if (res.status === 429) return "잠시 요청이 많습니다. 1분 뒤 다시 시도해 주세요.";
    if (d.error === "message_limit_reached") return "체험 상담 메시지 한도에 닿았습니다. 상담을 종료하고 새로 시작해 주세요.";
    return "요청을 처리하지 못했습니다. (" + (d.error || res.status) + ")";
  }

  function openConsult(slug) {
    resetSheet();
    sheet.hidden = false;
    document.body.style.overflow = "hidden";
    document.body.setAttribute("data-sheet", "1");
    setStatus("AI 분신을 깨우는 중…");
    setBusy(true);
    fetch(API + "/v1/pro/consultations", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ expertSlug: slug, lang: curLang() }),
    })
      .then(function (r) { return r.json().then(function (d) { return { status: r.status, d: d }; }).catch(function () { return { status: r.status, d: {} }; }); })
      .then(function (res) {
        if (res.status !== 201 || !res.d || !res.d.ok) { setStatus(errText(res), "err"); setBusy(false); return; }
        var c = res.d.consultation, e = res.d.expert;
        st.id = c.id;
        st.token = res.d.token || null;
        st.expert = e;
        st.started = new Date(c.startedAt).getTime();
        st.rateMode = c.rateMode;
        st.rateAmount = c.rateAmount;
        st.currency = c.currency;
        st.mode = c.mode;
        st.ended = false;
        setPlaceholder(e.category);
        document.getElementById("consultName").textContent = T(e.displayName);
        document.getElementById("consultRole").textContent = T(e.roleTitle || e.categoryLabel) + " · " + T(e.verifyLabel || "");
        document.getElementById("consultAva").textContent = T(e.displayName || "AI").slice(0, 1);
        document.getElementById("consultMeta").innerHTML =
          '<span class="consult-badge ' + (c.mode === "billable" ? "is-bill" : "is-demo") + '">' + T(c.mode === "billable" ? "정산 기록 상담" : "체험 상담 · 과금 없음") + '</span>' +
          '<span class="consult-badge">' + esc(T(e.rateText)) + '</span>' +
          '<span class="consult-badge">' + T(c.mode === "billable" ? "로그인 회원" : "게스트") + '</span>';
        (res.d.messages || []).forEach(function (m) {
          if (m.role === "expert" && !st.introShown) {
            st.introShown = true;
            var nm = T(e.displayName || "이 전문가");
            addMessage("expert", window.AIDODO_T2
              ? window.AIDODO_T2("안녕하세요! {name}의 AI 분신입니다. 어떤 점이 궁금하신가요?", { name: nm })
              : ("안녕하세요! " + nm + "의 AI 분신입니다. 어떤 점이 궁금하신가요?"));
            return;
          }
          addMessage(m.role, m.content);
        });
        setStatus(res.d.notice || "", c.mode === "billable" ? "ok" : "");
        if (st.timer) clearInterval(st.timer);
        st.timer = setInterval(paintTimer, 1000);
        paintTimer();
        setBusy(false);
        setTimeout(function () { inputEl.focus(); }, 80);
      })
      .catch(function () { setStatus("API에 연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.", "err"); setBusy(false); });
  }

  window.AIDODO_OPEN_CONSULT = openConsult;

  function sendMessage(preset) {
    if (!st.id || st.ended || st.busy) return;
    var text = (preset != null ? String(preset) : (inputEl.value || "")).trim();
    if (!text) { inputEl.focus(); return; }
    inputEl.value = "";
    var sendText = text;
    if (st.chip && !st.chipSent && st.chipLabel) { sendText = st.chipLabel + " — " + text; st.chipSent = true; }
    addMessage("customer", text);
    if (startEl) startEl.hidden = true;
    setBusy(true);
    setStatus("분신이 답하는 중…");
    var headers = { "Content-Type": "application/json", Accept: "application/json" };
    if (st.token) headers["X-Consult-Token"] = st.token;
    fetch(API + "/v1/pro/consultations/" + encodeURIComponent(st.id) + "/messages", {
      method: "POST", credentials: "include", headers: headers, body: JSON.stringify({ message: sendText }),
    })
      .then(function (r) { return r.json().then(function (d) { return { status: r.status, d: d }; }).catch(function () { return { status: r.status, d: {} }; }); })
      .then(function (res) {
        setBusy(false);
        if (res.status !== 200 || !res.d || !res.d.ok) {
          setStatus(errText(res), "err");
          return;
        }
        (res.d.messages || []).forEach(function (m) { if (m.role === "expert") addMessage("expert", m.content); });
        if (res.d.notice) setStatus(res.d.notice, "ok");
        else setStatus(res.d.replySource === "gemini" ? "AI 분신 · Gemini 응답" : "AI 분신 · 등록한 노하우 기반 응답", "ok");
        paintTimer();
        inputEl.focus();
      })
      .catch(function () { setBusy(false); setStatus("메시지를 보내지 못했습니다. 잠시 뒤 다시 시도해 주세요.", "err"); });
  }

  function summaryLine(s) {
    var unit = s.unitLabel || "";
    var line = "상담 종료 · 경과 " + fmtClock(s.elapsedSeconds || 0) + " · " + (s.units || 0) + " " + unit + " × " + money(s.unitPrice || 0, s.currency) + " = " + money(s.grossAmount || 0, s.currency);
    if (s.billingStatus === "recorded") line += "\n정산 원장 기록 완료 · 수수료 " + money(s.feeAmount || 0, s.currency) + " 제외 수취인 몫 " + money(s.netAmount || 0, s.currency);
    else if (s.billingStatus === "skipped") line += "\n정산 기록 없음 (" + (s.billingNote === "free_consultation" ? "무료 상담" : s.billingNote === "expert_member_unlinked" ? "수취인 미연결" : s.billingNote || "사유 있음") + ")";
    else if (s.billingStatus === "failed") line += "\n정산 기록 실패 — 관리자 확인이 필요합니다.";
    else line += "\n체험 상담이라 과금·정산 기록이 없습니다.";
    return line;
  }

  function completeConsult(closeAfter) {
    if (!st.id) { closeSheet(); return; }
    if (st.ended) { if (closeAfter) closeSheet(); return; }
    if (st.mode === "billable") {
      var ok = window.confirm("상담을 종료하면 지금까지의 경과 시간으로 정산 기록이 만들어집니다.\n종료할까요?");
      if (!ok) return;
    }
    setBusy(true);
    setStatus("상담을 정리하는 중…");
    var headers = { "Content-Type": "application/json", Accept: "application/json" };
    if (st.token) headers["X-Consult-Token"] = st.token;
    fetch(API + "/v1/pro/consultations/" + encodeURIComponent(st.id) + "/complete", {
      method: "POST", credentials: "include", headers: headers, body: JSON.stringify({}),
    })
      .then(function (r) { return r.json().then(function (d) { return { status: r.status, d: d }; }).catch(function () { return { status: r.status, d: {} }; }); })
      .then(function (res) {
        if (res.status !== 200 || !res.d || !res.d.ok) { setBusy(false); setStatus(errText(res), "err"); if (closeAfter) closeSheet(); return; }
        st.ended = true;
        if (st.timer) clearInterval(st.timer);
        var s = res.d.summary || {};
        addMessage("system", summaryLine(s));
        setStatus(res.d.notice || "", s.billingStatus === "failed" ? "err" : "ok");
        setBusy(false);
        sendBtn.disabled = true;
        endBtn.disabled = true;
        inputEl.disabled = true;
        timerEl.innerHTML = "종료됨 · 경과 <b>" + fmtClock(s.elapsedSeconds || 0) + "</b>";
        if (closeAfter) setTimeout(closeSheet, 1400);
      })
      .catch(function () { setBusy(false); setStatus("종료하지 못했습니다. 다시 시도해 주세요.", "err"); if (closeAfter) closeSheet(); });
  }

  grid.addEventListener("click", function (ev) {
    var b = ev.target && ev.target.closest ? ev.target.closest("[data-consult]") : null;
    if (b) openConsult(b.getAttribute("data-consult"));
  });
  sendBtn.addEventListener("click", function () { sendMessage(); });
  endBtn.addEventListener("click", function () { completeConsult(false); });
  closeBtn.addEventListener("click", function () { completeConsult(true); });
  inputEl.addEventListener("keydown", function (ev) {
    if (ev.key === "Enter" && !ev.shiftKey) { ev.preventDefault(); sendMessage(); }
  });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && !sheet.hidden) completeConsult(true); });
  document.addEventListener("aidodo:lang", function () {
    setPlaceholder(st.expert ? st.expert.category : "");
    if (st.cardKey) {
      var old = msgsEl.querySelector(".cc[data-card]");
      if (old) old.parentNode.replaceChild(renderDiagCard(st.cardKey), old);
    }
  });
  wireStart();

})();
