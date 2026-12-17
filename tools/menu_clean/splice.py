#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-17 PRO 메뉴 정리 — index.html 일괄 반영 스플라이스."""
import io, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(ROOT, 'index.html')

src = io.open(P, encoding='utf-8').read()

def rd(name):
    return io.open(os.path.join(D, name), encoding='utf-8').read().rstrip('\n')

def must(cond, msg):
    if not cond:
        raise SystemExit('FAIL: ' + msg)

def cut(a, b, s=None):
    """return (before, between, after) for substrings a..b (b not included)"""
    t = src if s is None else s
    i = t.find(a)
    must(i >= 0, 'anchor not found: ' + a[:60])
    j = t.find(b, i + len(a))
    must(j >= 0, 'end anchor not found: ' + b[:60])
    return t[:i], t[i:j], t[j:]

n0 = len(src)

# ---------- 1. 헤더 CTA ----------
old = '<a class="hdr-join" href="#join-apply" data-nav="join-apply">전문가 등록 · 기업 도입 신청</a>'
new = '<a class="hdr-join" href="https://panc.krsys.net/c/cmxb4crzj011d8pn7jvjchriw" target="_blank" rel="noopener">상담 신청</a>'
must(old in src, 'hdr-join')
src = src.replace(old, new, 1)

# ---------- 2. 사이드 메뉴 ----------
pre, mid, post = cut('<nav class="side-nav" aria-label="주요 메뉴">', '</nav>')
src = pre + rd('sidenav.html') + post

# ---------- 3. 홈(view-market) ----------
pre, mid, post = cut('  <!-- ==================== 뷰 1 · AI 전문가 (첫 화면) ==================== -->',
                     '  <!-- ==================== 뷰 · 내 분신 올리기 (☰) ==================== -->')
g0 = mid.find('<div class="mkt-grid" id="mktGrid">')
g1 = mid.find('<p class="mkt-empty"', g0)
must(g0 >= 0 and g1 > g0, 'grid extract')
grid = mid[g0:g1].rstrip('\n')
a0 = mid.find('<p class="mkt-ask">', g1)
a1 = mid.find('</p>', a0) + 4
must(a0 >= 0, 'ask extract')
asks = mid[a0:a1]

home = rd('home.html')
must('<!--MKT_GRID-->' in home and '<!--MKT_ASKS-->' in home, 'home placeholders')
home = home.replace('<!--MKT_GRID-->', grid, 1).replace('<!--MKT_ASKS-->', asks, 1)
src = pre + home + '\n' + post

# ---------- 4. 통합 신청 뷰 (옛 내 분신 올리기 + 입점 자격 자리) ----------
pre, mid, post = cut('  <!-- ==================== 뷰 · 내 분신 올리기 (☰) ==================== -->',
                     '  <!-- ==================== 뷰 · 서비스 안내 · 요금·크레딧 (☰) ==================== -->')
src = pre + rd('apply_view.html') + '\n\n' + post

# ---------- 5. 성인·위인 뷰 ----------
pre, mid, post = cut('  <!-- ==================== 뷰 · 사람과 지성 (판크 실제 명함 + 성인·위인 10인) ==================== -->',
                     '  <!-- ==================== 뷰 · 내 서랍 (가족 보관함 · 완전 비공개) ==================== -->')
src = pre + rd('amateur_new.html') + '\n\n' + post

# ---------- 6. 내 서랍(비공개) ----------
old = '    <button class="btn btn-outline btn-sm" type="button" id="shelfDemoBtn" data-shelf-demo aria-pressed="false">로그인 체험</button>\n'
must(old in src, 'shelfDemoBtn')
src = src.replace(old, '', 1)

old = '<span class="shelf-who" id="shelfWho">비로그인 — 둘러보기만</span>'
must(old in src, 'shelfWho')
src = src.replace(old, '<span class="shelf-who" id="shelfWho">비로그인 — 완전 비공개 · 로그인 후 열림</span>', 1)

pre, mid, post = cut('      <div class="shelf-locked" id="shelfLocked">', '\n\n      <div id="shelfBody" hidden>')
new_lock = '''      <div class="shelf-locked" id="shelfLocked">
        <h2>내 서랍 · 가족 보관함은 완전 비공개입니다</h2>
        <p>가족 보관함과 최근 대화는 내 계정에만 남는 기록입니다. 로그인 전에는 이 안내만 보이고, 가족 모델·최근 대화·등록 관리 같은 예시 데이터와 입력 폼은 통합 로그인(cloud.aidodo.kr) 뒤에만 열립니다.</p>
        <p>통합 로그인을 하면 어느 기기에서든 이어지고, 대화·과금·정산도 같은 계정으로 기록됩니다.</p>
        <div class="auth-foot">
          <a class="btn btn-primary" href="https://cloud.aidodo.kr/account/?next=https%3A%2F%2Fpro.aidodo.kr%2F%23drawer" data-login-go>통합 로그인</a>
        </div>
        <p class="auth-note">공개 방문자에게는 예시 데이터도 보여 드리지 않습니다.</p>
      </div>'''
src = pre + new_lock + post

# ---------- 7. 안내(고객용) / 수익 구조(전문가용) ----------
old = '<p class="eyebrow">어떻게 돈이 되나?</p>'
must(old in src, 'money eyebrow')
src = src.replace(old, '<p class="eyebrow">어떻게 돈이 되나? · 전문가용</p>', 1)

old = '<p class="gh-k">서비스 안내</p>'
must(old in src, 'guide kicker')
src = src.replace(old, '<p class="gh-k">서비스 안내 · 상담 고객용</p>', 1)

lines = src.split('\n')
hit = 0
for i, ln in enumerate(lines):
    if '배분 — 전문가 60% : AIDODO 40%</b> (정식 오픈 시 적용 예정)' in ln:
        lines[i] = '          <p class="shelf-note"><b>전문가 정산 배분은 「전문가 수익 구조」 메뉴에서 안내합니다.</b> 이 화면은 상담 고객이 보는 안내·요금이며, 상담 상품과 요금만 적습니다. <a href="#money" data-nav="money" style="color:var(--accent);font-weight:650;">전문가 수익 구조 · 정산 보기 →</a></p>'
        hit += 1
must(hit == 1, 'guide 60:40 line count %d' % hit)
src = '\n'.join(lines)

# ---------- 8. 심화 과정 뷰에서 옛 패키지 신청서(#apply) 제거 ----------
pre, mid, post = cut('    <section class="section section--navy" id="apply">',
                     '    <section class="section section--tight" id="terms">')
src = pre + post

# ---------- 9. 푸터 링크 ----------
i = src.find('<nav class="foot-links" aria-label="바로가기">')
j = src.find('</nav>', i) + len('</nav>')
must(i > 0, 'foot-links')
new_foot = '''<nav class="foot-links" aria-label="바로가기">
      <a href="#market" data-nav="market">홈</a>
      <a href="#apply" data-nav="apply">전문가 신청</a>
      <a href="#packages" data-nav="packages">상담 뒤 심화 과정</a>
      <a href="#guide" data-nav="guide">서비스 안내</a>
      <a href="/terms.html">이용약관</a>
      <a href="/privacy.html">개인정보처리방침</a>
      <a href="#who" data-nav="who" id="footContact">문의</a>
      <a href="#" id="footInstall">앱 설치</a>
    </nav>'''
src = src[:i] + new_foot + src[j:]

# ---------- 10. 옛 #preview 링크 → 통합 신청 ----------
src = src.replace('<a class="btn btn-primary btn-sm" href="#preview" data-nav="preview">내 분신 카드 만들기</a>',
                  '<a class="btn btn-primary btn-sm" href="#apply" data-nav="apply" data-apply-kind="expert">내 분신 카드 만들기</a>')
src = src.replace('<a class="btn btn-primary btn-sm" href="#preview" data-nav="preview">내 분신 미리보기</a>',
                  '<a class="btn btn-primary btn-sm" href="#apply" data-nav="apply" data-apply-kind="expert">내 분신 미리보기</a>')

# ---------- 11. 라우팅 스크립트 ----------
old = """  var VIEW_OF = {
    market: 'market', money: 'money', packages: 'packages', drawer: 'drawer', amateur: 'amateur',
    preview: 'preview', who: 'who', guide: 'guide',
    /* 뷰 안의 섹션 해시 → 뷰 */
    experts: 'market', join: 'money',
    products: 'packages', process: 'packages', run: 'packages',
    apply: 'packages', terms: 'packages', faq: 'packages', compare: 'packages',
    shelf: 'drawer', family: 'drawer', myshelf: 'drawer',
    amPeople: 'amateur', amGrid: 'amateur', amGreat: 'amateur'
  };"""
new = """  var VIEW_OF = {
    market: 'market', money: 'money', packages: 'packages', drawer: 'drawer', amateur: 'amateur',
    apply: 'apply', guide: 'guide',
    /* 뷰 안의 섹션 해시 → 뷰 (옛 해시도 통합 신청·판크 명함으로 잇는다) */
    experts: 'market', join: 'money',
    products: 'packages', process: 'packages', run: 'packages',
    terms: 'packages', faq: 'packages', compare: 'packages',
    preview: 'apply', who: 'apply', 'join-apply': 'apply', 'apply-form': 'apply',
    shelf: 'drawer', family: 'drawer', myshelf: 'drawer',
    amPeople: 'amateur', amGrid: 'amateur', amGreat: 'amateur'
  };"""
must(old in src, 'VIEW_OF')
src = src.replace(old, new, 1)

old = """  var TITLES = {
    market: 'AI 전문가 바로 연결 · PANC AI 분신 마켓 | AIDODO PRO',
    money: '어떻게 돈이 되나? · AI 분신 마켓 | AIDODO PRO',
    packages: '상담 뒤 심화 과정 | AIDODO PRO',
    drawer: '내 서랍 · 가족 보관함 (완전 비공개) | AIDODO PRO',
    amateur: '🏛️ 성인 · 위인 10인 · 판크 실제 명함 | AIDODO PRO',
    preview: '내 분신 올리기 · 카드 미리보기 | AIDODO PRO',
    who: '입점 자격 · 개인·사업자·면허 | AIDODO PRO',
    guide: '서비스 안내 · 요금·상품 | AIDODO PRO'
  };"""
new = """  var TITLES = {
    market: '리노 AX 진단 상담 30분 정액 49,000원 · AIDODO PRO',
    money: '전문가 수익 구조 · 정산 (전문가용) | AIDODO PRO',
    packages: '상담 뒤 심화 과정 | AIDODO PRO',
    drawer: '내 서랍 · 가족 보관함 (완전 비공개) | AIDODO PRO',
    amateur: '🪪 판크 실제 명함 (성인·위인 10인은 예시·비상담) | AIDODO PRO',
    apply: '통합 신청 — 전문가 신청 · 기업 도입 · 상담 심화 | AIDODO PRO',
    guide: '서비스 안내 · 요금·상품 (상담 고객용) | AIDODO PRO'
  };"""
must(old in src, 'TITLES')
src = src.replace(old, new, 1)

old = "    var activeNav = hasTargetItem ? target : (view === 'amateur' ? 'amateur' : view);"
new = "    var activeNav = hasTargetItem ? target : (view === 'amateur' ? 'amPeople' : view);"
must(old in src, 'activeNav')
src = src.replace(old, new, 1)

old = "    ['market', 'money', 'packages', 'drawer', 'amateur', 'preview', 'who', 'guide'].forEach(function (v) {"
new = "    ['market', 'money', 'packages', 'drawer', 'amateur', 'apply', 'guide'].forEach(function (v) {"
must(old in src, 'show list')
src = src.replace(old, new, 1)

old = """    } else if (prod) {
      e.preventDefault();
      go('apply');
      var input = document.querySelector('#proForm input[name="product"][value="' + prod + '"]');
      if (input) { input.checked = true; paintChoices(); }
      setTimeout(function () {
        var t = document.getElementById('apply');
        if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 60);
      closeSide(false);
    }"""
new = """    } else if (prod) {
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
    }"""
must(old in src, 'product handler')
src = src.replace(old, new, 1)

old = """  function paintChoices() {
    var wrap = document.getElementById('productChoice');
    if (!wrap) return;
    [].slice.call(wrap.querySelectorAll('label')).forEach(function (label) {
      var input = label.querySelector('input');
      label.classList.toggle('is-picked', !!(input && input.checked));
    });
  }
  window.paintChoices = paintChoices;

  /* URL ?product=p80 로 들어오면 미리 선택 */
  try {
    var q = new URLSearchParams(location.search).get('product') || '';
    if (q) {
      var input = document.querySelector('#proForm input[name="product"][value="' + q + '"]');
      if (input) input.checked = true;
    }
  } catch (err) {}
  paintChoices();"""
new = """  function paintChoices() {
    if (window.AIDODO_APPLY_PAINT) { window.AIDODO_APPLY_PAINT(); return; }
    var wrap = document.getElementById('productChoice');
    if (!wrap) return;
    [].slice.call(wrap.querySelectorAll('label')).forEach(function (label) {
      var input = label.querySelector('input');
      label.classList.toggle('is-picked', !!(input && input.checked));
    });
  }
  window.paintChoices = paintChoices;
  paintChoices();"""
must(old in src, 'paintChoices block')
src = src.replace(old, new, 1)

# ---------- 12. 마켓 필터: 빈 분야 안내 ----------
old = "  var flagEl = document.getElementById('mktFlag');\n"
new = "  var flagEl = document.getElementById('mktFlag');\n  var catNoteEl = document.getElementById('mktCatNone');\n"
must(old in src, 'flagEl')
src = src.replace(old, new, 1)

old = """    if (emptyEl) emptyEl.hidden = shown !== 0;
  }"""
new = """    if (emptyEl) emptyEl.hidden = shown !== 0;
    /* 8. 분야 필터 — 실제 상담 가능 전문가가 없는 분야면 그 사실을 바로 보여준다 */
    if (catNoteEl) {
      var noLive = activeCat !== 'all' && liveShown === 0;
      catNoteEl.textContent = T('현재 이 분야의 실제 상담 가능 전문가는 준비 중입니다 · 작가 리노 1명 상담 가능');
      catNoteEl.hidden = !noLive;
    }
  }"""
must(old in src, 'apply emptyEl')
src = src.replace(old, new, 1)

# ---------- 13. 마켓 스크립트 tail(내 분신 미리보기) 교체 ----------
a = '\n  /* ---------- 내 분신 카드 미리보기 (3칸 + 과금 방식) ---------- */'
i = src.find(a)
must(i > 0, 'twin preview start')
j = src.find('\n})();\n</script>\n\n<script>\n/* ============ 패키지 신청서', i)
must(j > 0, 'twin preview end')
src = src[:i] + '\n' + rd('twin_script.js') + src[j + len('\n})();\n'):]
# now src at j starts with '</script>\n\n<script>\n/* ============ 패키지 신청서...' → keep </script> then replace next script below

# ---------- 14. 패키지 신청서 스크립트 → 통합 신청서 스크립트 ----------
i = src.find('<script>\n/* ============ 패키지 신청서 (접수 = 저장 + 확인 메일) ============ */')
must(i > 0, 'proForm script start')
j = src.find('</script>', i) + len('</script>')
# verify this is the block ending right before PWA script
must(src.find('/* ============ PWA: 설치 버튼 + 서비스 워커 ============ */', i) > j, 'proForm script end check')
src = src[:i] + rd('apply_script.js') + src[j:]

# ---------- 15. 옛 joinForm 스크립트 제거 ----------
i = src.find('<script>\n/* ═══════════════════════════════════════════════════════════\n   2026-12-16 · 전문가 등록 · 기업 도입 신청 (첫 화면 아래)')
must(i > 0, 'joinForm script start')
j = src.find('</script>', i) + len('</script>')
src = src[:i] + src[j:].lstrip('\n')

# ---------- 16. 마켓 스크립트의 옛 전문가 신청 블록 제거 ----------
i = src.find('\n  // ── 미리보기 → 실제 마켓 등록 신청 ────────────────')
must(i > 0, 'expert apply block start')
j = src.find('\n})();\n</script>\n<script>\n/* ============ 내 서랍', i)
must(j > 0, 'expert apply block end')
src = src[:i] + src[j:]

# ---------- 17. 성인·위인 카드 배지 + 예시 구분 (JS) ----------
old = """      '<div class="am-card-top">' +
        '<span class="am-ava is-great" aria-hidden="true">' + esc(p.emoji || '🏛️') + '</span>' +
        '<div class="am-id"><p class="am-name">' + esc(p.name) + '</p>' +
        '<p class="am-loc">' + esc(meta) + '</p></div>' +
      '</div>' +"""
new = """      '<div class="am-card-top">' +
        '<span class="am-ava is-great" aria-hidden="true">' + esc(p.emoji || '🏛️') + '</span>' +
        '<div class="am-id"><p class="am-name">' + esc(p.name) + '</p>' +
        '<p class="am-loc">' + esc(meta) + '</p></div>' +
        '<span class="am-badge is-example">' + T('예시 · 비상담') + '</span>' +
      '</div>' +"""
must(old in src, 'great card html')
src = src.replace(old, new, 1)

old = """  window.AIDODO_AMATEUR_VIEW = function () {
    setTab(tabFromHash());
  };"""
new = """  /* 판크 실제 명함(위)과 성인·위인 10인(아래 구분선 뒤 · 예시·비상담)을 함께 연다 — 상담 메뉴에는 판크 실제 명함만 */
  window.AIDODO_AMATEUR_VIEW = function () {
    if (!AM.panc.loaded) pancSearch('');
    loadGreats();
  };"""
must(old in src, 'AIDODO_AMATEUR_VIEW')
src = src.replace(old, new, 1)

# ---------- 18. showcase fill box ----------
old = '    var box = document.getElementById("preview");'
new = '    var box = document.getElementById("apply-form");'
must(old in src, 'showcase box')
src = src.replace(old, new, 1)

# ---------- 19. 내 서랍 잠금: 로그인(실제 회원) 후에만 ----------
old = "    var unlocked = isAuthed();\n"
new = "    var unlocked = member(); /* 완전 비공개 — 통합 로그인(실제 회원) 후에만 예시 데이터·입력 폼을 연다 */\n"
must(old in src, 'unlocked')
src = src.replace(old, new, 1)

old = "shelfWho.textContent = mem ? (memberName() ? TV('{name} 님 · 통합 로그인', { name: memberName() }) : T('통합 로그인')) : (demo ? T('로그인 체험 중 · 이 브라우저에만 저장') : T('비로그인 — 둘러보기만'));"
new = "shelfWho.textContent = mem ? (memberName() ? TV('{name} 님 · 통합 로그인', { name: memberName() }) : T('통합 로그인')) : T('비로그인 — 완전 비공개 · 로그인 후 열림');"
must(old in src, 'shelfWho js')
src = src.replace(old, new, 1)

# ---------- 20. 스타일 + 캐시 ----------
style = rd('style.css')
must('</head>' in src, '</head>')
src = src.replace('</head>', '<style id="menu-clean-20261217">' + style + '\n</style>\n</head>', 1)

src = src.replace('assets/i18n.js?v=20261217ladder2', 'assets/i18n.js?v=20261217menuclean1')

io.open(P, 'w', encoding='utf-8').write(src)
print('OK  %d → %d bytes' % (n0, len(src)))
