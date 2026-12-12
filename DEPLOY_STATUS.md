# 배포·검증 기록 — pro.aidodo.kr

## 2026-12-12 — 로그인 폼 자동 채움 + 위젯 v2

- `f_name`·`f_email`·`f_company` 프리필(이름·이메일=세션, 회사명=내 세금계산서 정보 `/v1/account/tax-profile`). 신청서는 기존대로 `POST api.aidodo.kr/api/rfq`(`site:'pro'`, credentials).
- 공통 위젯 `?v=20261212w2`, "내 공간" = `?tab=inquiries`, `privacy.html` 개정. 검증: 3칸 프리필, 1440·390 콘솔 에러 0·가로 넘침 0.

## 2026-12-13 — 실제 전문가 마켓 · AI 분신 상담 연동

- 마켓 카드: `GET /v1/pro/experts` 승인 전문가를 실시간으로 합류(`data-live`). 로드 후 "실제 게시 N명" 표기.
- 전문가 카드 **[AI 분신 상담하기]** → 실제 상담 드로어(경과 시간·예상 단위·금액, 메시지 송수신, **[상담 종료 및 정산 기록]**).
  - 로그인 회원은 `billable`(종료 시 `billing_events` 자동 기록), 게스트는 `demo`(체험·과금 없음).
- 미리보기 폼: **카드에 표시할 이름** + **동의 체크** + **[이 내용으로 실제 마켓에 등록 신청]** → `POST /v1/pro/experts/apply`(로그인 필요, member_id=정산 수취인).
- API 기준: `https://api.aidodo.kr` (`window.AIDODO_PRO_API`로 바꿀 수 있음).
