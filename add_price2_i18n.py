# -*- coding: utf-8 -*-
"""5차 — 성인·위인/가족/반려동물 요금(매일 500초 + 초대 500원 AIDODO 통합 크레딧 + 1초 1원) 5개국어."""
K = [
("💛 대화 요금", "💛 Talk pricing", "💛 対話の料金", "💛 Giá trò chuyện", "💛 对话价格"),
(" — 매일 500원(500초·약 8분) 기본 제공 · 친구 1명 초대마다 500원(500초) AIDODO 통합 크레딧 추가 · 초과 시 1초당 1원. 현재는 체험 기간 무료이며 정식 오픈 시 적용됩니다.",
 " — 500 free seconds (₩500, about 8 minutes) every day · another 500 seconds (₩500) in AIDODO unified credit for each friend you invite · ₩1 per second after that. Free during the trial; applied at official launch.",
 " — 毎日500ウォン(500秒・約8分)を基本提供・友だち1人招待ごとに500ウォン(500秒)のAIDODO統合クレジットを追加・超過分は1秒1ウォン。現在は体験期間で無料、正式オープン時に適用されます。",
 " — mỗi ngày tặng 500 won (500 giây, khoảng 8 phút) · mỗi người bạn mời thêm 500 won (500 giây) tín dụng hợp nhất AIDODO · vượt quá tính 1 won/giây. Hiện miễn phí trong giai đoạn dùng thử, áp dụng khi chính thức mở.",
 " — 每天赠送500韩元（500秒，约8分钟）· 每邀请一位朋友再加500韩元（500秒）AIDODO统一积分 · 超出后每秒1韩元。现为体验期免费，正式上线时适用。"),
("내 가족 보관함 · 비공개 · 매일 500초 기본 · 이후 1초 1원",
 "My family vault · private · 500 free seconds daily · ₩1/second after",
 "マイ家族保管庫・非公開・毎日500秒の基本枠・以降1秒1ウォン",
 "Kho riêng gia đình · riêng tư · 500 giây miễn phí mỗi ngày · sau đó 1 won/giây",
 "我的家人保管库 · 私密 · 每天500秒基础额度 · 之后每秒1韩元"),
("매일 500초 기본 제공 · 이후 1초 1원",
 "500 free seconds daily · then ₩1/second",
 "毎日500秒の基本枠・以降1秒1ウォン",
 "500 giây miễn phí mỗi ngày · sau đó 1 won/giây",
 "每天500秒基础额度 · 之后每秒1韩元"),
("{rel} · 내 서랍(비공개) · AI 모델 · 매일 500초 기본",
 "{rel} · My Drawer (private) · AI model · 500 free seconds daily",
 "{rel} · マイ引き出し(非公開) · AIモデル · 毎日500秒の基本枠",
 "{rel} · Ngăn của tôi (riêng tư) · mô hình AI · 500 giây miễn phí mỗi ngày",
 "{rel} · 我的抽屉（私密）· AI模型 · 每天500秒基础额度"),
("{rel} · 내 가족 보관함 · 비공개 · 매일 500초 기본",
 "{rel} · My family vault · private · 500 free seconds daily",
 "{rel} · マイ家族保管庫・非公開・毎日500秒の基本枠",
 "{rel} · Kho riêng gia đình · riêng tư · 500 giây miễn phí mỗi ngày",
 "{rel} · 我的家人保管库 · 私密 · 每天500秒基础额度"),
("과금·정산은 쌍방 로그인에서만. 가족·반려동물·성인·위인 대화는 매일 500원(500초)까지 기본 제공되고, 초과분은 1초당 1원입니다. 친구 초대 1명당 500원은 AIDODO 통합 크레딧으로 쌓여 PRO·쇼케이스 등 AIDODO 플랫폼 전체에서 함께 쓸 수 있습니다. 실제 사람과의 상담은 초당 1원·분당 60원 또는 100원대 소액이 차감되어 분신 주인 계정에 정산으로 기록됩니다. 현재는 체험 기간으로 무료이며, 금액은 실제 상담이 끝난 건부터 발생합니다.",
 "Billing and settlement happen only when both sides are signed in. Family, pet, sage and great conversations include 500 free seconds (₩500) a day; beyond that ₩1 per second. Each friend you invite adds ₩500 in AIDODO unified credit, usable across the whole AIDODO platform including PRO and Showcase. Talks with a real person are charged at ₩1/second, ₩60/minute or small ₩100-level amounts, and settle to the twin owner's account. Free during the trial; charges arise only for cases actually completed.",
 "課金・精算は双方のログイン時のみ。家族・ペット・聖人・偉人の対話は毎日500ウォン(500秒)まで基本提供され、超過分は1秒1ウォンです。友だち1人招待ごとに500ウォンがAIDODO統合クレジットとして貯まり、PRO・ショーケースなどAIDODOプラットフォーム全体で使えます。実在の人との相談は1秒1ウォン・1分60ウォンまたは100ウォン台の少額が差し引かれ、分身の持ち主の口座に精算として記録されます。現在は体験期間で無料、金額は実際の相談が終わった件から発生します。",
 "Tính phí và quyết toán chỉ khi cả hai bên đã đăng nhập. Hội thoại gia đình, thú cưng, thánh nhân · vĩ nhân được tặng 500 giây (500 won) mỗi ngày; vượt quá tính 1 won/giây. Mỗi người bạn mời thêm 500 won tín dụng hợp nhất AIDODO, dùng được trên toàn nền tảng AIDODO gồm PRO và Showcase. Tư vấn với người thật tính 1 won/giây, 60 won/phút hoặc khoản nhỏ 100 won, quyết toán vào tài khoản chủ bản sao. Hiện miễn phí trong giai đoạn dùng thử; tiền chỉ phát sinh với ca đã hoàn tất.",
 "计费与结算仅在双方登录时进行。家人、宠物、圣人·伟人的对话每天赠送500韩元（500秒），超出后每秒1韩元。每邀请一位朋友即累积500韩元AIDODO统一积分，可在PRO、展示厅等整个AIDODO平台使用。与真人的咨询按每秒1韩元、每分钟60韩元或100韩元级小额扣除，并结算到分身主人账户。现为体验期免费，金额只对实际完成的咨询产生。"),
("지금은 무료 체험 · 매일 500초 기본",
 "Free for now · 500 free seconds daily",
 "今は無料体験・毎日500秒の基本枠",
 "Đang miễn phí · 500 giây miễn phí mỗi ngày",
 "现为免费体验 · 每天500秒基础额度"),
("성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다. 실제 사람과 이어지려면 판크 명함에서 본인 확인 뒤 연락·미팅으로 넘어갑니다. 정식 오픈 시 매일 500원(500초) 기본 제공, 친구 초대 1명당 500원 AIDODO 통합 크레딧, 초과 시 1초당 1원입니다.",
 "The ten sages and greats are AI historical personas rebuilt from public records. To reach a real person, PANC cards take you through identity confirmation to contact and meetings. At official launch: 500 free seconds (₩500) daily, ₩500 AIDODO unified credit per friend invited, ₩1 per second beyond that.",
 "聖人・偉人10人は公開記録から再構成したAI歴史ペルソナです。実在の人とつながるにはPANC名刺で本人確認のうえ連絡・ミーティングへ進みます。正式オープン時は毎日500ウォン(500秒)の基本提供、友だち1人招待ごとに500ウォンのAIDODO統合クレジット、超過分は1秒1ウォンです。",
 "Mười thánh nhân · vĩ nhân là nhân vật lịch sử AI dựng lại từ ghi chép công khai. Để gặp người thật, danh thiếp PANC đưa bạn qua xác minh danh tính đến liên hệ và cuộc hẹn. Khi chính thức mở: mỗi ngày 500 giây (500 won), 500 won tín dụng hợp nhất AIDODO cho mỗi người bạn mời, vượt quá 1 won/giây.",
 "十位圣人与伟人是依据公开记录重建的AI历史人格。要与真人联系，PANC名片会带你经本人认证进入联络与会面。正式上线时：每天500秒（500韩元）基础额度，每邀请一位朋友500韩元AIDODO统一积分，超出后每秒1韩元。"),
("성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다. 실존 인물 본인·유족의 대리인이 아니며 비영리 인사이트 대화입니다. 정식 오픈 시 매일 500원(500초) 기본 제공, 친구 초대 1명당 500원 AIDODO 통합 크레딧, 초과 시 1초당 1원입니다.",
 "The ten sages and greats are AI historical personas rebuilt from public records. They are not the person, nor representatives of their families, and this is a non-commercial insight conversation. At official launch: 500 free seconds (₩500) daily, ₩500 AIDODO unified credit per friend invited, ₩1 per second beyond that.",
 "聖人・偉人10人は公開記録から再構成したAI歴史ペルソナです。本人でも遺族の代理人でもなく、非営利の洞察対話です。正式オープン時は毎日500ウォン(500秒)の基本提供、友だち1人招待ごとに500ウォンのAIDODO統合クレジット、超過分は1秒1ウォンです。",
 "Mười thánh nhân · vĩ nhân là nhân vật lịch sử AI dựng lại từ ghi chép công khai. Không phải bản thân họ, không đại diện gia đình, và là đàm đạo phi lợi nhuận. Khi chính thức mở: mỗi ngày 500 giây (500 won), 500 won tín dụng hợp nhất AIDODO cho mỗi người bạn mời, vượt quá 1 won/giây.",
 "十位圣人与伟人是依据公开记录重建的AI历史人格。不是本人，也不代表家属，属非营利思考交流。正式上线时：每天500秒（500韩元）基础额度，每邀请一位朋友500韩元AIDODO统一积分，超出后每秒1韩元。"),
("현재는 무료 체험 중입니다. 정식 오픈 시 아마추어는 초·분당 1원 단위 소액 과금, 프로는 전문가가 직접 등록한 가격으로 정산됩니다. 금액은 실제 상담이 끝난 건부터 발생합니다.",
 "Free trial for now. At official launch, amateurs are billed in ₩1 units per second or minute, and pros settle at the price the expert registered. Charges arise only for cases actually completed.",
 "現在は無料体験中です。正式オープン時、アマチュアは秒・分あたり1ウォン単位の少額課金、プロは専門家が自分で登録した価格で精算されます。金額は実際の相談が終わった件から発生します。",
 "Hiện đang dùng thử miễn phí. Khi chính thức mở, amateur tính theo đơn vị 1 won mỗi giây/phút, pro quyết toán theo giá chuyên gia tự đăng ký. Tiền chỉ phát sinh với ca đã hoàn tất.",
 "现为免费体验期。正式上线时，业余按每秒、每分钟1韩元单位小额计费，专业按专家本人登记的价格结算。金额只对实际完成的咨询产生。"),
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
        key = json.dumps(ko, ensure_ascii=False)
        if re.search(r'^\s*' + re.escape(key) + r'\s*:', src, re.M):
            continue
        add.append(f"  {key}: {json.dumps(val, ensure_ascii=False)},")
    if not add:
        print(lang, "no new")
        continue
    cut = src.rstrip()
    assert cut.endswith("};"), path
    cut = cut[:-2].rstrip()
    open(path, "w", encoding="utf-8").write(cut + "\n  /* 2026-12-14 5차 · 요금(500초+초대 크레딧) */\n" + "\n".join(add) + "\n};\n")
    print(lang, "added", len(add))
