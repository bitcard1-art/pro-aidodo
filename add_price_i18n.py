# -*- coding: utf-8 -*-
"""4차 — 등급별 요금 체계(아마추어 초·분당 1원 단위 / 프로 자율 가격) 5개국어."""
K = [
("요금 — 초·분당 1원 단위",
 "Price — ₩1 units per second or minute",
 "料金 — 秒・分あたり1ウォン単位",
 "Giá — đơn vị 1 won mỗi giây/phút",
 "价格——每秒、每分钟1韩元单位"),
("요금 — 내가 정한 가격(자율 등록)",
 "Price — whatever I set (self-registered)",
 "料金 — 自分で決めた価格(自主登録)",
 "Giá — do tôi tự đặt (tự đăng ký)",
 "价格——我自定的价格（自主登记）"),
("현재는 무료 체험 중입니다. 정식 오픈 시 아마추어는 초·분당 1원 단위 소액 과금, 프로는 각자 등록한 가격으로 정산됩니다. 금액은 실제 상담이 끝난 건부터 발생합니다.",
 "Free trial for now. At official launch, amateurs are billed in ₩1 units per second or minute, and pros settle at the price each registered. Charges arise only for cases actually completed.",
 "現在は無料体験中です。正式オープン時、アマチュアは秒・分あたり1ウォン単位の少額課金、プロは各自が登録した価格で精算されます。金額は実際の相談が終わった件から発生します。",
 "Hiện đang dùng thử miễn phí. Khi chính thức mở, amateur tính theo đơn vị 1 won mỗi giây/phút, pro quyết toán theo giá từng người tự đăng ký. Tiền chỉ phát sinh với ca đã hoàn tất.",
 "现为免费体验期。正式上线时，业余按每秒、每分钟1韩元单位小额计费，专业按各自登记的价格结算。金额只对实际完成的咨询产生。"),
("답변은 판크 명함 AI가 만듭니다. 실제 약속·견적·연락은 명함 페이지의 본인 확인을 거칩니다. 정식 오픈 시 아마추어는 초·분당 1원 단위, 프로는 그 사람이 등록한 가격으로 과금됩니다.",
 "The reply comes from their PANC card AI. Real appointments, quotes and contact go through identity confirmation on the card page. At official launch, amateurs bill in ₩1 units per second or minute and pros at the price they registered.",
 "返答はPANC名刺AIが作ります。実際の約束・見積・連絡は名刺ページの本人確認を経ます。正式オープン時、アマチュアは秒・分あたり1ウォン単位、プロはその人が登録した価格で課金されます。",
 "Câu trả lời do AI danh thiếp PANC tạo. Cuộc hẹn, báo giá, liên hệ thật đi qua xác minh danh tính trên trang danh thiếp. Khi chính thức mở, amateur tính đơn vị 1 won mỗi giây/phút, pro theo giá người đó đã đăng ký.",
 "回答由PANC名片AI生成。实际约定、报价、联系须经名片页面的本人确认。正式上线时，业余按每秒、每分钟1韩元单位计费，专业按本人登记的价格计费。"),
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
    open(path, "w", encoding="utf-8").write(cut + "\n  /* 2026-12-14 4차 · 등급별 요금 */\n" + "\n".join(add) + "\n};\n")
    print(lang, "added", len(add))
