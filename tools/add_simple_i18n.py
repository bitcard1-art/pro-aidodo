# -*- coding: utf-8 -*-
"""심플 첫 화면에서 새로 쓰는 문구를 5개국어 사전에 추가한다."""
import io, re, os

BASE = "/workspace/work/pro-aidodo/assets/lang"

T = {
 "AI 전문가 바로 연결": {
   "en": "Talk to an AI expert, right now",
   "ja": "AI専門家にすぐつながる",
   "vi": "Kết nối chuyên gia AI ngay",
   "zh": "立即连接AI专家"},
 "무엇을 도와드릴까요? 예: 지방세 점검": {
   "en": "What can we help with? e.g. local tax check",
   "ja": "何をお手伝いしましょうか？例：地方税の点検",
   "vi": "Bạn cần giúp gì? Ví dụ: kiểm tra thuế địa phương",
   "zh": "需要什么帮助？例如：地方税检查"},
 "건당 $149": {"en": "per case $149", "ja": "1件 $149", "vi": "mỗi ca $149", "zh": "每件 $149"},
 "10분 3,000원": {"en": "KRW 3,000 / 10 min", "ja": "10分 3,000ウォン", "vi": "3.000 KRW / 10 phút", "zh": "10分钟 3,000韩元"},
 "10분 $3": {"en": "$3 / 10 min", "ja": "10分 $3", "vi": "$3 / 10 phút", "zh": "10分钟 $3"},
 "9만 원~": {"en": "from KRW 90,000", "ja": "9万ウォン〜", "vi": "từ 90.000 KRW", "zh": "9万韩元起"},
 "10분 4,000원": {"en": "KRW 4,000 / 10 min", "ja": "10分 4,000ウォン", "vi": "4.000 KRW / 10 phút", "zh": "10分钟 4,000韩元"},
 "10분 8,000원": {"en": "KRW 8,000 / 10 min", "ja": "10分 8,000ウォン", "vi": "8.000 KRW / 10 phút", "zh": "10分钟 8,000韩元"},
 "2만 원~": {"en": "from KRW 20,000", "ja": "2万ウォン〜", "vi": "từ 20.000 KRW", "zh": "2万韩元起"},
 "12만 원~": {"en": "from KRW 120,000", "ja": "12万ウォン〜", "vi": "từ 120.000 KRW", "zh": "12万韩元起"},
 "3만 원~": {"en": "from KRW 30,000", "ja": "3万ウォン〜", "vi": "từ 30.000 KRW", "zh": "3万韩元起"},
 "5만 원~": {"en": "from KRW 50,000", "ja": "5万ウォン〜", "vi": "từ 50.000 KRW", "zh": "5万韩元起"},
 "이용법·요금·판크 연결이 궁금하면 AI 상담원에게 물어보세요": {
   "en": "Ask our AI desk about how it works, fees or the PANC connection",
   "ja": "使い方・料金・PANC連携はAI相談員にお尋ねください",
   "vi": "Hỏi tư vấn viên AI về cách dùng, phí hoặc kết nối PANC",
   "zh": "使用方法·费用·PANC连接，可询问AI客服"},
 "이용법·요금·판크 연결을 알려주세요": {
   "en": "Please explain how it works, fees and the PANC connection",
   "ja": "使い方・料金・PANC連携を教えてください",
   "vi": "Cho tôi biết cách dùng, phí và kết nối PANC",
   "zh": "请介绍使用方法、费用和PANC连接"},
 "이용법·요금·크레딧·판크 연결을 알려주세요": {
   "en": "Please explain how it works, fees, credits and the PANC connection",
   "ja": "使い方・料金・クレジット・PANC連携を教えてください",
   "vi": "Cho tôi biết cách dùng, phí, tín dụng và kết nối PANC",
   "zh": "请介绍使用方法、费用、积分和PANC连接"},
 "서비스 안내": {"en": "Service guide", "ja": "サービス案内", "vi": "Hướng dẫn dịch vụ", "zh": "服务指南"},
 "서비스 안내 · 요금·크레딧": {
   "en": "Service guide · fees & credits",
   "ja": "サービス案内・料金・クレジット",
   "vi": "Hướng dẫn dịch vụ · phí & tín dụng",
   "zh": "服务指南 · 费用·积分"},
 "궁금한 것만 골라 보세요. 더 궁금하면 오른쪽 아래 AI 상담을 눌러 바로 물어보실 수 있습니다.": {
   "en": "Read only what you need. For anything else, tap AI chat at the bottom right.",
   "ja": "必要なところだけお読みください。それ以外は右下の「AI相談」からすぐ聞けます。",
   "vi": "Chỉ đọc phần bạn cần. Còn lại hãy bấm AI tư vấn ở góc phải dưới.",
   "zh": "只看需要的部分。其他问题点右下角“AI咨询”即可。"},
 "요금 · 500원 크레딧": {
   "en": "Fees · ₩500 credit", "ja": "料金・500ウォンクレジット",
   "vi": "Phí · tín dụng 500 KRW", "zh": "费用 · 500韩元积分"},
 "판크 연결": {"en": "PANC connection", "ja": "PANC連携", "vi": "Kết nối PANC", "zh": "PANC连接"},
 "상담·정산 흐름": {
   "en": "Consultation & settlement flow", "ja": "相談・精算の流れ",
   "vi": "Luồng tư vấn & quyết toán", "zh": "咨询·结算流程"},
 "꼭 알아 두실 점": {"en": "Please note", "ja": "ご注意ください", "vi": "Xin lưu ý", "zh": "请注意"},
 "AI 상담원": {"en": "AI support", "ja": "AI相談員", "vi": "Tư vấn viên AI", "zh": "AI客服"},
 "AI 상담원에게 묻기": {"en": "Ask the AI desk", "ja": "AI相談員に聞く", "vi": "Hỏi tư vấn viên AI", "zh": "询问AI客服"},
 "이용법·요금·크레딧·판크 연결을 바로 물어보세요. 사람 상담이 필요하면 접수해 드립니다.": {
   "en": "Ask about how it works, fees, credits or the PANC connection. If you need a person, we will take your request.",
   "ja": "使い方・料金・クレジット・PANC連携をすぐ聞けます。担当者の対応が必要なら受け付けます。",
   "vi": "Hỏi ngay về cách dùng, phí, tín dụng hoặc kết nối PANC. Nếu cần người thật, chúng tôi sẽ tiếp nhận.",
   "zh": "可直接询问使用方法、费用、积分或PANC连接。需要人工时我们为您登记。"},
 "AI 전문가 찾기": {"en": "Find an AI expert", "ja": "AI専門家を探す", "vi": "Tìm chuyên gia AI", "zh": "查找AI专家"},
 "검색 · 대화": {"en": "Search · chat", "ja": "検索・会話", "vi": "Tìm kiếm · trò chuyện", "zh": "搜索·对话"},
 "실제 사람 · 명함으로 찾기": {
   "en": "Real people · find by card", "ja": "実在の人・名刺で探す",
   "vi": "Người thật · tìm theo danh thiếp", "zh": "真实人物·按名片查找"},
 "500원 크레딧 · 판크 연결 · 등급·정산": {
   "en": "₩500 credit · PANC · tiers & settlement",
   "ja": "500ウォンクレジット・PANC・等級・精算",
   "vi": "Tín dụng 500 KRW · PANC · hạng & quyết toán",
   "zh": "500韩元积分 · PANC · 等级·结算"},
 "이용법 · 요금 · 크레딧 · 판크 연결": {
   "en": "How it works · fees · credits · PANC",
   "ja": "使い方・料金・クレジット・PANC連携",
   "vi": "Cách dùng · phí · tín dụng · PANC",
   "zh": "使用方法·费用·积分·PANC连接"},
 "가족 분신 · 최근 대화 · 적립": {
   "en": "Family twins · recent chats · earnings",
   "ja": "家族の分身・最近の会話・積立",
   "vi": "Phân thân gia đình · hội thoại gần đây · tích lũy",
   "zh": "家人分身·最近对话·累计"},
 "내 공간": {"en": "My space", "ja": "マイスペース", "vi": "Không gian của tôi", "zh": "我的空间"},
 "찾기 · 대화": {"en": "Find & chat", "ja": "探す・話す", "vi": "Tìm & trò chuyện", "zh": "查找·对话"},
 "내 분신": {"en": "My twin", "ja": "マイ分身", "vi": "Phân thân của tôi", "zh": "我的分身"},
 "안내 · 상품": {"en": "Guide & products", "ja": "案内・商品", "vi": "Hướng dẫn & sản phẩm", "zh": "指南·产品"},
 "도움": {"en": "Help", "ja": "ヘルプ", "vi": "Trợ giúp", "zh": "帮助"},
 "AI 전문가": {"en": "AI experts", "ja": "AI専門家", "vi": "Chuyên gia AI", "zh": "AI专家"},
 "문의": {"en": "Contact", "ja": "お問い合わせ", "vi": "Liên hệ", "zh": "咨询"},
 "© 2026 AIDODO · 이영도(작가 리노). 이 사이트의 상담·진단서 작성·특강은 AI(리노)가 진행합니다. 진단은 경영과 업무 방식만 다루고 법률·세무 판단은 하지 않습니다.": {
   "en": "© 2026 AIDODO · Lee Yeong-do (Lino). Consultations, diagnosis reports and lectures on this site are run by AI (Lino). The diagnosis covers management and work design only, not legal or tax advice.",
   "ja": "© 2026 AIDODO · イ・ヨンド（作家リノ）。本サイトの相談・診断書作成・特講はAI（リノ）が行います。診断は経営と業務の進め方のみを扱い、法律・税務の判断は行いません。",
   "vi": "© 2026 AIDODO · Lee Yeong-do (Lino). Tư vấn, báo cáo chẩn đoán và bài giảng trên trang này do AI (Lino) thực hiện. Chẩn đoán chỉ về quản trị và cách làm việc, không phải tư vấn pháp lý hay thuế.",
   "zh": "© 2026 AIDODO · 李英道（作家Lino）。本网站的咨询、诊断报告与讲座由AI（Lino）进行。诊断仅涉及经营与工作方式，不做法律、税务判断。"},
 "대화하기": {"en": "Chat", "ja": "話す", "vi": "Trò chuyện", "zh": "对话"},
 "내 분신 올리기": {"en": "List my twin", "ja": "自分の分身を掲載", "vi": "Đăng phân thân của tôi", "zh": "上架我的分身"},
 "입점 자격": {"en": "Listing requirements", "ja": "出品資格", "vi": "Điều kiện tham gia", "zh": "入驻资格"},
}


def js(v):
    return '"' + v.replace('\\', '\\\\').replace('"', '\\"') + '"'


for code in ("en", "ja", "vi", "zh"):
    p = os.path.join(BASE, code + ".js")
    s = io.open(p, encoding="utf-8").read()
    add = []
    for ko, tr in T.items():
        pat = re.compile(r'"' + re.escape(ko) + r'"\s*:\s*"(?:[^"\\]|\\.)*"')
        if pat.search(s):
            # 이미 있으면 값만 교체(대화하기 등 잘못된 번역 교정)
            s = pat.sub(lambda m: js(ko) + ": " + js(tr[code]), s, count=1)
        else:
            add.append("  " + js(ko) + ": " + js(tr[code]) + ",")
    if add:
        idx = s.rindex("};")
        s = s[:idx] + "\n".join(add) + "\n" + s[idx:]
    io.open(p, "w", encoding="utf-8").write(s)
    print(code, "added", len(add))
