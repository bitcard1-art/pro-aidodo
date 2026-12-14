# -*- coding: utf-8 -*-
"""6차 — 최종 확정: PRO 매일 500원(500초) + 초대 500원 AIDODO 통합 크레딧(모든 프로젝트 공통) + 초과 1초 1원."""
K = [
(" — PRO 매일 500원(500초·약 8분) 기본 제공 · 친구 1명 초대 시 500원 AIDODO 통합 크레딧 적립(모든 AIDODO 프로젝트에서 공통 사용) · 초과 시 1초당 1원. 현재는 체험 기간 무료이며 정식 오픈 시 적용됩니다.",
 " — 500 free seconds (₩500, about 8 minutes) every day in PRO · ₩500 in AIDODO unified credit for each friend you invite, usable in every AIDODO project · ₩1 per second after that. Free during the trial; applied at official launch.",
 " — PROで毎日500ウォン(500秒・約8分)を基本提供・友だち1人招待ごとに500ウォンのAIDODO統合クレジット(AIDODOの全プロジェクトで共通利用)・超過分は1秒1ウォン。現在は体験期間で無料、正式オープン時に適用されます。",
 " — PRO mỗi ngày tặng 500 won (500 giây, khoảng 8 phút) · mỗi người bạn mời thêm 500 won tín dụng hợp nhất AIDODO (dùng chung cho mọi dự án AIDODO) · vượt quá 1 won/giây. Hiện miễn phí trong giai đoạn dùng thử, áp dụng khi chính thức mở.",
 " — PRO每天赠送500韩元（500秒，约8分钟）· 每邀请一位朋友赠送500韩元AIDODO统一积分（所有AIDODO项目通用）· 超出后每秒1韩元。现为体验期免费，正式上线时适用。"),
("성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다. 실존 인물 본인·유족의 대리인이 아니며 비영리 인사이트 대화입니다. PRO는 매일 500원(500초) 기본 제공, 친구 초대 1명당 500원 AIDODO 통합 크레딧(모든 AIDODO 프로젝트 공통), 초과 시 1초당 1원입니다.",
 "The ten sages and greats are AI historical personas rebuilt from public records. They are not the person, nor representatives of their families, and this is a non-commercial insight conversation. PRO gives 500 free seconds (₩500) a day, ₩500 AIDODO unified credit per friend invited (shared across all AIDODO projects), and ₩1 per second beyond that.",
 "聖人・偉人10人は公開記録から再構成したAI歴史ペルソナです。本人でも遺族の代理人でもなく、非営利の洞察対話です。PROは毎日500ウォン(500秒)の基本提供、友だち1人招待ごとに500ウォンのAIDODO統合クレジット(全プロジェクト共通)、超過分は1秒1ウォンです。",
 "Mười thánh nhân · vĩ nhân là nhân vật lịch sử AI dựng lại từ ghi chép công khai. Không phải bản thân họ, không đại diện gia đình, và là đàm đạo phi lợi nhuận. PRO tặng 500 giây (500 won) mỗi ngày, 500 won tín dụng hợp nhất AIDODO cho mỗi người bạn mời (dùng chung mọi dự án AIDODO), vượt quá 1 won/giây.",
 "十位圣人与伟人是依据公开记录重建的AI历史人格。不是本人，也不代表家属，属非营利思考交流。PRO每天赠送500秒（500韩元），每邀请一位朋友500韩元AIDODO统一积分（所有项目通用），超出后每秒1韩元。"),
("과금·정산은 쌍방 로그인에서만. PRO(성인·위인·가족·반려동물) 대화는 매일 500원(500초)까지 기본 제공되고, 초과분은 1초당 1원입니다. 친구 초대 1명당 500원은 AIDODO 통합 크레딧으로 쌓여 PRO·쇼케이스·KAMF·GEO 등 모든 AIDODO 프로젝트에서 함께 쓸 수 있습니다. 실제 사람과의 상담은 초당 1원·분당 60원 또는 100원대 소액이 차감되어 분신 주인 계정에 정산으로 기록됩니다. 현재는 체험 기간으로 무료이며, 금액은 실제 상담이 끝난 건부터 발생합니다.",
 "Billing and settlement happen only when both sides are signed in. PRO conversations (sages and greats, family, pets) include 500 free seconds (₩500) a day; beyond that ₩1 per second. Each friend you invite adds ₩500 in AIDODO unified credit, usable across PRO, Showcase, KAMF, GEO and every AIDODO project. Talks with a real person are charged at ₩1/second, ₩60/minute or small ₩100-level amounts and settle to the twin owner's account. Free during the trial; charges arise only for cases actually completed.",
 "課金・精算は双方のログイン時のみ。PRO(聖人・偉人・家族・ペット)の対話は毎日500ウォン(500秒)まで基本提供され、超過分は1秒1ウォンです。友だち1人招待ごとに500ウォンがAIDODO統合クレジットとして貯まり、PRO・ショーケース・KAMF・GEOなど全AIDODOプロジェクトで使えます。実在の人との相談は1秒1ウォン・1分60ウォンまたは100ウォン台の少額が差し引かれ、分身の持ち主の口座に精算として記録されます。現在は体験期間で無料、金額は実際の相談が終わった件から発生します。",
 "Tính phí và quyết toán chỉ khi cả hai bên đã đăng nhập. Hội thoại PRO (thánh nhân · vĩ nhân, gia đình, thú cưng) được tặng 500 giây (500 won) mỗi ngày; vượt quá 1 won/giây. Mỗi người bạn mời thêm 500 won tín dụng hợp nhất AIDODO, dùng được ở PRO, Showcase, KAMF, GEO và mọi dự án AIDODO. Tư vấn với người thật tính 1 won/giây, 60 won/phút hoặc khoản nhỏ 100 won, quyết toán vào tài khoản chủ bản sao. Hiện miễn phí trong giai đoạn dùng thử; tiền chỉ phát sinh với ca đã hoàn tất.",
 "计费与结算仅在双方登录时进行。PRO（圣人·伟人、家人、宠物）对话每天赠送500韩元（500秒），超出后每秒1韩元。每邀请一位朋友即累积500韩元AIDODO统一积分，可在PRO、展示厅、KAMF、GEO等所有AIDODO项目使用。与真人的咨询按每秒1韩元、每分钟60韩元或100韩元级小额扣除，并结算到分身主人账户。现为体验期免费，金额只对实际完成的咨询产生。"),
]

import json, re, os
base = "/workspace/work/pro-aidodo/assets/lang"
idx = {"en": 1, "ja": 2, "vi": 3, "zh": 4}
for lang, i in idx.items():
    path = os.path.join(base, f"{lang}.js")
    src = open(path, encoding="utf-8").read()
    add = []
    for row in K:
        ko, val = row[0], row[i]
        for k in {ko, ko.strip()}:
            key = json.dumps(k, ensure_ascii=False)
            if re.search(r'^\s*' + re.escape(key) + r'\s*:', src, re.M):
                continue
            line = f"  {key}: {json.dumps(val, ensure_ascii=False)},"
            if line not in add:
                add.append(line)
    if not add:
        print(lang, "no new")
        continue
    cut = src.rstrip()
    assert cut.endswith("};"), path
    cut = cut[:-2].rstrip()
    open(path, "w", encoding="utf-8").write(cut + "\n  /* 2026-12-14 6차 · 최종 요금(500초+초대 크레딧) */\n" + "\n".join(add) + "\n};\n")
    print(lang, "added", len(add))
