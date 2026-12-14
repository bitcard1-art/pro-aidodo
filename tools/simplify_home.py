# -*- coding: utf-8 -*-
"""PRO 첫 화면 극단 단순화 + 단일 집중 뷰 구조 변환."""
import io, re, sys

SRC = "/workspace/work/pro-aidodo/index.html"
OUT = "/workspace/work/pro-aidodo/index.html"

raw = io.open(SRC, encoding="utf-8").read()
L = raw.split("\n")


def seg(a, b):
    """1-based inclusive line range."""
    return "\n".join(L[a - 1:b])


# ---------------------------------------------------------------- 원본 블록
sc_in      = seg(1226, 1239)          # 쇼케이스에서 이어온 안내
mh_panc    = seg(1268, 1268)          # 판크 연결 안내 문단
preview    = seg(1536, 1639)          # 내 분신 올리기 섹션
who        = seg(1641, 1701)          # 입점 자격 섹션
login_rule = seg(1306, 1313)
mkt_notice = seg(1360, 1365)
flow_strip = seg(1367, 1379)
mkt_honest = seg(1532, 1532)
am_fly_old = seg(1745, 1753)
am_tier    = seg(1755, 1778)
am_tier_note = seg(1779, 1779)
am_price   = seg(1812, 1812)
shelf_note = seg(1882, 1882)
mh_global  = re.search(r'        <p class="mh-global">.*?\n        </p>', seg(1641, 1701), re.S).group(0)
eco        = seg(2567, 2584)

assert mh_panc.strip().startswith('<p class="mh-panc">'), mh_panc[:60]
assert preview.strip().startswith('<section class="section section--soft" id="preview">')
assert who.strip().startswith('<section class="section" id="who">')
assert login_rule.strip().startswith('<div class="login-rule"')
assert flow_strip.strip().startswith('<div class="flow-strip"')
assert mkt_honest.strip().startswith('<p class="mkt-honest">')
assert am_tier.strip().startswith('<div class="am-tier"')
assert am_price.strip().startswith('<p class="am-price">')
assert shelf_note.strip().startswith('<p class="shelf-note">')
assert eco.strip().startswith('<nav class="eco"')
assert mh_global.strip().startswith('<p class="mh-global">'), mh_global[:60]
assert mh_global.strip().endswith('</p>'), mh_global[-40:]

# ---------------------------------------------------------------- 카드 데이터
CARDS = [
    dict(slug="lino", live=True, cat="ax", ava="L",
         name="작가 리노 Lino 이영도 AX 경영진단 진단서",
         tags="AX 경영진단 컨설팅 진단서 4쪽 병목 개선 순서",
         title="작가 리노(Lino) · 이영도",
         role="AX 경영진단 · 케이알시스 창업자·의장",
         rate="건당 $149",
         cta='<a class="btn btn-primary btn-sm" href="https://panc.krsys.net/c/cmxb4crzj011d8pn7jvjchriw" target="_blank" rel="noopener">대화하기</a>'),
    dict(slug="tax", live=False, cat="tax", ava="세",
         name="세무 지방세 종합소득세 점검표",
         tags="세무 지방세 종합소득세 신고 점검표 고지서 매출",
         title="세무·지방세 전문가",
         role="지방세 · 종합소득세 1차 정리",
         rate="10분 3,000원",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="tax">대화하기</button>'),
    dict(slug="trade", live=False, cat="trade", ava="무",
         name="K-뷰티 무역 수출 서류 인증",
         tags="K-뷰티 무역 수출 서류 인증 MoCRA CPNP CoA CFS",
         title="K-뷰티·무역 전문가",
         role="수출 서류 · 인증 경로 1차 진단",
         rate="10분 $3",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="trade">대화하기</button>'),
    dict(slug="legal", live=False, cat="legal", ava="법",
         name="법무 특허 선행기술 명세서",
         tags="법무 특허 선행기술 명세서 출원 아이디어",
         title="법무·특허 전문가",
         role="출원 전 선행기술 · 명세서 1차 점검",
         rate="9만 원~",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="legal">대화하기</button>'),
    dict(slug="labor", live=False, cat="labor", ava="노",
         name="노무 인사 근로계약 4대보험 급여 점검",
         tags="노무 인사 근로계약 4대보험 급여 급여대장",
         title="노무·인사 전문가",
         role="근로계약 · 4대보험 · 급여 1차 점검",
         rate="10분 4,000원",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="labor">대화하기</button>'),
    dict(slug="it", live=False, cat="it", ava="IT",
         name="IT 아키텍처 시스템 연동 리스크",
         tags="IT 아키텍처 시스템 연동 리스크 개발 보안",
         title="IT·아키텍처 전문가",
         role="시스템 구조 · 연동 리스크 1차 진단",
         rate="10분 8,000원",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="it">대화하기</button>'),
    dict(slug="sns", live=False, cat="sns", ava="S",
         name="마케팅 SNS 매장 홍보물",
         tags="마케팅 SNS 매장 홍보물 게시물 홍보",
         title="마케팅·SNS 전문가",
         role="매장 SNS · 홍보물 1차 진단",
         rate="2만 원~",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="sns">대화하기</button>'),
    dict(slug="creative", live=False, cat="creative", ava="디",
         name="디자인 로고 영상 번역 크리에이티브 프리랜서",
         tags="디자인 로고 영상 번역 썸네일 프리랜서",
         title="크리에이티브 프리랜서",
         role="디자인 · 영상 · 번역 1차 조율",
         rate="12만 원~",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="creative">대화하기</button>'),
    dict(slug="paper", live=False, cat="field", ava="시",
         name="도배 장판 타일 인테리어 시공 평수 견적 현장",
         tags="도배 장판 타일 인테리어 시공 평수 견적 현장",
         title="도배·장판·타일 기술자",
         role="24평 기준 · 평수·자재·일정 먼저 조율",
         rate="3만 원~",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="field">대화하기</button>'),
    dict(slug="demo", live=False, cat="field", ava="철",
         name="철거 폐기물 반출 설비 수리 누수 청소 소규모",
         tags="철거 폐기물 반출 설비 수리 누수 수전 청소",
         title="철거·폐기·설비 수리",
         role="소규모 철거 · 폐기물 반출 · 누수·수전 수리",
         rate="5만 원~",
         cta='<button class="btn btn-primary btn-sm" type="button" data-demo="field">대화하기</button>'),
]


def card_html(c):
    live = " is-live" if c["live"] else ""
    slug = (' data-static-slug="%s"' % c["slug"]) if c["live"] else ""
    tag = ('<span class="mc-tag is-live">상담 가능</span>' if c["live"]
           else '<span class="mc-tag is-example">예시</span>')
    return (
        '          <article class="mkt-card%s"%s data-cat="%s" data-name="%s" data-tags="%s" data-rate="%s">\n'
        '            <div class="mc-top">\n'
        '              <span class="mc-ava">%s</span>\n'
        '              <h3>%s</h3>\n'
        '              %s\n'
        '            </div>\n'
        '            <p class="mc-role">%s</p>\n'
        '            <div class="mc-bot">\n'
        '              <span class="mc-rate">%s</span>\n'
        '              %s\n'
        '            </div>\n'
        '          </article>'
    ) % (live, slug, c["cat"], c["name"], c["tags"], c["rate"],
         c["ava"], c["title"], tag, c["role"], c["rate"], c["cta"])


TABS = [("all", "전체"), ("ax", "AX·경영 컨설팅"), ("tax", "세무·회계"),
        ("trade", "무역·수출"), ("legal", "법무·특허"), ("labor", "노무·인사"),
        ("it", "IT·개발·보안"), ("sns", "마케팅·SNS"), ("creative", "디자인·번역"),
        ("field", "시공·현장")]
chips = "\n".join(
    '          <button class="cat-tab" type="button" data-cat="%s" data-track="work" aria-pressed="%s"><span>%s</span></button>'
    % (k, "true" if k == "all" else "false", label) for k, label in TABS)

CARD_HTML = "\n\n".join(card_html(c) for c in CARDS)

# ---------------------------------------------------------------- 1. 첫 화면
market = u"""  <!-- ==================== 뷰 1 · AI 전문가 (첫 화면) ==================== -->
  <section class="view" id="view-market" data-view="market">

    <section class="mkt-hero">
      <div class="container">
        <h1>AI 전문가 바로 연결</h1>
        <form class="mkt-search" id="mktSearchForm" role="search">
          <div class="ms-field">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg>
            <input id="mktSearch" type="search" placeholder="무엇을 도와드릴까요? 예: 지방세 점검" autocomplete="off" aria-label="전문가 검색">
          </div>
          <button class="btn btn-primary" type="submit">검색</button>
        </form>
        <div class="hm-chips cat-tabs" role="group" aria-label="분신 분야">
%(chips)s
        </div>
      </div>
    </section>

    <section class="mkt-section" id="market">
      <div class="container">
        <div class="mkt-res">
          <h2>AI 분신 <span id="mktCount">10</span>명</h2>
          <p id="mktQueryNote">분야를 고르거나 검색해 보세요.</p>
          <p class="mkt-flag" id="mktFlag" hidden></p>
        </div>

        <div class="mkt-grid" id="mktGrid">
%(cards)s
        </div>

        <p class="mkt-empty" id="mktEmpty" hidden><b>검색 결과가 없습니다.</b>다른 말로 찾거나 분야를 바꿔 보세요. <button type="button" id="mktReset">전체 보기</button></p>

        <p class="mkt-ask"><button type="button" class="mkt-ask-btn" data-cs-ask="이용법·요금·판크 연결을 알려주세요">이용법·요금·판크 연결이 궁금하면 AI 상담원에게 물어보세요</button></p>
      </div>
    </section>
  </section>
""" % {"chips": chips, "cards": CARD_HTML}

# ---------------------------------------------------------------- 2. 내 분신 올리기 (뷰로 분리)
preview_view = u"""  <!-- ==================== 뷰 · 내 분신 올리기 (☰) ==================== -->
  <section class="view" id="view-preview" data-view="preview" hidden>

%(scin)s

%(preview)s

  </section>
""" % {"scin": sc_in, "preview": preview}

# ---------------------------------------------------------------- 3. 입점 자격 (뷰로 분리)
who_clean = who
# hero-moved 블록(중복 설명) 제거
who_clean = re.sub(r'\n      <div class="container hero-moved">.*?\n      </div>\n', "\n", who_clean, flags=re.S)
assert "hero-moved" not in who_clean, "hero-moved 제거 실패"

who_view = u"""  <!-- ==================== 뷰 · 입점 자격 (☰) ==================== -->
  <section class="view" id="view-who" data-view="who" hidden>

%(who)s

  </section>
""" % {"who": who_clean}

# ---------------------------------------------------------------- 4. 서비스 안내 (뷰 신설)
honest_p = mkt_honest.replace('class="mkt-honest"', 'class="gd-note"')
panc_p = mh_panc.replace('class="mh-panc"', 'class="gd-note gd-note--panc"')

guide = u"""  <!-- ==================== 뷰 · 서비스 안내 · 요금·크레딧 (☰) ==================== -->
  <section class="view" id="view-guide" data-view="guide" hidden>

    <div class="guide-head">
      <div class="container">
        <p class="gh-k">서비스 안내</p>
        <h1>서비스 안내 · 요금·크레딧</h1>
        <p class="gh-lead">궁금한 것만 골라 보세요. 더 궁금하면 오른쪽 아래 <b>AI 상담</b>을 눌러 바로 물어보실 수 있습니다.</p>
      </div>
    </div>

    <div class="guide-body">
      <div class="container">

        <section class="gd-block" id="gd-fee">
          <h2>요금 · 500원 크레딧</h2>
%(am_price)s
%(shelf_note)s
        </section>

        <section class="gd-block" id="gd-panc">
          <h2>판크 연결</h2>
%(panc_p)s
%(am_tier)s
%(am_tier_note)s
        </section>

        <section class="gd-block" id="gd-flow">
          <h2>상담·정산 흐름</h2>
%(flow_strip)s
%(login_rule)s
        </section>

        <section class="gd-block" id="gd-note">
          <h2>꼭 알아 두실 점</h2>
%(honest_p)s
%(mh_global)s
        </section>

        <section class="gd-block gd-ask">
          <h2>AI 상담원</h2>
          <p class="gd-ask-lead">이용법·요금·크레딧·판크 연결을 바로 물어보세요. 사람 상담이 필요하면 접수해 드립니다.</p>
          <button class="btn btn-primary" type="button" data-cs-ask="이용법·요금·크레딧·판크 연결을 알려주세요">AI 상담원에게 묻기</button>
        </section>

%(eco)s

      </div>
    </div>
  </section>
""" % {"am_price": am_price, "shelf_note": shelf_note, "panc_p": panc_p,
       "am_tier": am_tier, "am_tier_note": am_tier_note, "flow_strip": flow_strip,
       "login_rule": login_rule, "honest_p": honest_p, "mh_global": mh_global,
       "eco": eco}

# ---------------------------------------------------------------- 5. 아마추어·서랍 정리 (rest 안에서)
rest = L[1714:]

# am-lead(1722), am-fly(1745~1753), am-tier(1755~1779), am-price(1812), am-mini(1817)
drop_abs = set()
for a, b in [(1722, 1722), (1745, 1753), (1755, 1779), (1812, 1812), (1817, 1817),
             (1830, 1830), (1882, 1882)]:
    for n in range(a, b + 1):
        drop_abs.add(n)

# 아마추어 판크 패널: am-fly 대신 짧은 CTA 한 줄
rest_out = []
for idx, line in enumerate(rest):
    absno = idx + 1715
    if absno in drop_abs:
        if absno == 1745:
            rest_out.append('        <div class="am-cta-row">')
            rest_out.append('          <a class="btn btn-primary btn-sm" href="https://panc.krsys.net/" target="_blank" rel="noopener">🪪 판크에 내 명함 등록하고 PRO 연결하기 →</a>')
            rest_out.append('        </div>')
        continue
    rest_out.append(line)
rest = rest_out

head = L[:1222]

new = "\n".join(head + [market, "", preview_view, who_view, guide] + rest)

# ---------------------------------------------------------------- 6. 메뉴(☰) 재구성
old_nav_start = new.index('  <nav class="side-nav" aria-label="주요 메뉴">')
old_nav_end = new.index('  </nav>\n  <div class="sd-foot">', old_nav_start) + len('  </nav>')
new_nav = u"""  <nav class="side-nav" aria-label="주요 메뉴">
    <p class="sd-group">내 공간</p>
    <a class="side-link" href="#drawer" data-nav="drawer">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="4" width="17" height="16" rx="2.2"/><path d="M3.5 9.5h17"/><path d="M9.5 9.5V20"/><path d="M13 13.5h4"/><path d="M13 16.5h2.5"/></svg></span>
      <span class="sl-body"><span class="sl-t">내 서랍 · 가족 보관함</span><span class="sl-d">가족 분신 · 최근 대화 · 적립</span></span>
    </a>
    <a class="side-link" href="https://cloud.aidodo.kr/account/" target="_blank" rel="noopener">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="8.2" r="3.4"/><path d="M5 20c0-3.5 3.1-5.6 7-5.6s7 2.1 7 5.6"/></svg></span>
      <span class="sl-body"><span class="sl-t">내 프로필 · 통합 계정</span><span class="sl-d">지갑 · 정산 · 접수 내역</span></span>
    </a>

    <p class="sd-group">찾기 · 대화</p>
    <a class="side-link" href="#market" data-nav="market" aria-current="page">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.6"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.6"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.6"/></svg></span>
      <span class="sl-body"><span class="sl-t">AI 전문가 찾기</span><span class="sl-d">검색 · 대화</span></span>
    </a>
    <a class="side-link" href="#amGreat" data-nav="amGreat">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9.5 12 4l9 5.5"/><path d="M4.5 9.5V19"/><path d="M9.5 9.5V19"/><path d="M14.5 9.5V19"/><path d="M19.5 9.5V19"/><path d="M3 19h18"/></svg></span>
      <span class="sl-body"><span class="sl-t">🏛️ 성인 · 위인 10인</span><span class="sl-d">공자·세종대왕·아인슈타인과 대화</span></span>
    </a>
    <a class="side-link" href="#amPeople" data-nav="amPeople">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2.2"/><circle cx="8.5" cy="10.2" r="1.8"/><path d="M6 15.6c.5-1.2 1.5-1.8 2.5-1.8s2 .6 2.5 1.8"/><path d="M14 9.6h4"/><path d="M14 13h3"/></svg></span>
      <span class="sl-body"><span class="sl-t">🪪 판크 실제 명함</span><span class="sl-d">실제 사람 · 명함으로 찾기</span></span>
    </a>

    <p class="sd-group">내 분신</p>
    <a class="side-link" href="#preview" data-nav="preview">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2.4"/><path d="M7.5 9.5h9"/><path d="M7.5 14.5h5"/><path d="M17 14.5h.01"/></svg></span>
      <span class="sl-body"><span class="sl-t">내 분신 올리기</span><span class="sl-d">노하우 한 줄로 카드 미리보기</span></span>
    </a>
    <a class="side-link" href="#who" data-nav="who">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.4"/><circle cx="9" cy="10.8" r="2"/><path d="M6 16.2c.5-1.4 1.7-2 3-2s2.5.6 3 2"/><path d="M15.5 10h2.8"/><path d="M15.5 13.6h2.2"/></svg></span>
      <span class="sl-body"><span class="sl-t">입점 자격</span><span class="sl-d">개인·사업자·면허 배지</span></span>
    </a>

    <p class="sd-group">안내 · 상품</p>
    <a class="side-link" href="#guide" data-nav="guide">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5A2 2 0 0 1 6 3.5h13v17H6a2 2 0 0 1-2-2z"/><path d="M8 3.5v17"/><path d="M11.5 8.5h4.5"/><path d="M11.5 12h3"/></svg></span>
      <span class="sl-body"><span class="sl-t">서비스 안내 · 요금·크레딧</span><span class="sl-d">500원 크레딧 · 판크 연결 · 등급·정산</span></span>
    </a>
    <a class="side-link" href="#money" data-nav="money">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V9"/><path d="M10 19V5"/><path d="M16 19v-7"/><path d="M21 19H3"/></svg></span>
      <span class="sl-body"><span class="sl-t">어떻게 돈이 되나?</span><span class="sl-d">초당 1원 적립·정산 구조</span></span>
    </a>
    <a class="side-link" href="#packages" data-nav="packages">
      <span class="sl-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 7.5 12 3 3.5 7.5v9L12 21l8.5-4.5z"/><path d="M3.5 7.5 12 12l8.5-4.5"/><path d="M12 12v9"/></svg></span>
      <span class="sl-body"><span class="sl-t">리노 패키지 신청</span><span class="sl-d">40·80·150만 원</span></span>
    </a>

    <p class="sd-group">도움</p>
    <button class="side-link" type="button" data-cs-ask="이용법·요금·크레딧·판크 연결을 알려주세요">
      <span class="sl-ico" aria-hidden="true">💬</span>
      <span class="sl-body"><span class="sl-t">AI 상담원에게 묻기</span><span class="sl-d">이용법 · 요금 · 크레딧 · 판크 연결</span></span>
    </button>
  </nav>"""
new = new[:old_nav_start] + new_nav + new[old_nav_end:]

# ---------------------------------------------------------------- 7. 푸터 슬림화
f_start = new.index('<footer class="site">')
f_end = new.index('</footer>') + len('</footer>')
old_footer = new[f_start:f_end]
biz = old_footer[old_footer.index('<div class="biz"'):old_footer.index('</div>', old_footer.index('biz-links')) + len('</div>')]
new_footer = u"""<footer class="site">
  <div class="container foot-slim">
    <p class="foot-brand">AIDODO PRO</p>
    <nav class="foot-links" aria-label="바로가기">
      <a href="#market" data-nav="market">AI 전문가</a>
      <a href="#preview" data-nav="preview">내 분신 올리기</a>
      <a href="#who" data-nav="who">입점 자격</a>
      <a href="#guide" data-nav="guide">서비스 안내</a>
      <a href="/terms.html">이용약관</a>
      <a href="/privacy.html">개인정보처리방침</a>
      <a href="mailto:ydlee@krsys.net">문의</a>
      <a href="#" id="footInstall">앱 설치</a>
    </nav>
    <p class="foot-legal">© 2026 AIDODO · 이영도(작가 리노). 이 사이트의 상담·진단서 작성·특강은 AI(리노)가 진행합니다. 진단은 경영과 업무 방식만 다루고 법률·세무 판단은 하지 않습니다.</p>
    """ + biz + u"""
  </div>
</footer>"""
new = new[:f_start] + new_footer + new[f_end:]

# ---------------------------------------------------------------- 8. 라우터 · 뷰 목록
new = new.replace(
    """  var VIEW_OF = {
    market: 'market', money: 'money', packages: 'packages', drawer: 'drawer', amateur: 'amateur',
    /* 뷰 안의 섹션 해시 → 뷰 */
    experts: 'market', preview: 'market', who: 'market', join: 'money',""",
    """  var VIEW_OF = {
    market: 'market', money: 'money', packages: 'packages', drawer: 'drawer', amateur: 'amateur',
    preview: 'preview', who: 'who', guide: 'guide',
    /* 뷰 안의 섹션 해시 → 뷰 */
    experts: 'market', join: 'money',""")
new = new.replace(
    """    amateur: '🏛️ 성인 · 위인 10인 · 판크 실제 명함 | AIDODO PRO'
  };""",
    """    amateur: '🏛️ 성인 · 위인 10인 · 판크 실제 명함 | AIDODO PRO',
    preview: '내 분신 올리기 · 카드 미리보기 | AIDODO PRO',
    who: '입점 자격 · 개인·사업자·면허 | AIDODO PRO',
    guide: '서비스 안내 · 요금·크레딧 | AIDODO PRO'
  };""")
new = new.replace(
    "    ['market', 'money', 'packages', 'drawer', 'amateur'].forEach(function (v) {",
    "    ['market', 'money', 'packages', 'drawer', 'amateur', 'preview', 'who', 'guide'].forEach(function (v) {")

# ---------------------------------------------------------------- 9. 동적 카드(API) 단순화
old_card = new[new.index("  function cardHTML(e) {"):new.index("  fetch(API + \"/v1/pro/experts\"")]
new_card = u"""  function cardHTML(e) {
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

"""
new = new.replace(old_card, new_card)

# ---------------------------------------------------------------- 10. AI 상담 연결 스크립트
cs_js = u"""
<script>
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
</script>
"""
new = new.replace('<!-- AIDODO AI 고객센터', cs_js + '<!-- AIDODO AI 고객센터')

io.open(OUT, "w", encoding="utf-8").write(new)
print("ok", len(raw), "->", len(new))
