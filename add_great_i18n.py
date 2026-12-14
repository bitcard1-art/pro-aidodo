# -*- coding: utf-8 -*-
"""3차 — 🏛️ 성인·위인 10인 + 🪪 판크 실제 명함(아마추어/프로 등급) 5개국어."""
K = [
# ── 서랍 메뉴 · 첫 화면 갈래 ─────────────────────────────
("🏛️ 성인 · 위인 10인", "🏛️ Sages & greats (10)", "🏛️ 聖人・偉人10人", "🏛️ Thánh nhân · vĩ nhân (10)", "🏛️ 圣人与伟人10人"),
("공자·소크라테스·세종대왕·아인슈타인과 인사이트 대화", "Insight talks with Confucius, Socrates, Sejong, Einstein", "孔子・ソクラテス・世宗大王・アインシュタインとの洞察対話", "Đàm đạo với Khổng Tử, Socrates, Sejong, Einstein", "与孔子、苏格拉底、世宗大王、爱因斯坦的洞察对话"),
("실제 사람 — 명함만 있으면 아마추어, 전문가는 자격 검증 후 프로", "Real people — a card makes you an amateur, credentials make you a pro", "実在の人 — 名刺があればアマチュア、専門家は資格検証後にプロ", "Người thật — có danh thiếp là amateur, chuyên gia cần xác minh thành pro", "真人——有名片即业余，专家经资质验证后为专业"),
("사람과 지성", "People and minds", "人と知性", "Con người và trí tuệ", "人与智慧"),
("판크 실제 명함(실제 사람) · 공자·세종대왕·아인슈타인과 인사이트 대화", "Real PANC cards (real people) · insight talks with Confucius, Sejong, Einstein", "PANCの実名刺(実在の人)・孔子・世宗大王・アインシュタインとの洞察対話", "Danh thiếp PANC thật (người thật) · đàm đạo với Khổng Tử, Sejong, Einstein", "PANC真实名片（真人）· 与孔子、世宗大王、爱因斯坦的洞察对话"),
(" — 실제 사람이 본인 인증을 거쳐 연결한 PANC 디지털 자아입니다. 판크에 명함만 등록하면 기본 아마추어로 바로 연결되고, 프로(전문가)는 자격증·사업자·경력 등 검증된 자격을 내고 확인을 거친 경우에만 등록됩니다. 인류의 지성은 성인·위인 10인에서 만납니다. AI가 지어낸 가상 인물은 두지 않았습니다.",
 " — a PANC digital self that a real person linked after identity verification. Register a card on PANC and you are linked right away as a basic amateur; a pro (expert) is listed only after submitting verified credentials — licences, business registration, career records — and passing review. Humanity's minds are in Sages & greats (10). No AI-invented characters are listed.",
 " — 実在の人が本人認証を経て接続したPANCデジタル自我です。PANCに名刺を登録すれば基本のアマチュアとしてすぐ接続され、プロ(専門家)は資格証・事業者登録・経歴など検証済みの資格を提出し確認を受けた場合のみ登録されます。人類の知性は「聖人・偉人10人」で会えます。AIが作り出した架空の人物は置いていません。",
 " — bản thân số PANC do người thật kết nối sau khi xác minh danh tính. Chỉ cần đăng ký danh thiếp trên PANC là được kết nối ngay với tư cách amateur cơ bản; pro (chuyên gia) chỉ được đăng sau khi nộp bằng cấp, giấy phép kinh doanh, hồ sơ kinh nghiệm và được xét duyệt. Trí tuệ nhân loại nằm ở Thánh nhân · vĩ nhân (10). Không có nhân vật hư cấu do AI tạo.",
 " — 真人经本人认证后连接的PANC数字自我。在PANC登记名片即可作为基础「业余」直接连接；「专业（专家）」须提交资格证、营业执照、履历等已验证资质并通过审核后才能登记。人类智慧在「圣人与伟人10人」中。不设AI虚构人物。"),
# ── 뷰 히어로 ───────────────────────────────────────────
("🪪 판크 실제 명함 · 🏛️ 성인 · 위인 10인", "🪪 Real PANC cards · 🏛️ Sages & greats (10)", "🪪 PANCの実名刺・🏛️ 聖人・偉人10人", "🪪 Danh thiếp PANC thật · 🏛️ Thánh nhân · vĩ nhân (10)", "🪪 PANC真实名片 · 🏛️ 圣人与伟人10人"),
("실제 검증된 존재만 — ", "Only verified beings — ", "実在し検証された存在だけ — ", "Chỉ những con người có thật đã được xác minh — ", "只有经核实的真实存在——"),
("인류의 성인·위인 10인", "ten sages and greats of humanity", "人類の聖人・偉人10人", "mười thánh nhân · vĩ nhân của nhân loại", "人类十位圣人与伟人"),
("여기서 만나는 사람은 둘뿐입니다. ① 본인 인증을 거쳐 판크에 공개한 실제 사람, ② 공개 기록으로 남은 인류의 성인·위인 10인. AI가 지어낸 가상 인물은 두지 않았습니다. 아무 말이나 적으면 그 사람의 명함·사상·어록 그대로 답합니다.",
 "You meet only two kinds of people here: ① real people who verified themselves and published a card on PANC, ② ten sages and greats of humanity who remain in the public record. No AI-invented characters. Write anything and they answer as their own card, thought and words.",
 "ここで会えるのは二種類だけです。①本人認証を経てPANCに公開した実在の人、②公開記録に残る人類の聖人・偉人10人。AIが作り出した架空の人物は置いていません。何でも書けば、その人の名刺・思想・語録のままに答えます。",
 "Ở đây chỉ gặp hai kiểu người: ① người thật đã xác minh và công khai danh thiếp trên PANC, ② mười thánh nhân · vĩ nhân của nhân loại còn trong ghi chép công khai. Không có nhân vật hư cấu do AI tạo. Viết gì cũng được, họ trả lời đúng danh thiếp · tư tưởng · lời nói của mình.",
 "这里只会遇见两种人：① 经本人认证并在PANC公开名片的真人，② 留在公开记录中的人类十位圣人与伟人。不设AI虚构人物。随便写，他们都会以本人的名片、思想与语录作答。"),
(" 판크 실제 명함은 본인이 인증한 실제 사람의 AI이고, 성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다 — 실존 인물 본인·유족의 대리인이 아니며 비영리 인사이트 대화입니다.",
 " Real PANC cards are the AI of a person who verified themselves; Sages & greats (10) are AI historical personas rebuilt from public records — not the person, not their family's representative, and a non-commercial insight conversation.",
 " PANCの実名刺は本人が認証した実在の人のAI、聖人・偉人10人は公開記録から再構成したAI歴史ペルソナです — 本人でも遺族の代理人でもなく、非営利の洞察対話です。",
 " Danh thiếp PANC thật là AI của người đã tự xác minh; Thánh nhân · vĩ nhân (10) là nhân vật lịch sử do AI dựng lại từ ghi chép công khai — không phải bản thân họ, không đại diện gia đình, và là đàm đạo phi lợi nhuận.",
 " PANC真实名片是本人认证过的真人的AI；圣人与伟人10人是依据公开记录重建的AI历史人格——不是本人，也不代表家属，属非营利思考交流。"),
("누구와 이야기할까요?", "Who would you like to talk to?", "誰と話しますか?", "Bạn muốn trò chuyện với ai?", "想和谁对话？"),
# ── 탭 ─────────────────────────────────────────────────
("성인 · 위인 10인", "Sages & greats (10)", "聖人・偉人10人", "Thánh nhân · vĩ nhân (10)", "圣人与伟人10人"),
("공자·세종대왕·아인슈타인 — 사상·어록 대화", "Confucius, Sejong, Einstein — thought and words", "孔子・世宗大王・アインシュタイン — 思想と語録", "Khổng Tử, Sejong, Einstein — tư tưởng và lời nói", "孔子、世宗大王、爱因斯坦——思想与语录"),
("판크 실제 명함 (자동 연결)", "Real PANC cards (auto-linked)", "PANCの実名刺(自動接続)", "Danh thiếp PANC thật (tự kết nối)", "PANC真实名片（自动连接）"),
("본인 인증한 실제 사람 — 등록하면 PRO에 자동 연결", "Real people, identity-verified — a card links to PRO automatically", "本人認証した実在の人 — 登録すればPROに自動接続", "Người thật đã xác minh — đăng ký là tự kết nối vào PRO", "经本人认证的真人——登记后自动连接到PRO"),
# ── 위인 섹션 ──────────────────────────────────────────
("🏛️ 성인 · 위인 10인 (인류 지성 대화)", "🏛️ Sages & greats (10) — talks with humanity's minds", "🏛️ 聖人・偉人10人(人類の知性との対話)", "🏛️ Thánh nhân · vĩ nhân (10) — đối thoại với trí tuệ nhân loại", "🏛️ 圣人与伟人10人（与人类智慧对话）"),
("동서양의 성인과 거장 10인입니다. 공개된 기록·저서·어록만으로 재구성해, 지금 내 일과 삶의 문제를 그 사람의 사상으로 되묻습니다.",
 "Ten sages and masters of East and West, rebuilt only from public records, books and quotations — so you can put today's work and life questions to their thought.",
 "東洋と西洋の聖人・巨匠10人。公開された記録・著書・語録だけで再構成し、今の仕事と暮らしの問いをその人の思想に投げ返します。",
 "Mười thánh nhân và bậc thầy Đông - Tây, dựng lại chỉ từ ghi chép, sách và lời nói công khai — để bạn đặt câu hỏi về việc và đời mình vào tư tưởng của họ.",
 "东西方的十位圣人与巨匠，仅依据公开记录、著作与语录重建——让你把当下工作与生活的问题交给他们的思想。"),
("AI 역사 페르소나 · 비영리 인사이트 대화", "AI historical persona · non-commercial insight talk", "AI歴史ペルソナ・非営利の洞察対話", "Nhân vật lịch sử AI · đàm đạo phi lợi nhuận", "AI历史人格 · 非营利思考交流"),
("AI 역사 페르소나 · 비영리 인사이트", "AI historical persona · non-commercial insight", "AI歴史ペルソナ・非営利の洞察", "Nhân vật lịch sử AI · phi lợi nhuận", "AI历史人格 · 非营利"),
(" — 실존 인물 본인도, 유족·재단의 대리인도 아닙니다. 공개 문헌으로 확인된 어록만 인용합니다.",
 " — not the person, nor a representative of their family or foundation. Only quotations confirmed in public sources are used.",
 " — 本人でも、遺族・財団の代理人でもありません。公開文献で確認された語録だけを引用します。",
 " — không phải bản thân họ, cũng không đại diện gia đình hay quỹ. Chỉ trích lời đã được xác nhận trong văn bản công khai.",
 " — 不是本人，也不代表家属或基金会。只引用公开文献可查证的语录。"),
("추천 질문 2개를 눌러도 되고, 그냥 하고 싶은 말을 적어도 됩니다. 10인은 모두 사망 후 오래된 인물로만 골랐습니다(생존·현대 인물 없음). 답은 실제 검증된 저서·기록·어록을 근거로 하며, 시대 이후의 기술(AI·인터넷)은 모른다고 밝힙니다.",
 "Tap one of the two suggested questions or just write what you want. All ten died long ago — no living or recent figures. Replies rest on verified books, records and quotations, and they say plainly that they do not know technologies from after their time (AI, the internet).",
 "おすすめの質問2つを押しても、自由に書いてもかまいません。10人は全員、没後久しい人物だけを選びました(存命・現代の人物はいません)。答えは検証された著書・記録・語録に基づき、時代以降の技術(AI・インターネット)は知らないと明言します。",
 "Bấm một trong hai câu hỏi gợi ý hoặc viết điều bạn muốn. Cả mười người đều đã mất từ lâu — không có nhân vật còn sống hay hiện đại. Câu trả lời dựa trên sách, ghi chép, lời nói đã kiểm chứng, và họ nói rõ mình không biết công nghệ sau thời của họ (AI, internet).",
 "可点两个推荐问题，也可随意书写。十人均为去世已久者（无在世或现代人物）。回答依据可查证的著作、记录与语录，并会明说自己不懂其时代之后的技术（AI、互联网）。"),
("인사이트 대화", "Insight talk", "洞察対話", "Đàm đạo", "洞察对话"),
("성인·위인 10인을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요.",
 "Couldn't load the ten sages and greats. Please refresh in a moment.",
 "聖人・偉人10人を読み込めませんでした。少し後で再読み込みしてください。",
 "Không tải được mười thánh nhân · vĩ nhân. Vui lòng tải lại sau.",
 "无法加载十位圣人与伟人，请稍后刷新。"),
# ── 판크 섹션 · 등급 ───────────────────────────────────
("🪪 판크(PANC) 실제 명함 — 등록하면 PRO에 자동으로 열립니다", "🪪 Real PANC cards — register and they open in PRO automatically", "🪪 PANCの実名刺 — 登録すればPROに自動で開きます", "🪪 Danh thiếp PANC thật — đăng ký là tự mở trong PRO", "🪪 PANC真实名片——登记后自动在PRO开启"),
("💡 명함 하나로 대화 상대가 되고, 수익이 됩니다", "💡 One card makes you a conversation partner — and an income", "💡 名刺一枚で対話相手になり、収益になります", "💡 Một danh thiếp là thành đối tác trò chuyện — và thành thu nhập", "💡 一张名片，让你成为对话对象，也成为收入"),
("판크(panc.krsys.net)에 명함을 등록·공개하면 별도 개발 없이 이 화면(PRO)에 내 AI 대화 상대가 자동으로 열립니다. 누구든 내 명함을 골라 내 AI와 이야기하고, 그 대화가 내 수익으로 이어지는 구조입니다. 공개 명함은 사이트맵으로 자동 색인되어 따로 신청·연동할 것이 없습니다.",
 "Register and publish a card on PANC (panc.krsys.net) and your AI conversation partner opens in PRO with no extra development. Anyone can pick your card and talk to your AI, and that conversation becomes your income. Public cards are indexed through the sitemap — nothing to apply for or integrate.",
 "PANC(panc.krsys.net)に名刺を登録・公開すると、追加開発なしにこの画面(PRO)に自分のAI対話相手が自動で開きます。誰でも自分の名刺を選んでAIと話せ、その対話が自分の収益になります。公開名刺はサイトマップで自動索引され、申請や連携は不要です。",
 "Đăng ký và công khai danh thiếp trên PANC (panc.krsys.net) là đối tác trò chuyện AI của bạn tự mở trong PRO, không cần phát triển thêm. Ai cũng có thể chọn danh thiếp của bạn và nói chuyện với AI của bạn, và cuộc trò chuyện đó thành thu nhập của bạn. Danh thiếp công khai được sitemap tự đánh chỉ mục — không phải xin hay tích hợp gì.",
 "在PANC（panc.krsys.net）登记并公开名片，你的AI对话对象就会自动出现在PRO，无需额外开发。任何人都能选你的名片与你的AI对话，这段对话成为你的收入。公开名片由站点地图自动索引，无需申请或对接。"),
("지금은 무료 체험 기간입니다. 대화 과금(초당 1원·분당 60원·100원대 소액)과 정산은 정식 오픈 때 켜지며, 금액은 실제 상담이 끝난 건부터 발생합니다.",
 "This is a free trial period. Conversation billing (₩1 per second, ₩60 per minute, small amounts from ₩100) and settlement switch on at official launch, and charges arise only for cases actually completed.",
 "今は無料体験期間です。対話の課金(1秒1ウォン・1分60ウォン・100ウォン台の少額)と精算は正式オープン時に有効になり、金額は実際の相談が終わった件から発生します。",
 "Hiện là giai đoạn dùng thử miễn phí. Việc tính phí hội thoại (1 won/giây, 60 won/phút, khoản nhỏ từ 100 won) và quyết toán sẽ bật khi chính thức mở, tiền chỉ phát sinh với ca đã hoàn tất.",
 "现在是免费体验期。对话计费（每秒1韩元、每分钟60韩元、100韩元级小额）与结算将在正式上线时开启，金额只对实际完成的咨询产生。"),
("🪪 판크에 내 명함 등록하고 PRO 연결하기 →", "🪪 Register my card on PANC and link to PRO →", "🪪 PANCに名刺を登録してPROにつなぐ →", "🪪 Đăng ký danh thiếp trên PANC và kết nối PRO →", "🪪 在PANC登记名片并连接PRO →"),
("판크 열어 보기", "Open PANC", "PANCを開く", "Mở PANC", "打开PANC"),
("등록 등급", "Registration tiers", "登録等級", "Hạng đăng ký", "登记等级"),
("기본 등급", "Basic tier", "基本等級", "Hạng cơ bản", "基础等级"),
("🌍 아마추어 — 누구나", "🌍 Amateur — anyone", "🌍 アマチュア — 誰でも", "🌍 Amateur — ai cũng được", "🌍 业余——任何人"),
("판크에 내 명함을 등록·공개하면 별도 심사 없이 바로 PRO 대화 상대로 연결됩니다. 실제 사람의 명함이 곧 대화 상대가 되고, 수익도 여기서 시작합니다.",
 "Register and publish your card on PANC and you are linked as a PRO conversation partner with no separate review. A real person's card becomes the conversation partner, and income starts here too.",
 "PANCに名刺を登録・公開すれば、別途審査なくすぐPROの対話相手として接続されます。実在の人の名刺がそのまま対話相手になり、収益もここから始まります。",
 "Đăng ký và công khai danh thiếp trên PANC là được kết nối ngay thành đối tác trò chuyện của PRO, không cần xét duyệt riêng. Danh thiếp của người thật trở thành đối tác trò chuyện, và thu nhập cũng bắt đầu từ đây.",
 "在PANC登记并公开名片，无需另行审核即连接为PRO对话对象。真人的名片就是对话对象，收入也从这里开始。"),
("본인 인증 명함만", "Identity-verified cards only", "本人認証名刺のみ", "Chỉ danh thiếp đã xác minh", "仅本人认证名片"),
("등록 즉시 자동 연결(사이트맵 색인)", "Auto-linked on registration (sitemap index)", "登録と同時に自動接続(サイトマップ索引)", "Tự kết nối ngay khi đăng ký (sitemap)", "登记即自动连接（站点地图索引）"),
("대화·수익 정산 대상", "Eligible for conversation revenue", "対話・収益の精算対象", "Đối tượng quyết toán thu nhập hội thoại", "对话收入结算对象"),
("전문가 등급", "Expert tier", "専門家等級", "Hạng chuyên gia", "专家等级"),
("💼 프로 — 검증된 자격 필요", "💼 Pro — verified credentials required", "💼 プロ — 検証された資格が必要", "💼 Pro — cần bằng cấp đã xác minh", "💼 专业——需已验证资质"),
("세무·법무·노무·무역·특허·IT 같은 전문 영역은 자격증·사업자등록·경력 증빙을 제출하고 확인을 거친 경우에만 등록됩니다. 검증 전에는 아마추어 등급으로만 노출됩니다.",
 "Expert fields — tax, legal, labour, trade, patents, IT — are listed only after submitting licences, business registration and career records and passing review. Until verified, a card appears only at the amateur tier.",
 "税務・法務・労務・貿易・特許・ITなどの専門領域は、資格証・事業者登録・経歴の証明を提出し確認を受けた場合のみ登録されます。検証前はアマチュア等級でのみ表示されます。",
 "Các lĩnh vực chuyên môn như thuế, pháp lý, lao động, thương mại, bằng sáng chế, IT chỉ được đăng sau khi nộp bằng cấp, giấy phép kinh doanh, hồ sơ kinh nghiệm và được xét duyệt. Trước khi xác minh, danh thiếp chỉ hiển thị ở hạng amateur.",
 "税务、法务、劳务、贸易、专利、IT等专业领域，须提交资格证、营业执照、履历证明并通过审核后才能登记。验证前仅以业余等级展示。"),
("자격증·사업자·경력 증빙 제출", "Submit licences, business and career records", "資格証・事業者・経歴の証明を提出", "Nộp bằng cấp, giấy phép, hồ sơ kinh nghiệm", "提交资格证、营业执照、履历"),
("관리자 확인 후 게시", "Listed after review", "管理者確認後に掲載", "Đăng sau khi quản trị xác nhận", "经管理员确认后发布"),
("업무 자문·견적·미팅 연결", "Work advice, quotes, meetings", "業務助言・見積・ミーティング接続", "Tư vấn công việc · báo giá · cuộc họp", "业务咨询、报价、会面"),
("여기서 '아마추어'는 AI 가상 인물이 아니라 실제 사람의 기본 등급입니다. 두 등급 모두 판크로 본인 인증한 실제 사람만 오르며, AI가 지어낸 인물은 어느 등급에도 없습니다.",
 "Here 'amateur' is not an AI character but the basic tier for real people. Both tiers hold only real people who verified themselves on PANC; no AI-invented character is in either.",
 "ここでの「アマチュア」はAIの架空人物ではなく、実在の人の基本等級です。どちらの等級もPANCで本人認証した実在の人だけが並び、AIが作った人物はどちらにもいません。",
 "'Amateur' ở đây không phải nhân vật AI mà là hạng cơ bản của người thật. Cả hai hạng chỉ có người thật đã xác minh trên PANC; không có nhân vật do AI tạo.",
 "这里的「业余」不是AI虚构人物，而是真人的基础等级。两个等级都只有经PANC本人认证的真人，AI虚构人物一个也没有。"),
# ── 대화 시트 ──────────────────────────────────────────
("아무 말이나 편하게 적어 주세요. 공개된 저서·기록·어록을 근거로, 그 사람의 사상과 말투로 되묻고 답합니다.",
 "Write anything. Answering from published books, records and quotations, they reply in their own thought and voice.",
 "何でも書いてください。公開された著書・記録・語録に基づき、その人の思想と口調で問い返し答えます。",
 "Viết gì cũng được. Dựa trên sách, ghi chép, lời nói đã công bố, họ đáp lại bằng tư tưởng và giọng của mình.",
 "随便写。依据公开著作、记录与语录，以其思想与口吻反问并作答。"),
("지금은 무료 체험 · AI 역사 페르소나", "Free for now · AI historical persona", "今は無料体験・AI歴史ペルソナ", "Đang miễn phí · nhân vật lịch sử AI", "现为免费体验 · AI历史人格"),
("성인·위인 10인은 공개 기록으로 재구성한 AI 역사 페르소나입니다. 실존 인물 본인·유족의 대리인이 아니며 비영리 인사이트 대화입니다. 소액 과금은 정식 오픈 때 적용됩니다.",
 "The ten sages and greats are AI historical personas rebuilt from public records. They are not the person, nor representatives of their families, and this is a non-commercial insight conversation. Small charges apply at official launch.",
 "聖人・偉人10人は公開記録から再構成したAI歴史ペルソナです。本人でも遺族の代理人でもなく、非営利の洞察対話です。少額課金は正式オープン時に適用されます。",
 "Mười thánh nhân · vĩ nhân là nhân vật lịch sử AI dựng lại từ ghi chép công khai. Không phải bản thân họ, không đại diện gia đình, và là đàm đạo phi lợi nhuận. Khoản phí nhỏ áp dụng khi chính thức mở.",
 "十位圣人与伟人是依据公开记录重建的AI历史人格。不是本人，也不代表家属，属非营利思考交流。小额计费将在正式上线时适用。"),
("판크 실제 명함에서 실제 사람 찾기", "Find a real person from PANC cards", "PANCの実名刺から実在の人を探す", "Tìm người thật từ danh thiếp PANC", "从PANC名片找真人"),
("그 사람의 사상으로 답을 쓰는 중…", "Writing in their thought…", "その人の思想で答えを書いています…", "Đang viết theo tư tưởng của họ…", "正以其思想作答…"),
("AI 응답 · 인물 사상 기반", "AI reply · from their thought", "AI応答・人物思想ベース", "Trả lời AI · theo tư tưởng nhân vật", "AI回答 · 基于人物思想"),
("아직 대화한 분신이 없습니다. 성인·위인 10인에서 공자·세종대왕·아인슈타인에게, 또는 판크 실제 명함에서 실제 사람에게 말을 걸면 여기에 쌓입니다.",
 "No conversations yet. Talk to Confucius, Sejong or Einstein in Sages & greats (10), or to a real person from a PANC card, and they gather here.",
 "まだ対話した分身がありません。「聖人・偉人10人」で孔子・世宗大王・アインシュタインに、またはPANCの実名刺で実在の人に話しかけるとここに貯まります。",
 "Chưa có cuộc trò chuyện nào. Nói với Khổng Tử, Sejong hay Einstein ở Thánh nhân · vĩ nhân (10), hoặc với người thật từ danh thiếp PANC, và chúng sẽ tụ ở đây.",
 "还没有对话过的分身。在「圣人与伟人10人」里找孔子、世宗大王、爱因斯坦，或从PANC名片找真人开口，都会累积在这里。"),
]

import json, re, os
base = "/workspace/work/pro-aidodo/assets/lang"
idx = {"en": 1, "ja": 2, "vi": 3, "zh": 4}
TITLES = {
    "en": "🏛️ Sages & greats (10) · real PANC cards | AIDODO PRO",
    "ja": "🏛️ 聖人・偉人10人・PANCの実名刺 | AIDODO PRO",
    "vi": "🏛️ Thánh nhân · vĩ nhân (10) · danh thiếp PANC thật | AIDODO PRO",
    "zh": "🏛️ 圣人与伟人10人 · PANC真实名片 | AIDODO PRO",
}
for lang, i in idx.items():
    path = os.path.join(base, f"{lang}.js")
    src = open(path, encoding="utf-8").read()
    add = []
    for row in K:
        if len(row) != 5:
            raise SystemExit("bad row: %r" % (row,))
        ko = row[0]
        val = row[i]
        key = json.dumps(ko, ensure_ascii=False)
        if re.search(r'^\s*' + re.escape(key) + r'\s*:', src, re.M):
            continue
        add.append(f"  {key}: {json.dumps(val, ensure_ascii=False)},")
    # 탭 제목(__meta.title.amateur)을 새 정체성으로 교체
    src = re.sub(r'(title:\s*\{[^}]*?amateur:\s*)("[^"]*"|\'[^\']*\')', lambda m: m.group(1) + json.dumps(TITLES[lang], ensure_ascii=False), src, count=1)
    cut = src.rstrip()
    assert cut.endswith("};"), path
    cut = cut[:-2].rstrip()
    open(path, "w", encoding="utf-8").write(cut + "\n  /* 2026-12-14 3차 · 🏛️ 성인·위인 10인 · 판크 등급 */\n" + "\n".join(add) + "\n};\n")
    print(lang, "added", len(add))
