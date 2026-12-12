# 배포·검증 기록 — pro.aidodo.kr

## 2026-12-12 — 로그인 폼 자동 채움 + 위젯 v2

- `f_name`·`f_email`·`f_company` 프리필(이름·이메일=세션, 회사명=내 세금계산서 정보 `/v1/account/tax-profile`). 신청서는 기존대로 `POST api.aidodo.kr/api/rfq`(`site:'pro'`, credentials).
- 공통 위젯 `?v=20261212w2`, "내 공간" = `?tab=inquiries`, `privacy.html` 개정. 검증: 3칸 프리필, 1440·390 콘솔 에러 0·가로 넘침 0.
