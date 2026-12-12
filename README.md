# pro-aidodo — pro.aidodo.kr

「PANC AI 분신 마켓」 마켓 퍼스트 사이트입니다. 첫 화면은 숨고·크몽형 마켓(검색 + 분야 아이콘 탭 + AI 분신 카드 그리드)이고, 카드마다 상담 과금 방식(초 단위 10초당 / 시간 단위 10분당 / 건당)과 검증 배지가 붙습니다. 전문가가 노하우를 올리면 사람 고객 또는 AI 비서와 PANC 분신이 사전 조율하고, 전문가는 최종 확정만 합니다. 40·80·150만 원 리노 패키지 신청서·조건·FAQ는 사이드 메뉴(☰) 뒤에 있습니다. 폰 홈 화면 앱(PWA)으로 설치할 수 있습니다.

- 라이브: https://pro.aidodo.kr/
- 다국어: KO · EN · VI · JA · ZH 5개국어 자체 전환(엔진 `assets/i18n.js` + 언어별 사전 `assets/lang/{en,ja,vi,zh}.js`, 한국어 원문 = 사전 키). 필요한 언어 사전만 그때 받아옵니다(한국어는 추가 요청 0). `?lang=en|vi|ja|zh`, `localStorage('aidodo.lang')`, 브라우저 언어 순으로 결정하고, 헤더 토글로 즉시 바꿉니다. 모바일(≤700px)은 컴팩트 선택기로 바뀝니다.
- 배포: GitHub Pages (branch `main`, root `/`), 커스텀 도메인 `pro.aidodo.kr`, HTTPS 강제
- 구성: `index.html`, `assets/`(site.css·i18n.js·lang/·견본 PDF·OG 이미지·icons/), `video/`(2분 37초 맛보기), `manifest.webmanifest`, `sw.js`, `CNAME`, `robots.txt`, `sitemap.xml`, `llms.txt`
- 화면: `#market`(AI 분신 마켓, 기본) · `#money`(어떻게 돈이 되나?) · `#packages`(리노 패키지 신청) — 상단 헤더는 ☰·브랜드·언어만 두고, AI 분신 마켓 · 내 분신 올리기(`#preview`) · 어떻게 돈이 되나? · 리노 패키지 신청 · 앱 설치(홈 화면에 추가)는 ☰ 사이드 드로어 안에 있습니다(데스크톱·모바일 공통).
- 문의: bitcard1@gmail.com · KRSYS Inc. / 이영도(Lino)
