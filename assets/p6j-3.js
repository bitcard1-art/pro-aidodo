
/* ============ 마켓: 카테고리 · 검색 · 조율 데모 · 분신 카드 미리보기 ============ */
(function () {
  var tabs = [].slice.call(document.querySelectorAll('.cat-tab'));
  var cards = [].slice.call(document.querySelectorAll('#mktGrid .mkt-card'));
  var search = document.getElementById('mktSearch');
  var searchForm = document.getElementById('mktSearchForm');
  var countEl = document.getElementById('mktCount');
  var titleEl = document.getElementById('mktTitle');
  var noteEl = document.getElementById('mktQueryNote');
  var emptyEl = document.getElementById('mktEmpty');
  var resetEl = document.getElementById('mktReset');
  var noticeBadge = document.getElementById('mktNoticeBadge');
  var noticeText = document.getElementById('mktNoticeText');
  var flagEl = document.getElementById('mktFlag');
  var catNoteEl = document.getElementById('mktCatNone');
  var branchFind = document.querySelector('[data-branch="find"] .br-d');
  var activeCat = 'all';
  /* 2대 트랙 — 💼 일·전문가(work) / ☕ 일상·친구·마음(life). 서로 섞이지 않게 카드 단위로 나눈다. */
  var TRACK = (window.AIDODO_TRACK === 'life') ? 'life' : 'work';
  window.AIDODO_TRACK = TRACK;
  var WORK_CATS = ['ax', 'pro', 'tax', 'trade', 'legal', 'labor', 'it', 'sns', 'marketing', 'creative', 'field'];
  var LIFE_CATS = ['daily', 'friend', 'culture', 'kbeauty', 'kdrama', 'travel', 'globalmate', 'global', 'history', 'memory'];
  /* 탭은 카테고리 묶음 — 트랙 안의 하위 필터 */
  var CAT_GROUP = {
    /* 일 · 전문가 */
    ax: ['ax', 'pro'],
    tax: ['tax'],
    trade: ['trade'],
    legal: ['legal'],
    labor: ['labor'],
    it: ['it'],
    sns: ['sns', 'marketing'],
    creative: ['creative'],
    field: ['field'],
    /* 일상 · 친구 · 마음 */
    culture: ['culture', 'kbeauty', 'kdrama', 'daily', 'friend'],
    globalmate: ['globalmate', 'global'],
    travel: ['travel'],
    history: ['history', 'memory']
  };
  function trackOf(card) {
    var c = card.getAttribute('data-cat') || '';
    if (WORK_CATS.indexOf(c) >= 0) return 'work';
    if (LIFE_CATS.indexOf(c) >= 0) return 'life';
    return 'work';
  }
  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  var TV = function (k, v) { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : k; };

  /* 검색어·카드 문구를 공백 없이 비교 — "여행 가이드"·"여행가이드"·"여행도움"이 모두 매칭된다 */
  function flat(s) { return String(s == null ? '' : s).toLowerCase().replace(/[\s\u00a0\u200b]+/g, ''); }

  var switching = false;
  function apply() {
    var q = ((search && search.value) || '').trim();
    var qf = flat(q);
    var group = CAT_GROUP[activeCat] || [activeCat];
    var shown = 0;
    var otherHits = 0;
    var liveShown = 0;
    var exShown = 0;
    cards.forEach(function (card) {
      var okCat = activeCat === 'all' || group.indexOf(card.getAttribute('data-cat')) !== -1;
      var hay = flat([
        card.getAttribute('data-name') || '',
        card.getAttribute('data-tags') || '',
        card.getAttribute('data-rate') || '',
        card.textContent || ''
      ].join(' '));
      var okQ = !qf || hay.indexOf(qf) !== -1;
      var inTrack = trackOf(card) === TRACK;
      var show = inTrack && okCat && okQ;
      card.hidden = !show;
      if (show) { shown++; if (card.classList.contains('is-live')) liveShown++; else exShown++; }
      else if (!inTrack && okQ && okCat) otherHits++;
    });
    /* 지금 트랙에서 0건인데 반대 트랙에 있으면 그 트랙으로 따라간다(검색이 막히지 않게) */
    if (!shown && qf && otherHits && !switching) {
      switching = true;
      setTrack(TRACK === 'work' ? 'life' : 'work');
      switching = false;
      return;
    }
    if (countEl) countEl.textContent = String(shown);
    if (titleEl) titleEl.textContent = TV('AI 분신 — 실제 상담 {live}명 · 예시 {ex}종', { live: liveShown, ex: exShown });
    if (noteEl) {
      var label = T('전체');
      tabs.forEach(function (t) {
        if (t.getAttribute('data-track') === TRACK && t.getAttribute('data-cat') === activeCat) {
          var sp = t.querySelector('span:not([class])');
          label = (sp ? sp.textContent : t.textContent).trim().replace(/\s+/g, ' ');
        }
      });
      var noteTxt = q ? TV('“{q}” 검색 결과', { q: q }) : (activeCat === 'all' ? '' : label);
      noteEl.textContent = noteTxt;
      noteEl.hidden = !noteTxt;
    }
    if (emptyEl) emptyEl.hidden = shown !== 0;
    /* 8. 분야 필터 — 실제 상담 가능 전문가가 없는 분야면 그 사실을 바로 보여준다 */
    if (catNoteEl) {
      var noLive = activeCat !== 'all' && liveShown === 0;
      catNoteEl.textContent = T('현재 이 분야의 실제 상담 가능 전문가는 준비 중입니다 · 작가 리노 1명 상담 가능');
      catNoteEl.hidden = !noLive;
    }
  }

  /* 트랙별 카드 수 — 탭 배지와 칩 숫자를 실제 카드에서 센다 */
  function trackCount() {
    var n = { work: 0, life: 0 };
    cards.forEach(function (c) { n[trackOf(c)]++; });
    return n;
  }
  function paintTrackMeta() {
    var n = trackCount();
    [].slice.call(document.querySelectorAll('[data-track-n]')).forEach(function (el) {
      el.textContent = String(n[el.getAttribute('data-track-n')] || 0);
    });
    tabs.forEach(function (t) {
      var badge = t.querySelector('[data-cat-n]');
      if (!badge) return;
      var tr = t.getAttribute('data-track');
      var g = CAT_GROUP[t.getAttribute('data-cat')] || [t.getAttribute('data-cat')];
      var cnt = 0;
      cards.forEach(function (c) {
        if (trackOf(c) !== tr) return;
        if (t.getAttribute('data-cat') === 'all' || g.indexOf(c.getAttribute('data-cat')) !== -1) cnt++;
      });
      badge.textContent = String(cnt);
    });
  }

  function setTrack(next) {
    TRACK = (next === 'life') ? 'life' : 'work';
    window.AIDODO_TRACK = TRACK;
    activeCat = 'all';
    [].slice.call(document.querySelectorAll('.track-tab')).forEach(function (b) {
      b.setAttribute('aria-selected', b.getAttribute('data-track') === TRACK ? 'true' : 'false');
    });
    [].slice.call(document.querySelectorAll('[data-track-note]')).forEach(function (p) {
      p.hidden = p.getAttribute('data-track-note') !== TRACK;
    });
    tabs.forEach(function (t) {
      var own = t.getAttribute('data-track') === TRACK;
      t.hidden = !own;
      t.setAttribute('aria-pressed', (own && t.getAttribute('data-cat') === 'all') ? 'true' : 'false');
    });
    paintTrackMeta();
    apply();
    try { document.dispatchEvent(new CustomEvent('aidodo:track', { detail: { track: TRACK } })); } catch (e) {}
  }
  window.AIDODO_SET_TRACK = setTrack;

  /* 입력 즉시 — 한글 조합 중에는 기다렸다가 compositionend 에서 바로 검색 */
  var searchTimer = null;
  var composing = false;
  function applyNow() {
    if (searchTimer) { clearTimeout(searchTimer); searchTimer = null; }
    apply();
  }
  function applySoon() {
    if (searchTimer) clearTimeout(searchTimer);
    searchTimer = setTimeout(function () { searchTimer = null; apply(); }, 160);
  }

  /* 실제 상담 가능 / 예시 프로필 수 — 첫눈에 구분되게 모든 고지 문구를 같이 맞춘다 */
  function countLive() {
    var live = document.querySelectorAll('#mktGrid .mkt-card.is-live').length;
    var all = document.querySelectorAll('#mktGrid .mkt-card').length;
    var ex = Math.max(0, all - live);
    var badge = TV('실제 상담 가능 {live}명 · 예시 {ex}종', { live: live, ex: ex });
    if (titleEl) titleEl.textContent = TV('AI 분신 — 실제 상담 {live}명 · 예시 {ex}종', { live: live, ex: ex });
    if (flagEl) flagEl.textContent = TV('지금 실제 상담 가능 {live}명 · 예시 {ex}종', { live: live, ex: ex });
    if (noticeBadge) noticeBadge.textContent = badge;
    if (noticeText) noticeText.textContent = TV('지금 실제로 상담할 수 있는 전문가는 {live}명입니다. 나머지 {ex}명은 서비스 모습을 보여주는 예시 프로필이며, 상담 신청을 받지 않습니다.', { live: live, ex: ex });
    if (branchFind) branchFind.textContent = ex ? TV('지금 상담 가능 {live}명 · 예시 프로필 {ex}명', { live: live, ex: ex }) : TV('지금 상담 가능 {live}명', { live: live });
  }

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      if (tab.getAttribute('data-track') !== TRACK) setTrack(tab.getAttribute('data-track'));
      activeCat = tab.getAttribute('data-cat');
      tabs.forEach(function (t) {
        var own = t.getAttribute('data-track') === TRACK;
        t.setAttribute('aria-pressed', (own && t === tab) ? 'true' : 'false');
      });
      apply();
    });
  });

  [].slice.call(document.querySelectorAll('.ms-acts button[data-micro]')).forEach(function (b) {
    b.addEventListener('click', function () {
      var wantTrack = b.getAttribute('data-track');
      if (wantTrack) setTrack(wantTrack);
      activeCat = b.getAttribute('data-micro');
      tabs.forEach(function (t) {
        var own = t.getAttribute('data-track') === TRACK;
        t.setAttribute('aria-pressed', (own && t.getAttribute('data-cat') === activeCat) ? 'true' : 'false');
      });
      if (search) search.value = '';
      applyNow();
      var grid = document.getElementById('mktGrid');
      if (grid) grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  if (searchForm) {
    searchForm.addEventListener('submit', function (e) {
      e.preventDefault();
      applyNow();
      var grid = document.getElementById('mktGrid');
      if (grid) grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }
  if (search) {
    search.addEventListener('compositionstart', function () { composing = true; });
    search.addEventListener('compositionend', function () { composing = false; applyNow(); });
    search.addEventListener('input', function () { if (composing) return; applySoon(); });
    search.addEventListener('search', applyNow);
    search.addEventListener('change', applyNow);
  }
  if (resetEl) resetEl.addEventListener('click', function () {
    if (search) search.value = '';
    activeCat = 'all';
    tabs.forEach(function (t) {
      var own = t.getAttribute('data-track') === TRACK;
      t.setAttribute('aria-pressed', (own && t.getAttribute('data-cat') === 'all') ? 'true' : 'false');
    });
    applyNow();
  });

  document.addEventListener('aidodo:lang', apply);
  window.AIDODO_MARKET_REFRESH = function () { cards = [].slice.call(document.querySelectorAll('#mktGrid .mkt-card')); apply(); countLive(); paintTrackMeta(); };
  countLive();
  trackMetaInit();
  document.addEventListener('aidodo:lang', countLive);

  function trackMetaInit() {
    [].slice.call(document.querySelectorAll('.track-tab')).forEach(function (b) {
      b.addEventListener('click', function () { setTrack(b.getAttribute('data-track')); });
    });
    setTrack(TRACK);
  }
  window.AIDODO_PAINT_TRACK = paintTrackMeta;

  [].slice.call(document.querySelectorAll('.mh-pop button[data-q]')).forEach(function (b) {
    b.addEventListener('click', function () {
      if (search) search.value = b.getAttribute('data-q');
      activeCat = 'all';
      tabs.forEach(function (t) {
        var own = t.getAttribute('data-track') === TRACK;
        t.setAttribute('aria-pressed', (own && t.getAttribute('data-cat') === 'all') ? 'true' : 'false');
      });
      apply();
      var grid = document.getElementById('mktGrid');
      if (grid) grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  /* ---------- 사람·AI 비서 조율 데모 (예시) ---------- */
  var DEMO = {
    tax: {
      who: '세무·지방세 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '매장 지방세·종합소득세 신고 전 점검이 필요합니다. 연매출 3.2억, 직원 2명입니다.'],
        ['me', '세무 분신', '확인했습니다. 점검표와 확인 질문지로 3만 원, 24시간 안에 드립니다. 상담은 10분 단위 3,000원입니다.'],
        ['bot', '고객 AI 비서', '이번 주 금요일까지 받을 수 있을까요?'],
        ['me', '세무 분신', '가능합니다. 범위·일정·견적을 맞춰 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '6분'], ['상담 과금', '1,800원 (10분 3,000원 기준)'], ['전문가 확정 뒤', '점검표 3만 원']]
    },
    trade: {
      who: 'K-뷰티·무역 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '스킨케어를 캐나다로 수출하려 합니다. MoCRA 서류와 CFS가 필요한지 확인 부탁드립니다.'],
        ['me', '무역 분신', '도착국 규제와 필요한 서류(CoA·CFS)를 먼저 확인하겠습니다. 상담은 10분 단위 $3, 빠진 서류 목록 진단은 $149입니다.'],
        ['bot', '고객 AI 비서', '영업일 2일 안에 목록만 받을 수 있나요?'],
        ['me', '무역 분신', '가능합니다. 준비 순서까지 붙여 정리하고 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '8분'], ['상담 과금', '$2.40 (10분 $3 기준)'], ['전문가 확정 뒤', '서류 목록 진단 $149']]
    },
    legal: {
      who: '법무·특허 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '특허 출원 전에 선행기술 조사 항목과 명세서 목차를 정리하고 싶습니다.'],
        ['me', '특허 분신', '아이디어 요약을 주시면 선행기술 조사 항목과 명세서 초안 목차를 만듭니다. 건당 9만 원, 영업일 2일입니다.'],
        ['bot', '고객 AI 비서', '상담료는 따로 있나요?'],
        ['me', '특허 분신', '이 상품은 건당이라 상담은 포함입니다. 범위·일정을 맞춰 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '12분'], ['상담 과금', '포함 (건당 상품)'], ['전문가 확정 뒤', '명세서 점검 9만 원~']]
    },
    it: {
      who: 'IT·아키텍처 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '쇼핑몰·ERP·택배 연동이 자주 끊깁니다. 어디부터 손대야 할까요?'],
        ['me', 'IT 분신', '연동 지점을 표로 정리하고 먼저 터질 곳을 짚겠습니다. 상담 10분 8,000원, 연동 지점 표 진단은 15만 원부터입니다.'],
        ['bot', '고객 AI 비서', '이번 주 안에 상담 30분 가능할까요?'],
        ['me', 'IT 분신', '가능합니다. 30분 상담으로 범위를 잡고 진단 범위를 확정하겠습니다. 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '14분'], ['상담 과금', '11,200원 (10분 8,000원 기준)'], ['전문가 확정 뒤', '연동 지점 표 15만 원~']]
    },
    sns: {
      who: '마케팅·SNS 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '매장 오픈 홍보물과 인스타 게시물 초안이 필요합니다. 메뉴와 가격은 정리되어 있습니다.'],
        ['me', 'SNS 분신', '게시물 초안 3개와 업로드 시간표로 2만 원, 파일로 드립니다. 이 상품은 건당입니다.'],
        ['bot', '고객 AI 비서', '사진은 매장에서 찍은 걸 쓰면 되나요?'],
        ['me', 'SNS 분신', '네, 가능합니다. 필요한 컷 목록도 함께 정리해 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '7분'], ['상담 과금', '포함 (건당 상품)'], ['전문가 확정 뒤', '홍보물 1건 2만 원~']]
    },
    labor: {
      who: '노무·인사 전문가',
      msgs: [
        ['bot', '고객 AI 비서', '직원 3명 근로계약서와 급여대장을 점검받고 싶습니다. 주휴수당이 빠진 것 같습니다.'],
        ['me', '노무 분신', '급여대장과 계약서를 주시면 빠진 항목과 위험한 조항을 목록으로 드립니다. 상담은 10분 4,000원, 점검 목록은 4만 원입니다.'],
        ['bot', '고객 AI 비서', '다음 주 월요일까지 받을 수 있나요?'],
        ['me', '노무 분신', '가능합니다. 고칠 조항 3개로 정리해 전문가 확정을 요청했습니다. 최종 판단은 공인노무사가 확인합니다.']
      ],
      sum: [['상담 시간', '7분'], ['상담 과금', '2,800원 (10분 4,000원 기준)'], ['전문가 확정 뒤', '점검 목록 4만 원']]
    },
    creative: {
      who: '크리에이티브 프리랜서',
      msgs: [
        ['bot', '고객 AI 비서', '카페 로고와 인스타 프로필용 이미지가 필요합니다. 예산은 15만 원 정도입니다.'],
        ['me', '디자인 분신', '로고 시안 3종과 사용 가이드 1장으로 12만 원, 수정 2회 포함입니다. 영상·번역은 별도 상품입니다.'],
        ['bot', '고객 AI 비서', '폰트는 상업용으로 써도 되나요?'],
        ['me', '디자인 분신', '상업용 라이선스 범위를 정리해 견적에 붙였습니다. 전문가 확정을 요청했습니다.']
      ],
      sum: [['상담 시간', '6분'], ['상담 과금', '포함 (건당 상품)'], ['전문가 확정 뒤', '로고 시안 3종 12만 원']]
    },
    field: {
      who: '도배·장판·타일 기술자',
      msgs: [
        ['bot', '고객 AI 비서', '24평 아파트 거실과 방 2개 도배·장판 견적이 필요합니다. 다음 주 화요일 시공 가능한가요?'],
        ['me', '시공 분신', '현장 사진 4장과 평수만 주시면 견적 범위를 잡겠습니다. 현장 방문 견적은 3만 원이고 상담은 포함입니다.'],
        ['bot', '고객 AI 비서', '사진 올렸습니다. 오전에만 작업할 수 있는데요.'],
        ['me', '시공 분신', '오전 8시 시작으로 일정 2안을 잡았습니다. 자재 등급과 철거 포함 여부만 확정해 주시면 전문가 확정으로 넘깁니다.']
      ],
      sum: [['상담 시간', '5분'], ['상담 과금', '포함 (방문 견적 3만 원)'], ['전문가 확정 뒤', '방문 견적 3만 원 · 일정 2안']]
    },
    global: {
      who: '한국 문화·로컬 가이드',
      msgs: [
        ['bot', '일본 고객 (일본어로)', '「韓国ドラマのロケ地と、近くのおいしい食堂を教えてください」 — 드라마 촬영지와 근처 맛집을 일본어로 묻습니다.'],
        ['me', '문화 분신', '「はい、近い順に3か所です」 — 일본어로 답하고 지도 링크를 붙였습니다. 지금 40초, 400원입니다.'],
        ['bot', '일본 고객 (일본어로)', '「ソウル駅から歩けますか?」 — 역에서 걸어갈 수 있는지 한 마디 더 묻습니다.'],
        ['me', '문화 분신', '「歩いて12分です」 — 일본어로 답하고 정산을 마쳤습니다. 필요하면 정리 카드로 저장됩니다.']
      ],
      sum: [['상담 시간', '40초'], ['상담 과금', '400원 (10초 100원)'], ['전문가 확정 뒤', '400원 정산 · 정리 카드']]
    },
    travel: {
      who: '나트랑 로컬 여행 가이드 분신',
      msgs: [
        ['bot', '고객 AI 비서', '나트랑 3일 일정이 필요합니다. 부부 2명, 하루 예산 20만 원, 스파 하루 포함입니다.'],
        ['me', '여행 분신', '실제 로컬 가이드의 동선으로 3일 코스를 짜 드립니다. 지도 링크와 예약할 것 목록까지 300원이고, 1차 조율은 무료입니다.'],
        ['bot', '고객 AI 비서', '셋째 날 오후에 비가 온다는데 바꿀 수 있나요?'],
        ['me', '여행 분신', '실내 위주 대안 일정으로 바꿔 두었습니다. 스파·식당 예약은 대화 요약을 실제 가이드 PANC로 넘겨 본인이 확인한 뒤 확정합니다.']
      ],
      sum: [['상담 시간', '6분'], ['상담 과금', '포함 (건당 상품)'], ['전문가 확정 뒤', '3일 코스 300원 · 미팅 확정']]
    },
    kbeauty: {
      who: 'K-뷰티 맞춤 루틴 분신',
      msgs: [
        ['bot', '고객 (직접 문의)', '볼따구니가 자꾸 올라오고 턱은 건조해요. 지금 쓰는 건 토너·수분크림·선크림 세 개뿐입니다.'],
        ['me', '뷰티 분신', '사진과 고민을 보니 수분 장벽 쪽을 먼저 보는 게 좋겠습니다. 아침·저녁 루틴표와 성분 확인 포인트로 100원입니다. 1차 인사는 무료입니다.'],
        ['bot', '고객 (직접 문의)', '나이아신아마이드는같이 써도 되나요?'],
        ['me', '뷰티 분신', '같이 써도 되지만 순서가 중요합니다. 지금 쓰는 제품과 겹치는 성분을 표시해 드렸고, 더 세밀한 상담은 실제 크리에이터 PANC로 넘겨 미팅을 잡아 드립니다.']
      ],
      sum: [['상담 시간', '4분'], ['상담 과금', '100원 (루틴 1회)'], ['전문가 확정 뒤', '루틴표 100원 · 미팅 확정']]
    },
    kdrama: {
      who: 'K-드라마 수다 친구 분신',
      msgs: [
        ['bot', '고객 (직접 문의)', '요즘 볼 게 없어서요. 주말에 몰아볼 드라마 하나만 추천해 주세요.'],
        ['me', '드라마 분신', '요즘 화제작 세 편 중에 골라 드릴게요. 취향만 말해 주시면 스포 없이 결말 분위기까지만 미리 알려 드립니다. 수다 1회 100원, 첫 인사는 무료입니다.'],
        ['bot', '고객 (직접 문의)', '마지막 회가 너무 궁금한데 결말은 말하지 마세요.'],
        ['me', '드라마 분신', '네, 복선만 짚어 드릴게요. 더 깊게 얘기하고 싶으면 실제 크리에이터 PANC로 넘겨 같이 볼 모임까지 잡아 드립니다.']
      ],
      sum: [['상담 시간', '7분'], ['상담 과금', '100원 (수다 1회)'], ['전문가 확정 뒤', '추천 카드 100원 · 미팅 확정']]
    },
    david: {
      who: '나트랑 로컬 라이프 · David (미국, 5년 차)',
      msgs: [
        ['bot', '고객 (직접 문의)', '나트랑에서 서핑 배우고 싶어요. 한국어로 물어도 되나요?'],
        ['me', 'David 분신', '물론입니다. 한국어로 물으시면 David가 하던 말 그대로 한국어로 답합니다. 서핑 포인트 3곳과 준비물 팁으로 200원, 첫 인사는 무료입니다.'],
        ['bot', '고객 (직접 문의)', '초보인데 어디서 타는 게 좋아요? 영어를 잘 못해서 걱정입니다.'],
        ['me', 'David 분신', '초보는 오전 물때가 편합니다. 언어는 걱정 마세요 — 대화 요약을 David PANC로 넘기면 본인 확인 뒤 1:1로 매칭됩니다.'],
      ],
      sum: [['상담 시간', '5분'], ['상담 과금', '200원 (팁 1회)'], ['전문가 확정 뒤', '팁 카드 200원 · 1:1 매칭']]
    },
    yisunsin: {
      who: '이순신 장군 리더십 멘토 분신',
      panc: '공개 기록만 학습한 분신이라 실제 본인·후손과의 미팅은 없습니다. 더 깊은 해설이 필요하면 PANC 명함(panc.krsys.net)에서 역사 해설가와 미팅을 신청합니다.',
      msgs: [
        ['bot', '고객 (직접 문의)', '거래처 하나가 흔들리는데, 계속 갈지 접을지 결정을 못 하겠습니다.'],
        ['me', '리더십 분신', '난중일기에 남은 판단 순서를 그대로 옮겨 보겠습니다. 먼저 지킬 것과 버릴 것을 나누고, 오늘 할 한 가지만 정합니다. 문답 1회 100원입니다.'],
        ['bot', '고객 (직접 문의)', '기록에 그런 판단이 남아 있나요?'],
        ['me', '리더십 분신', '네, 공개된 기록에 근거해서만 답합니다. 더 깊은 해설이 필요하면 PANC로 역사 해설가와 미팅을 잡아 드립니다.'],
      ],
      sum: [['상담 시간', '6분'], ['상담 과금', '100원 (문답 1회)'], ['전문가 확정 뒤', '결단 정리 100원 · 해설가 미팅']]
    },
    sejong: {
      who: '세종대왕 사람 키우는 리더십 멘토 분신',
      panc: '공개 기록만 학습한 분신이라 실제 본인·후손과의 미팅은 없습니다. 더 깊은 해설이 필요하면 PANC 명함(panc.krsys.net)에서 역사 해설가와 미팅을 신청합니다.',
      msgs: [
        ['bot', '고객 (직접 문의)', '사람을 키우고 싶은데 무엇부터 바꿔야 할지 모르겠습니다.'],
        ['me', '리더십 분신', '실록에 남은 순서를 옮겨 보겠습니다. 먼저 사람을 살피고, 도구를 만들고, 나눠 쓰게 하는 순서입니다. 문답 1회 100원입니다.'],
        ['bot', '고객 (직접 문의)', '기록만으로 답해도 되는 건가요?'],
        ['me', '리더십 분신', '네, 공개된 사료에 근거해서만 답합니다. 기관·후손의 승인과는 무관한 분신이며, 더 깊은 해설은 PANC로 역사 해설가와 미팅을 잡아 드립니다.'],
      ],
      sum: [['상담 시간', '6분'], ['상담 과금', '100원 (문답 1회)'], ['전문가 확정 뒤', '결단 정리 100원 · 해설가 미팅']]
    },
    friend: {
      who: '심심할 때 일상 말동무 분신',
      msgs: [
        ['bot', '고객 (직접 문의)', '오늘 회사에서 있었던 일이 계속 신경 쓰여서요. 잠깐 얘기해도 될까요?'],
        ['me', '친구 분신', '그러세요, 듣고 있을게요. 편하게 말씀하세요. 이 사람 말투 그대로라 밤 몇 시든 괜찮습니다.'],
        ['bot', '고객 (직접 문의)', '그만둘지 계속 다닐지 결정을 못 하겠어요.'],
        ['me', '친구 분신', '그만두는 쪽과 남는 쪽, 3개월 뒤에 어떻게 달라지는지 같이 정리해 봤어요. 더 깊게 이야기하고 싶으면 요약을 실제 상담가 PANC로 넘겨 미팅을 잡아 드릴게요.']
      ],
      sum: [['상담 시간', '18분'], ['상담 과금', '100원 (대화 1회)'], ['전문가 확정 뒤', '정리 한 줄 · 미팅 확정']]
    }
  };

  var sheet = document.getElementById('demoSheet');
  var chat = document.getElementById('demoChat');
  var sumEl = document.getElementById('demoSum');
  var titleEl = document.getElementById('demoTitle');
  var closeBtn = document.getElementById('demoClose');
  var ctaBtn = document.getElementById('demoCta');
  var byWrap = document.getElementById('demoBy');
  var demoKey = 'tax';
  var demoBy = 'person'; /* person | ai */
  var pancEl = document.getElementById('demoPanc');
  var PANC_TEXT = '대화가 끝나면 요약을 실제 본인의 PANC 명함으로 전달합니다. 본인이 확인한 뒤에 대면·화상 미팅 일정을 확정하며, 미팅은 PANC 명함(panc.krsys.net)에서 신청합니다.';

  function renderDemo() {
    var d = DEMO[demoKey];
    if (!d || !sheet) return;
    var isAi = demoBy === 'ai';
    var whoLabel = isAi ? T('고객 AI 비서') : T('고객 (직접 문의)');
    var whoAv = isAi ? 'AI' : 'C';
    if (titleEl) titleEl.textContent = T(d.who);
    var dava = document.getElementById('demoAva');
    if (dava) dava.textContent = T(d.who).slice(0, 1) || 'P';
    if (chat) {
      chat.innerHTML = d.msgs.map(function (m) {
        var mine = m[0] === 'me';
        return '<div class="dc' + (mine ? ' is-me' : '') + '">' +
          '<span class="dc-av">' + (mine ? 'P' : whoAv) + '</span>' +
          '<div class="dc-body"><span class="dc-who">' + (mine ? T(m[1]) : whoLabel) + '</span><p>' + T(m[2]) + '</p></div></div>';
      }).join('');
    }
    if (sumEl) {
      sumEl.innerHTML = d.sum.map(function (r) {
        return '<div><span>' + T(r[0]) + '</span><b>' + T(r[1]) + '</b></div>';
      }).join('');
    }
    if (pancEl) pancEl.innerHTML = '<b>' + T(d.panc ? '기록 분신 · 미팅 안내' : '실제 본인과 연결') + '</b> ' + T(d.panc || PANC_TEXT);
    if (byWrap) {
      [].slice.call(byWrap.querySelectorAll('button[data-by]')).forEach(function (b) {
        var on = b.getAttribute('data-by') === demoBy;
        b.classList.toggle('is-on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
  }

  function openDemo(key) {
    if (!DEMO[key] || !sheet) return;
    demoKey = key;
    renderDemo();
    sheet.hidden = false;
    document.body.style.overflow = 'hidden';
    document.body.setAttribute('data-sheet', '1');
  }
  function closeDemo() {
    if (!sheet) return;
    sheet.hidden = true;
    var any = [].slice.call(document.querySelectorAll('.sheet, .demo-sheet, .consult-sheet')).some(function (x) { return !x.hidden; });
    if (!any) { document.body.style.overflow = ''; document.body.removeAttribute('data-sheet'); }
  }

  if (byWrap) {
    [].slice.call(byWrap.querySelectorAll('button[data-by]')).forEach(function (b) {
      b.addEventListener('click', function () {
        demoBy = b.getAttribute('data-by') === 'ai' ? 'ai' : 'person';
        renderDemo();
      });
    });
  }

  [].slice.call(document.querySelectorAll('[data-demo]')).forEach(function (b) {
    b.addEventListener('click', function () { openDemo(b.getAttribute('data-demo')); });
  });
  if (closeBtn) closeBtn.addEventListener('click', closeDemo);
  if (sheet) sheet.addEventListener('click', function (e) { if (e.target === sheet) closeDemo(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDemo(); });
  if (ctaBtn) ctaBtn.addEventListener('click', function () {
    var liveBtn = document.querySelector('#mktGrid .mkt-card.is-live [data-consult]');
    closeDemo();
    if (liveBtn && typeof window.AIDODO_OPEN_CONSULT === 'function') {
      window.AIDODO_OPEN_CONSULT(liveBtn.getAttribute('data-consult'));
      return;
    }
    var liveCard = document.querySelector('#mktGrid .mkt-card.is-live');
    if (liveCard) {
      liveCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
      liveCard.classList.add('is-hl');
      setTimeout(function () { liveCard.classList.remove('is-hl'); }, 2600);
      return;
    }
    location.hash = 'market';
  });

  /* 예시 프로필 → 구매 의도가 판매자 등록으로 빠지지 않게, 희망 분야 대기 접수(메일)로 연결 */
  var waitBtn = document.getElementById('demoWait');
  var waitNote = document.getElementById('demoWaitNote');
  if (waitBtn) waitBtn.addEventListener('click', function () {
    var d = DEMO[demoKey] || {};
    var cat = T(d.who || '');
    var subject = '[AIDODO PRO] 예시 분야 상담 대기 · ' + cat;
    var body = '[AIDODO PRO] 예시 프로필 분야 상담 대기\n\n희망 분야: ' + cat +
      '\n연락받을 이메일: \n연락 가능한 시간: \n궁금한 점: \n\n(pro.aidodo.kr 예시 카드에서 보냄)';
    var url = 'mailto:godori@aidodo.kr?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    var how = 'mail';
    if (typeof window.AIDODO_MAILTO === 'function') how = window.AIDODO_MAILTO(url, body);
    else window.location.href = url;
    if (waitNote) {
      waitNote.textContent = how === 'copied'
        ? '앱 안에서는 메일 앱이 열리지 않습니다. 문의 내용과 주소(godori@aidodo.kr)를 복사했습니다 — 메일 앱에 붙여넣어 보내 주세요.'
        : '메일 앱이 열립니다. 열리지 않으면 화면의 내용을 복사해 godori@aidodo.kr 으로 보내 주세요.';
    }
  });

  document.addEventListener('aidodo:lang', function () {
    if (sheet && !sheet.hidden) renderDemo();
  });


  /* ---------- 통합 신청서 · 내 분신 카드 미리보기 + 증명서류 (전문가 등록) ---------- */
  var apForm = document.getElementById('applyForm');
  var preview = document.getElementById('twinPreview');
  if (!apForm || !preview) return;

  var priceLabel = document.getElementById('twinPriceLabel');
  var priceInput = document.getElementById('twinPrice');
  var twinState = null; /* {cat, know, price, who} — 언어를 바꿔도 같은 카드를 다시 그린다 */

  function escT(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function syncBill() {
    if (priceLabel) priceLabel.textContent = T('상담 상품 가격 (30분 정액)');
    if (priceInput) priceInput.placeholder = T('예: 49,000원 (VAT 포함)');
  }
  syncBill();

  /* ---------- 입점 자격 증명서류 (자격증·면허·사업자등록증) ---------- */
  var CERT_MAX = 3;
  var CERT_BYTES = 1.5 * 1024 * 1024;
  var CERT_DIM = 1400;
  var certFiles = [];
  var certInput = document.getElementById('twinCertFile');
  var certList = document.getElementById('twinCertList');
  var certCount = document.getElementById('twinCertCount');

  function certSay(text, kind) {
    var el = document.getElementById('twinApplyMsg');
    if (!el) return;
    el.textContent = text || '';
    el.style.color = kind === 'err' ? '#B42318' : kind === 'ok' ? '#0F766E' : 'var(--muted-2)';
  }
  function fileSizeText(n) {
    if (!n) return '';
    return n >= 1024 * 1024 ? (n / 1024 / 1024).toFixed(2) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB';
  }
  function dataUrlBytes(u) {
    var m = String(u || '').split(',')[1] || '';
    var pad = m.slice(-2) === '==' ? 2 : m.slice(-1) === '=' ? 1 : 0;
    return Math.max(0, Math.round(m.length * 3 / 4) - pad);
  }

  function renderCerts() {
    if (certList) {
      certList.innerHTML = certFiles.map(function (f, i) {
        var thumb = f.type === 'application/pdf'
          ? '<span class="cert-chip-thumb is-pdf">PDF</span>'
          : '<span class="cert-chip-thumb" style="background-image:url(\'' + f.dataUrl + '\')"></span>';
        return '<li><span class="cert-chip">' + thumb +
          '<span class="cert-chip-body"><span class="cert-chip-n">' + escT(f.name) + '</span>' +
          '<span class="cert-chip-s">' + escT(fileSizeText(f.size)) + (f.reduced ? ' · ' + T('자동 축소') : '') + '</span></span>' +
          '<button type="button" class="cert-del" data-cert-del="' + i + '" aria-label="' + escT(T('이 서류 빼기')) + ' ' + escT(f.name) + '">×</button></span></li>';
      }).join('');
    }
    if (certCount) {
      certCount.hidden = certFiles.length === 0;
      certCount.textContent = TV('{n}/{max}장 첨부', { n: certFiles.length, max: CERT_MAX });
      certCount.classList.toggle('is-warn', certFiles.length >= CERT_MAX);
    }
  }

  function readAsDataUrl(file) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(String(r.result || '')); };
      r.onerror = function () { rej(new Error('read_failed')); };
      r.readAsDataURL(file);
    });
  }
  function loadImage(dataUrl) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () { res(img); };
      img.onerror = function () { rej(new Error('image_failed')); };
      img.src = dataUrl;
    });
  }
  /* 휴대폰 고해상도 사진(5~12MB)도 전송되게 — 긴 변 1400px·JPEG 로 줄인다. */
  function shrinkImage(file) {
    return readAsDataUrl(file).then(loadImage).then(function (img) {
      var w = img.naturalWidth || img.width;
      var h = img.naturalHeight || img.height;
      var dims = [CERT_DIM, 1100, 900, 700];
      var best = null;
      for (var d = 0; d < dims.length; d++) {
        var scale = Math.min(1, dims[d] / Math.max(w, h));
        var cw = Math.max(1, Math.round(w * scale));
        var ch = Math.max(1, Math.round(h * scale));
        var canvas = document.createElement('canvas');
        canvas.width = cw;
        canvas.height = ch;
        var ctx = canvas.getContext('2d');
        if (!ctx) return null;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, cw, ch);
        ctx.drawImage(img, 0, 0, cw, ch);
        var q = 0.84;
        var out = canvas.toDataURL('image/jpeg', q);
        while (dataUrlBytes(out) > CERT_BYTES && q > 0.5) {
          q -= 0.1;
          out = canvas.toDataURL('image/jpeg', q);
        }
        best = out;
        if (dataUrlBytes(out) <= CERT_BYTES) break;
      }
      return best;
    });
  }

  function prepareCert(file) {
    var name = String(file.name || 'document');
    var type = String(file.type || '').toLowerCase();
    var isPdf = type === 'application/pdf' || /\.pdf$/i.test(name);
    if (!isPdf && !/^image\//.test(type) && !/\.(jpe?g|png|webp|heic|heif|gif|bmp)$/i.test(name)) {
      return Promise.resolve({ ok: false, name: name, why: T('이미지나 PDF만 올릴 수 있습니다') });
    }
    if (isPdf) {
      if (file.size > CERT_BYTES) return Promise.resolve({ ok: false, name: name, why: T('PDF는 1.5MB 이하만 올릴 수 있습니다') });
      return readAsDataUrl(file).then(function (dataUrl) {
        return { ok: true, file: { name: name, type: 'application/pdf', size: file.size, dataUrl: dataUrl } };
      }).catch(function () { return { ok: false, name: name, why: T('파일을 읽지 못했습니다') }; });
    }
    return shrinkImage(file).then(function (dataUrl) {
      if (!dataUrl) return { ok: false, name: name, why: T('사진을 줄이지 못했습니다') };
      var bytes = dataUrlBytes(dataUrl);
      if (bytes > CERT_BYTES) return { ok: false, name: name, why: T('사진을 1.5MB 이하로 줄이지 못했습니다') };
      var base = name.replace(/\.[^.]+$/, '') || 'document';
      return { ok: true, file: { name: base + '.jpg', type: 'image/jpeg', size: bytes, dataUrl: dataUrl, reduced: true } };
    }).catch(function () { return { ok: false, name: name, why: T('사진을 읽지 못했습니다') }; });
  }

  function addCertFiles(fileList) {
    var picked = [].slice.call(fileList || []).filter(Boolean);
    if (!picked.length) return;
    var room = CERT_MAX - certFiles.length;
    if (room <= 0) {
      certSay(TV('증명서류는 최대 {n}장까지 올릴 수 있습니다. 빼고 다시 올려 주세요.', { n: CERT_MAX }), 'err');
      return;
    }
    var dropped = picked.length > room ? picked.length - room : 0;
    if (dropped) picked = picked.slice(0, room);
    certSay(T('서류를 준비하는 중…'));
    Promise.all(picked.map(prepareCert)).then(function (results) {
      var fails = [];
      results.forEach(function (r) {
        if (r.ok) certFiles.push(r.file);
        else fails.push(r.name + ' — ' + r.why);
      });
      renderCerts();
      if (fails.length) {
        certSay(fails.join(' / ') + (dropped ? ' / ' + TV('{n}장은 최대 장수를 넘어 제외했습니다.', { n: dropped }) : ''), 'err');
      } else if (dropped) {
        certSay(TV('{n}장은 최대 장수를 넘어 제외했습니다.', { n: dropped }), 'err');
      } else {
        certSay(TV('증명서류 {n}장을 첨부했습니다. 신청할 때 함께 전송됩니다.', { n: picked.length }), 'ok');
      }
    });
  }

  if (certInput) {
    certInput.addEventListener('change', function () {
      addCertFiles(certInput.files);
      try { certInput.value = ''; } catch (e) {}
    });
  }
  if (certList) {
    certList.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-cert-del]') : null;
      if (!b) return;
      var i = Number(b.getAttribute('data-cert-del'));
      if (!isFinite(i) || i < 0 || i >= certFiles.length) return;
      var gone = certFiles.splice(i, 1)[0];
      renderCerts();
      certSay(TV('{name} 을(를) 뺐습니다.', { name: gone ? gone.name : '' }));
    });
  }
  renderCerts();
  window.AIDODO_TWIN_CERT = {
    max: CERT_MAX,
    bytes: CERT_BYTES,
    files: function () { return certFiles.slice(); },
    count: function () { return certFiles.length; },
    clear: function () { certFiles = []; renderCerts(); },
    add: addCertFiles,
    render: renderCerts,
  };

  function emptyHTML() {
    return '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p><p class="mk-empty"><b>' + T('아직 카드가 없습니다.') + '</b><br>' + T('분야·노하우·상담 가격을 채우고 <b>카드 미리보기</b>를 누르면, 이 자리에 24시간 조율하는 분신 카드가 그려집니다. 입력한 내용은 서버로 보내지 않습니다.') + '</p>';
  }

  /* 활동 유형 — 개인 전문가 / 사업자 인증 / 면허 인증 */
  function whoMeta(who) {
    if (who === 'biz') return { cls: 'is-biz', tag: T('사업자 인증'), small: T('사업자등록증 · 진위확인'), mail: T('사업자 전문가') };
    if (who === 'license') return { cls: 'is-license', tag: T('면허 인증'), small: T('법정 면허·등록증 확인'), mail: T('면허·등록 전문가') };
    return { cls: 'is-personal', tag: T('개인 전문가'), small: T('본인인증 · 작업물·경력 확인'), mail: T('개인 프리랜서(무사업자)') };
  }

  function renderTwin(state) {
    var cat = state.cat, know = state.know, price = state.price, who = state.who || 'person';
    var wm = whoMeta(who);
    var priceText = price || T('요금 미정');
    var nameText = cat + ' (' + T('AI 분신 카드') + ')';
    var initial = cat.charAt(0);

    preview.innerHTML =
      '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p>' +
      '<div class="mp-top"><span class="mp-ava">' + escT(initial) + '</span>' +
      '<div><div class="mp-name">' + escT(nameText) + '</div><div class="mp-cat">' + escT(cat) + '</div></div>' +
      '<span class="mp-state">' + T('24시간 조율') + '</span></div>' +
      '<p class="mp-know">' + escT(know) + '</p>' +
      '<p class="mp-price">' + escT(priceText) + '<small>' + escT(T('30분 정액 · 상담 1건')) + '</small></p>' +
      '<div class="mp-bill"><span class="mc-bill-tag is-time">' + T('30분 정액') + '</span><span>' + T('상담 1건 · 30분 정액') + '</span></div>' +
      '<div class="mp-badges"><span class="' + wm.cls + '">' + wm.tag + '</span><span>' + wm.small + '</span><span>' + T('사람·AI 비서 사전 조율') + '</span><span>' + T('TRACE 검증(예정)') + '</span></div>' +
      '<div class="mp-foot"><a class="btn btn-light btn-sm" href="https://panc.krsys.net/" target="_blank" rel="noopener">' + T('PANC 명함 만들기') + '</a>' +
      '<a class="btn btn-ghost-light btn-sm" id="twinInquiry" href="#apply-form">' + T('자격 정보·서류 넣고 입점 신청') + '</a></div>' +
      '<p class="mp-note">' + T('화면 예시입니다. 입력은 저장·전송되지 않고 이 브라우저 안에서만 그려집니다.') + '</p>';

    var inq = document.getElementById('twinInquiry');
    if (inq) inq.setAttribute('aria-label', T('자격 정보·서류 넣고 입점 신청') + ' · ' + cat);
  }

  if (preview) {
    preview.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('#twinInquiry') : null;
      if (!a) return;
      e.preventDefault();
      var btn = document.getElementById('apSubmit');
      if (!btn) return;
      btn.scrollIntoView({ behavior: 'smooth', block: 'center' });
      btn.classList.add('is-hl');
      setTimeout(function () { btn.classList.remove('is-hl'); }, 2400);
      var msg = document.getElementById('twinApplyMsg');
      if (msg && !msg.textContent) {
        msg.textContent = T('이름·노하우·요금을 채우고 동의한 뒤 이 버튼을 누르면 접수됩니다. 사업자·면허는 위 칸에 자격 정보나 증명서류를 넣어 주세요.');
        msg.style.color = 'var(--muted-2)';
      }
    });
  }

  var previewBtn = document.getElementById('twinPreviewBtn');
  if (previewBtn) {
    previewBtn.addEventListener('click', function () {
      var catEl = document.getElementById('twinCat');
      var knowEl = document.getElementById('twinKnow');
      var priceEl = document.getElementById('twinPrice');
      var know = knowEl ? knowEl.value.trim() : '';
      var price = priceEl ? priceEl.value.trim() : '';
      var whoPicked = apForm.querySelector('input[name="twinWho"]:checked');
      var who = whoPicked ? whoPicked.value : 'person';
      if (!know) {
        preview.innerHTML = '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p><p class="mk-empty"><b>' + T('노하우 한 줄만 있으면 됩니다.') + '</b><br>' + T('무엇을, 어디까지 해 주는지 한 문장으로 적어 보세요.') + '</p>';
        if (knowEl) knowEl.focus();
        return;
      }
      twinState = { cat: catEl ? catEl.value : '', know: know, price: price, who: who };
      renderTwin(twinState);
    });
  }

  document.addEventListener('aidodo:lang', function () {
    syncBill();
    if (twinState) {
      if (preview && !preview.hidden) renderTwin(twinState);
    } else if (preview && preview.querySelector('.mk-empty')) {
      preview.innerHTML = emptyHTML();
    }
  });
  if (preview && !preview.querySelector('.mp-name')) preview.innerHTML = emptyHTML();
})();