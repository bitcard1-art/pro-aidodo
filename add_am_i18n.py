# -*- coding: utf-8 -*-
"""아마추어·판크·가족/반려동물 10문항 — 5개국어 사전 추가 (en/ja/vi/zh)."""
K = [
# ── 사이드 메뉴 ─────────────────────────────────────────────
("🌍 아마추어 (글로벌 10인)", "🌍 Amateur (global 10)", "🌍 アマチュア(世界10人)", "🌍 Amateur (10 người toàn cầu)", "🌍 业余 (全球10人)"),
("세계 10개 도시 아마추어 메이트와 자유 대화", "Free chat with amateur mates in 10 cities", "世界10都市のアマチュアメイトと自由に会話", "Trò chuyện tự do với bạn bè 10 thành phố", "与10座城市的业余伙伴自由聊天"),
("🪪 판크 실제 명함에서 사람 찾기", "🪪 Find people in real PANC cards", "🪪 PANCの実名刺から人を探す", "🪪 Tìm người từ danh thiếp PANC thật", "🪪 从PANC真实名片找人"),
("공개 명함 검색 · 그 사람의 판크 AI와 대화", "Search public cards · talk to their PANC AI", "公開名刺を検索・その人のPANC AIと会話", "Tìm danh thiếp công khai · trò chuyện với AI PANC", "搜索公开名片 · 与其PANC AI对话"),
# ── 히어로 ─────────────────────────────────────────────
("일이 끝난 뒤엔", "After work", "仕事のあとは", "Sau giờ làm", "工作之外"),
("🌍 아마추어 — 글로벌 10인", "🌍 Amateur — global 10", "🌍 アマチュア — 世界10人", "🌍 Amateur — 10 người", "🌍 业余 — 全球10人"),
("판크 공개 명함에서 실제 사람 · 세계 10개 도시 아마추어 메이트", "Real people from public PANC cards · amateur mates in 10 cities", "PANC公開名刺の実在の人・世界10都市のアマチュアメイト", "Người thật từ danh thiếp PANC · bạn bè 10 thành phố", "PANC公开名片的真人 · 10座城市的业余伙伴"),
("— 실제 사람이 본인 인증을 거쳐 연결한", "— linked by real people after identity verification", "— 実在の人が本人認証を経て接続した", "— do người thật xác minh danh tính rồi kết nối", "— 由真实本人认证后连接的"),
("입니다. 실존 인물이 직접 인증하고 학습시킨 분신만 심사 후 게시됩니다. 일상·친구·해외 로컬 이야기는 ☰ 메뉴의", "Only twins verified and trained by the real person are published after review. Everyday, friend and overseas local talk now lives in the ☰ menu under", "実在の本人が認証・学習させた分身だけを審査後に掲載します。日常・友達・海外ローカルの話は☰メニューの", "Chỉ những bản sao do chính chủ xác minh và huấn luyện mới được đăng sau khi duyệt. Chuyện đời thường, bạn bè, địa phương nước ngoài nay ở menu ☰ mục", "只发布由本人认证并训练的分身（审核后）。日常、朋友、海外本地话题已移到 ☰ 菜单的"),
("로 옮겼습니다.", "moved here.", "に移しました。", "đã chuyển sang đây.", "中。"),
# ── PRO 머리 ─────────────────────────────────────────────
("일 · 전문가", "Work · Expert", "仕事・専門家", "Công việc · Chuyên gia", "工作 · 专家"),
("AX 컨설팅·세무·법무·개발·번역 — 업무 자문과 PANC 실제 미팅만 모았습니다. 범위·일정·견적을 분신이 먼저 조율하고", "AX consulting, tax, legal, development and translation — only work advice and real PANC meetings. The twin agrees scope, schedule and quote first, and", "AXコンサル・税務・法務・開発・翻訳 — 業務相談とPANCの実際のミーティングだけを集めました。範囲・日程・見積は分身が先に調整し、", "Tư vấn AX, thuế, pháp lý, phát triển, dịch thuật — chỉ gồm tư vấn công việc và gặp PANC thật. Bản sao thương lượng phạm vi, lịch, báo giá trước, và", "AX咨询、税务、法务、开发、翻译 — 只收工作咨询与PANC真实会面。范围、日程、报价由分身先协调，"),
("실제 자문·미팅은 PANC 명함", "real advice and meetings are settled on the PANC card", "実際の助言・ミーティングはPANC名刺", "tư vấn, gặp gỡ thật chốt trên danh thiếp PANC", "真正的咨询与会面在PANC名片"),
("에서 확정합니다.", "confirms it.", "で確定します。", "xác nhận tại đó.", "上确认。"),
# ── 아마추어 뷰 ─────────────────────────────────────────────
("🌍 아마추어 · 일이 끝난 뒤의 사람들", "🌍 Amateur · people after work", "🌍 アマチュア · 仕事のあとの人たち", "🌍 Amateur · những người sau giờ làm", "🌍 业余 · 工作之外的人们"),
("일과 사람 사이 —", "Between work and people —", "仕事と人のあいだ —", "Giữa công việc và con người —", "工作与人之间 —"),
("판크 실제 명함", "real PANC cards", "PANCの実名刺", "danh thiếp PANC thật", "PANC真实名片"),
("과", "and", "と", "và", "和"),
("세계 10개 도시", "amateur mates in 10 cities", "世界10都市", "10 thành phố", "10座城市"),
("의 아마추어 메이트", "of the world", "のアマチュアメイト", "của thế giới", "的业余伙伴"),
("나트랑 카페 바리스타, 성수동 새벽 러너, 도쿄 K-pop 팬… 정해진 버튼을 누르는 데모가 아니라, 아무 말이나 적으면 그 사람의 말투·동네·취향 그대로 답합니다. 실제 사람과 이야기하고 싶다면 아래", "A Nha Trang café barista, a Seongsu dawn runner, a Tokyo K-pop fan… Not a demo of preset buttons: write anything and they answer in their own tone, neighbourhood and taste. To talk with a real person, use the", "ニャチャンのカフェバリスタ、聖水洞の早朝ランナー、東京のK-POPファン… 決まったボタンのデモではなく、何を書いてもその人の口調・街・好みのままに返します。実在の人と話したいときは下の", "Barista quán cà phê Nha Trang, runner bình minh Seongsu, fan K-pop Tokyo… Không phải demo nút có sẵn: bạn viết gì cũng được trả lời theo giọng, khu phố và sở thích của họ. Muốn nói chuyện với người thật, dùng", "芽庄咖啡馆咖啡师、圣水洞清晨跑者、东京K-pop粉丝……不是预设按钮的演示：你写什么，他们就用各自的语气、街区和喜好回答。想和真人交谈，请用下方的"),
("판크 공개 명함", "public PANC cards", "PANC公開名刺", "danh thiếp PANC công khai", "PANC公开名片"),
("에서 그 사람을 골라 그 사람의 판크 AI와 대화하세요.", "to pick someone and talk with their PANC AI.", "から人を選び、その人のPANC AIと話してください。", "để chọn người và trò chuyện với AI PANC của họ.", "选择并与其PANC AI对话。"),
("구분해서 보여 드립니다.", "We keep them clearly apart.", "はっきり区別して表示します。", "Chúng tôi phân biệt rõ ràng.", "我们会明确区分。"),
("위쪽", "The upper", "上の", "Phía trên", "上方"),
("은 본인이 인증한 실제 사람의 AI입니다. 아래", "is the AI of real people verified by themselves. The", "は本人が認証した実在の人のAIです。下の", "là AI của người thật do chính họ xác minh. Phía dưới", "是本人认证的真人的AI。下方"),
("아마추어 10인", "10 amateurs", "アマチュア10人", "10 người amateur", "10位业余伙伴"),
("은 AI가 만든 가상의 로컬 메이트이며 실제 사람이 아닙니다.", "are AI-made fictional local mates, not real people.", "はAIが作った架空のローカルメイトで、実在の人ではありません。", "là bạn bè địa phương hư cấu do AI tạo, không phải người thật.", "是AI创作的虚构本地伙伴，不是真人。"),
("🪪 판크 명함에서 사람 고르기", "🪪 Pick someone from PANC cards", "🪪 PANC名刺から人を選ぶ", "🪪 Chọn người từ danh thiếp PANC", "🪪 从PANC名片选人"),
("🌍 아마추어 10인 보기", "🌍 See the 10 amateurs", "🌍 アマチュア10人を見る", "🌍 Xem 10 người amateur", "🌍 查看10位业余伙伴"),
("🪪 판크(PANC) 실제 명함에서 사람 고르기", "🪪 Pick a person from real PANC cards", "🪪 PANCの実名刺から人を選ぶ", "🪪 Chọn người từ danh thiếp PANC thật", "🪪 从PANC真实名片选人"),
("판크에", "We read only the", "PANCで", "Chúng tôi chỉ đọc", "我们只读取"),
("공개된 명함", "cards made public on PANC", "公開されている名刺", "danh thiếp công khai trên PANC", "PANC上公开的名片"),
("만 조회합니다. 이름·직함·소개로 찾고, 고르면 그 사람의 판크 AI와 바로 대화합니다.", ". Search by name, title or intro, and pick someone to chat with their PANC AI right away.", "だけを照会します。名前・役職・紹介で探し、選ぶとその人のPANC AIとすぐ話せます。", ". Tìm theo tên, chức danh, giới thiệu; chọn là trò chuyện ngay với AI PANC.", "。可按姓名、职位、简介查找，选中后立即与其PANC AI对话。"),
("판크 공개 명함 목록을 불러오는 중입니다…", "Loading the public PANC card list…", "PANC公開名刺を読み込み中…", "Đang tải danh sách danh thiếp PANC…", "正在加载PANC公开名片…"),
("판크에서 찾기", "Search PANC", "PANCで探す", "Tìm trên PANC", "在PANC查找"),
("명함 주소나 명함 ID로 직접 불러오기", "Or load a card by its URL or ID", "名刺URL・IDで直接読み込む", "Hoặc tải danh thiếp bằng URL/ID", "用名片网址或ID直接加载"),
("명함 불러오기", "Load card", "名刺を読み込む", "Tải danh thiếp", "加载名片"),
("🌍 글로벌 아마추어 10인", "🌍 Global amateurs (10)", "🌍 世界のアマチュア10人", "🌍 10 người amateur toàn cầu", "🌍 全球业余伙伴10人"),
("세계 10개 도시의 아마추어 메이트입니다.", "Amateur mates from 10 cities around the world.", "世界10都市のアマチュアメイトです。", "Bạn bè amateur ở 10 thành phố.", "来自10座城市的业余伙伴。"),
("AI가 만든 가상 인물", "AI-made fictional characters", "AIが作った架空の人物", "Nhân vật hư cấu do AI tạo", "AI创作的虚构人物"),
("이고, 실제 사람 인증 명함이 아닙니다.", ", not identity-verified cards of real people.", "であり、実在の人の認証名刺ではありません。", ", không phải danh thiếp xác minh người thật.", "，不是真人认证名片。"),
("10명", "10 people", "10人", "10 người", "10位"),
("아마추어 10인을 불러오는 중입니다…", "Loading the 10 amateurs…", "アマチュア10人を読み込み中…", "Đang tải 10 người amateur…", "正在加载10位业余伙伴…"),
("대화는 지금 무료로 체험할 수 있습니다. 실제 사람과 이어지려면", "Chat is free to try now. To reach a real person, use", "会話は今なら無料で試せます。実在の人とつながるには", "Hiện có thể trò chuyện miễn phí. Để gặp người thật, dùng", "现在可免费体验对话。要与真人联系，请用"),
("판크 명함", "PANC cards", "PANC名刺", "danh thiếp PANC", "PANC名片"),
("에서 본인 확인 뒤 연락·미팅으로 이어집니다. 소액 과금(초당 1원·100원대)은 정식 오픈 때 적용됩니다.", ": after identity confirmation, contact and meetings follow. Small charges (₩1 per second, from ₩100) apply at official launch.", "で本人確認のあと連絡・ミーティングにつながります。少額課金(1秒1ウォン・100ウォン台)は正式オープン時に適用されます。", ": sau xác minh danh tính sẽ đến liên hệ, gặp gỡ. Phí nhỏ (1 won/giây, từ 100 won) áp dụng khi chính thức mở.", "：本人确认后进入联系和会面。小额计费（每秒1韩元、100韩元起）将在正式开放时适用。"),
# ── 아마추어/판크 대화 시트 ─────────────────────────────────
("아마추어 메이트", "Amateur mate", "アマチュアメイト", "Bạn amateur", "业余伙伴"),
("아무 말이나 편하게 적어 주세요. 정해진 버튼이 아니라 자유 문장에 답합니다.", "Write anything you like. They answer free sentences, not preset buttons.", "何でも気軽に書いてください。決まったボタンではなく自由な文に答えます。", "Cứ viết thoải mái. Họ trả lời câu tự do, không phải nút có sẵn.", "随便写点什么。他们回应自由句子，不是预设按钮。"),
("지금은 무료 체험 · 실제 사람 연결은 판크에서", "Free to try now · real people via PANC", "今は無料体験 · 実在の人へはPANCで", "Miễn phí hiện tại · người thật qua PANC", "现在免费体验 · 真人联系在PANC"),
("아마추어 10인은 AI가 만든 가상 인물입니다. 실제 사람과 이어지려면 판크 명함에서 본인 확인 뒤 연락·미팅으로 넘어갑니다. 소액 과금(초당 1원·100원대)은 정식 오픈 때 적용됩니다.", "The 10 amateurs are AI-made fictional characters. To reach a real person, PANC cards take you through identity confirmation to contact and meetings. Small charges (₩1/second, from ₩100) apply at official launch.", "アマチュア10人はAIが作った架空の人物です。実在の人とつながるにはPANC名刺で本人確認のあと連絡・ミーティングに進みます。少額課金(1秒1ウォン・100ウォン台)は正式オープン時に適用されます。", "10 người amateur là nhân vật hư cấu do AI tạo. Để gặp người thật, danh thiếp PANC đưa bạn qua xác minh rồi đến liên hệ, gặp gỡ. Phí nhỏ áp dụng khi chính thức mở.", "10位业余伙伴是AI创作的虚构人物。要与真人联系，通过PANC名片完成本人确认后进入联系和会面。小额计费将在正式开放时适用。"),
("이런 이야기부터 해 볼까요?", "Shall we start with one of these?", "こんな話から始めますか?", "Bắt đầu với một trong những câu này nhé?", "先从这些话题开始？"),
("예시를 눌러도 되고, 그냥 하고 싶은 말을 적어도 됩니다.", "Tap an example, or just write what you want.", "例を押しても、好きなことを書いてもかまいません。", "Bấm ví dụ hoặc viết điều bạn muốn.", "可以点示例，也可以直接写想说的话。"),
("이 사람 실제 PANC로 연결·미팅 요청", "Connect or request a meeting on their real PANC", "この人の実際のPANCへ接続・ミーティング依頼", "Kết nối hoặc xin gặp trên PANC thật", "连接其真实PANC或请求会面"),
("하고 싶은 말을 자유롭게 적어 주세요.", "Write freely what you want to say.", "言いたいことを自由に書いてください。", "Viết tự do điều bạn muốn nói.", "自由写下想说的话。"),
("이야기 예시", "Example openers", "話の例", "Ví dụ câu mở đầu", "话题示例"),
# ── 가족·반려동물 10문항 ────────────────────────────────────
("내 서랍 분신 만들기 · 10문항", "Create a model in My Drawer · 10 questions", "マイ引き出しの分身づくり · 10問", "Tạo mô hình trong Ngăn của tôi · 10 câu", "在我的抽屉创建模型 · 10道问题"),
("적어 둔 말투·호칭·추억으로", "From the tone, names and memories you write,", "書いた口調・呼び方・思い出から", "Từ giọng điệu, cách gọi, kỷ niệm bạn ghi,", "用你写下的语气、称呼和回忆，"),
("그 사람(그 아이)의 AI 모델", "the AI model of that person (that pet)", "その人(その子)のAIモデル", "mô hình AI của người đó (bé đó)", "那个人（那只小家伙）的AI模型"),
("이 만들어집니다.", "is created.", "が作られます。", "được tạo ra.", "会被创建。"),
("마켓에 올라가지 않고 나만 봅니다.", "It never goes to the market; only you see it.", "マーケットには出ず、自分だけが見ます。", "Không lên chợ, chỉ bạn thấy.", "不会上架市场，只有你能看到。"),
("입력은 이 브라우저(localStorage)에만 저장되고, 대화할 때만 AI에 전달되며 서버에 저장되지 않습니다.", "Your input is stored only in this browser (localStorage), sent to the AI only during conversation, and never stored on the server.", "入力はこのブラウザ(localStorage)にのみ保存され、会話のときだけAIに渡り、サーバーには保存されません。", "Dữ liệu chỉ lưu trong trình duyệt này (localStorage), chỉ gửi AI khi trò chuyện, không lưu trên máy chủ.", "输入仅保存在本浏览器（localStorage），只在对话时发送给AI，不会存储在服务器。"),
("가족 · 지인", "Family · friends", "家族・知人", "Gia đình · người quen", "家人 · 熟人"),
("부모님 · 자녀 · 배우자 · 친구", "Parents, children, spouse, friends", "両親・子ども・配偶者・友達", "Bố mẹ, con, vợ/chồng, bạn", "父母、子女、配偶、朋友"),
("반려동물", "Companion animal", "ペット", "Thú cưng", "宠物"),
("강아지 · 고양이 · 무지개다리 건넌 아이", "Dog, cat, or one who crossed the rainbow bridge", "犬・猫・虹の橋を渡った子", "Chó, mèo, hay bé đã qua cầu vồng", "狗、猫，或已走过彩虹桥的孩子"),
("관계 · 호칭", "Relationship · how you call them", "関係・呼び方", "Quan hệ · cách gọi", "关系 · 称呼"),
("누구의 모델을 만들까요? 가까운 것 하나를 고르세요.", "Whose model? Pick the closest one.", "誰のモデルを作りますか?近いものを一つ選んでください。", "Mô hình của ai? Chọn một mục gần nhất.", "要创建谁的模型？选一个最接近的。"),
("어머니·아버지", "Mother / father", "母・父", "Mẹ / bố", "母亲/父亲"),
("아들", "Son", "息子", "Con trai", "儿子"),
("딸", "Daughter", "娘", "Con gái", "女儿"),
("배우자", "Spouse", "配偶者", "Vợ/chồng", "配偶"),
("형제·자매", "Sibling", "兄弟・姉妹", "Anh chị em", "兄弟姐妹"),
("친구·지인", "Friend / acquaintance", "友達・知人", "Bạn / người quen", "朋友/熟人"),
("개인 멘토", "Personal mentor", "個人メンター", "Người cố vấn", "个人导师"),
("이름·애칭 · 생일 · 사시는 곳", "Name/nickname · birthday · where they live", "名前・愛称・誕生日・住まい", "Tên/biệt danh · sinh nhật · nơi ở", "姓名/昵称 · 生日 · 居住地"),
("AI가 부르고 기억할 기본 정보입니다. 생일·계절 인사를 자연스럽게 꺼냅니다.", "Basic facts the AI remembers and uses — it brings up birthdays and seasonal greetings naturally.", "AIが呼び、覚えておく基本情報です。誕生日や季節の挨拶を自然に口にします。", "Thông tin cơ bản AI ghi nhớ — sẽ nhắc sinh nhật, lời chúc theo mùa một cách tự nhiên.", "AI会记住并自然提起生日和季节问候的基本信息。"),
("나를 부르는 호칭", "What they call me", "私を呼ぶ呼び方", "Cách họ gọi tôi", "他们怎么称呼我"),
("그 사람이 나를 부르던 말 그대로.", "Exactly the words they used for you.", "その人があなたを呼んでいた言葉のまま。", "Đúng từ họ dùng gọi bạn.", "就用他们当时叫你的说法。"),
("영도야", "Yeongdo-ya", "ヨンドや", "Yeongdo à", "荣道啊"),
("아들아", "Adeul-a (son)", "息子よ", "Con trai à", "儿子啊"),
("여보", "Yeobo (honey)", "あなた", "Mình ơi", "亲爱的"),
("우리 아들", "Our son", "うちの息子", "Con trai tôi", "我儿子"),
("사장님", "Boss", "社長", "Sếp", "老板"),
("평소 말투·어조", "Usual tone of voice", "普段の口調", "Giọng điệu thường ngày", "平时语气"),
("이 말투가 답변 전체에 배어납니다.", "This tone runs through every answer.", "この口調が返答全体ににじみます。", "Giọng này thấm vào toàn bộ câu trả lời.", "这种语气会贯穿所有回答。"),
("다정한 존댓말", "Warm polite speech", "やさしい丁寧語", "Lời lẽ dịu dàng, lễ phép", "温柔的敬语"),
("구수한 사투리", "Rich regional dialect", "味わいのある方言", "Giọng địa phương đậm đà", "浓郁的方言"),
("무뚝뚝하지만 따뜻한 말투", "Blunt but warm", "ぶっきらぼうだが温かい口調", "Cộc nhưng ấm áp", "寡言却温暖"),
("밝고 장난기 있는 말투", "Bright and playful", "明るく茶目っ気のある口調", "Tươi sáng, tinh nghịch", "开朗调皮"),
("짧고 힘있는 말투", "Short and firm", "短く力強い口調", "Ngắn và dứt khoát", "简短有力"),
("자주 하던 말·입버릇", "Catchphrases they used", "よく言っていた言葉・口癖", "Câu cửa miệng", "常说的话 / 口头禅"),
("한 줄이면 충분합니다. 대화에 그대로 살립니다.", "One line is enough — it goes straight into the conversation.", "一行で十分です。会話にそのまま活かします。", "Một dòng là đủ — sẽ dùng nguyên văn trong hội thoại.", "一行就够，会原样用在对话里。"),
("성격·가치관", "Character · values", "性格・価値観", "Tính cách · giá trị", "性格 · 价值观"),
("부지런하고 검소함", "Diligent and frugal", "勤勉で倹約家", "Chăm chỉ, tiết kiệm", "勤劳节俭"),
("걱정이 많고 세심함", "Worries a lot, very attentive", "心配性で細やか", "Hay lo, chu đáo", "爱操心、细致"),
("낙천적이고 웃음이 많음", "Optimistic, laughs a lot", "楽観的でよく笑う", "Lạc quan, hay cười", "乐观爱笑"),
("원칙을 중시함", "Values principles", "原則を重んじる", "Coi trọng nguyên tắc", "重视原则"),
("남에게 잘 베풂", "Generous to others", "人によく施す", "Hay giúp đỡ người khác", "乐于施予"),
("좋아하시는 것 (음식·취미·관심사)", "Things they loved (food, hobbies, interests)", "好きだったもの(食べ物・趣味・関心)", "Những gì họ thích (món ăn, sở thích)", "喜欢的事物（食物、爱好、兴趣）"),
("자주 챙기거나 걱정하시는 주제", "What they always checked on or worried about", "よく気にかけ、心配していたこと", "Điều họ hay hỏi han, lo lắng", "常惦记、常担心的事"),
("함께한 소중한 기억·일화", "Precious memories together", "一緒に過ごした大切な記憶・逸話", "Ký ức quý giá bên nhau", "共同的珍贵回忆"),
("AI가 꼭 지켜야 할 점", "Rules the AI must keep", "AIが必ず守ること", "Điều AI phải giữ", "AI必须遵守的事"),
("이 모델은", "This model is", "このモデルは", "Mô hình này là", "此模型"),
("비공개·비판매", "private and not for sale", "非公開・非売品", "riêng tư, không bán", "私密、不出售"),
("입니다. 마켓에 올라가지 않고, 마지막에 대화를 내 서랍에서 지우면 브라우저에서 사라집니다.", ". It never goes to the market, and if you delete it from My Drawer it disappears from this browser.", "です。マーケットには出ず、最後にマイ引き出しから削除すればブラウザから消えます。", ". Không lên chợ; xóa khỏi Ngăn của tôi là biến mất khỏi trình duyệt.", "。不上架市场，最后在抽屉里删除就从浏览器消失。"),
("이름 · 애칭", "Name · nickname", "名前・愛称", "Tên · biệt danh", "姓名 · 昵称"),
("종류 · 품종", "Kind · breed", "種類・品種", "Loài · giống", "种类 · 品种"),
("강아지", "Dog", "犬", "Chó", "狗"),
("고양이", "Cat", "猫", "Mèo", "猫"),
("기타", "Other", "その他", "Khác", "其他"),
("나이 · 함께한 기간", "Age · years together", "年齢・一緒に過ごした期間", "Tuổi · thời gian bên nhau", "年龄 · 相伴时长"),
("좋아하는 간식·음식", "Favourite treats and food", "好きなおやつ・食べ物", "Món ăn vặt yêu thích", "喜欢的零食和食物"),
("가장 좋아했던 놀이·산책·장난감", "Favourite play, walks, toys", "一番好きだった遊び・散歩・おもちゃ", "Trò chơi, đi dạo, đồ chơi yêu thích", "最喜欢的游戏、散步、玩具"),
("반길 때·기분 좋을 때 하던 행동", "How they greeted you or showed joy", "迎えるとき・ご機嫌なときの仕草", "Hành động khi đón bạn, khi vui", "迎接你或开心时的举动"),
("자주 내던 소리·표현", "Sounds they made", "よく出していた声・表現", "Âm thanh chúng hay phát ra", "常发出的声音"),
("성격", "Character", "性格", "Tính cách", "性格"),
("순둥이", "Gentle one", "おとなしい子", "Bé hiền", "温顺的"),
("장난꾸러기", "Mischief-maker", "いたずらっ子", "Bé tinh nghịch", "淘气的"),
("씩씩이", "Bold one", "元気いっぱい", "Bé mạnh mẽ", "胆大的"),
("겁쟁이", "Scaredy-cat", "怖がり", "Bé nhút nhát", "胆小的"),
("도도함", "Aloof", "ツンデレ・クール", "Kiêu kỳ", "高冷"),
("함께한 가장 소중한 추억", "The most precious memory together", "一番大切な思い出", "Kỷ niệm quý nhất", "最珍贵的回忆"),
("그 아이에게 꼭 해주고 싶은 말", "What you most want to tell them", "その子に必ず伝えたい言葉", "Điều bạn muốn nói với bé", "最想对它说的话"),
("저장하고 바로 대화하기", "Save and start talking", "保存してすぐ話す", "Lưu và trò chuyện ngay", "保存并马上对话"),
("취소", "Cancel", "キャンセル", "Hủy", "取消"),
("이 모델은 판매·공개 게시하지 않습니다. 내가 지우면 이 브라우저에서 바로 사라집니다.", "This model is not sold or published. Delete it and it disappears from this browser.", "このモデルは販売・公開しません。削除すればこのブラウザからすぐ消えます。", "Mô hình này không bán, không công khai. Xóa là biến mất khỏi trình duyệt.", "此模型不出售、不公开。删除后立即从本浏览器消失。"),
("누구의 모델을 만들까요?", "Whose model shall we create?", "誰のモデルを作りますか?", "Tạo mô hình của ai?", "要创建谁的模型？"),
# ── 가족 대화 시트 ─────────────────────────────────────────
("가족 분신", "Family twin", "家族の分身", "Bản sao gia đình", "家人分身"),
("내 가족 보관함 · 비공개 · 과금 없음", "My family vault · private · no charge", "マイ家族保管庫・非公開・課金なし", "Kho gia đình · riêng tư · miễn phí", "我的家人保管库 · 私密 · 不计费"),
("내 가족 분신은 과금 없음", "Family twins are free", "家族の分身は課金なし", "Bản sao gia đình miễn phí", "家人分身不计费"),
("이 대화는", "This conversation is", "この会話は", "Cuộc trò chuyện này", "此对话"),
("이 브라우저에만", "stored only in this browser", "このブラウザにのみ", "chỉ lưu trong trình duyệt này", "仅保存在本浏览器"),
("저장됩니다. AI 답변은 내가 적은 10문항 설문(말투·호칭·추억·생일)으로 만들고, 서버에는 저장하지 않습니다. 실제 상대에게 전하려면 아래", ". AI answers come from the 10 questions you wrote (tone, names, memories, birthday) and are not stored on the server. To send this to the real person, use", ". Câu trả lời AI dựa trên 10 câu bạn viết và không lưu trên máy chủ. Để gửi đến người thật, dùng", "에 저장됩니다。AI的回答基于你写的10道问题，不保存在服务器。要传达给真人，请用下方", ". AI 回答依据你写的10道问题生成，不保存在服务器。要传达给真人，请用下方"),
("로 초안을 만들어 상대의 확인을 거칩니다.", "to draft it, and it waits for their confirmation.", "で下書きを作り、相手の確認を経ます。", "để tạo bản nháp, chờ họ xác nhận.", "创建草稿，并经对方确认。"),
# ── 내 서랍 ─────────────────────────────────────────────
("👨\u200d👩\u200d👧 가족 · 반려동물 AI 모델", "👨\u200d👩\u200d👧 Family & pet AI models", "👨\u200d👩\u200d👧 家族・ペットのAIモデル", "👨\u200d👩\u200d👧 Mô hình AI gia đình & thú cưng", "👨\u200d👩\u200d👧 家人与宠物AI模型"),
("아직 만든 AI 모델이 없습니다.", "No AI models yet.", "まだAIモデルがありません。", "Chưa có mô hình AI nào.", "还没有创建AI模型。"),
("+ 새 가족 · 반려동물 AI 모델 만들기", "+ New family / pet AI model", "+ 家族・ペットのAIモデルを作る", "+ Tạo mô hình AI gia đình/thú cưng", "+ 新建家人/宠物AI模型"),
("로 부모님·자녀·배우자·친구·강아지·고양이의 10문항 설문을 적으면 그 사람(그 아이)이 말하듯 답합니다. 입력은 이 브라우저에만 저장되고 마켓에 올라가지 않습니다.", ": answer 10 questions for parents, children, spouse, friends, dogs or cats, and they answer in their own way. Input stays in this browser and never reaches the market.", "で両親・子ども・配偶者・友達・犬・猫の10問アンケートを書けば、その人(その子)が話すように返します。入力はこのブラウザにのみ保存され、マーケットには出ません。", ": trả lời 10 câu cho bố mẹ, con, vợ/chồng, bạn, chó mèo và họ sẽ đáp như chính họ. Dữ liệu chỉ lưu trong trình duyệt này.", "：为父母、子女、配偶、朋友、狗或猫填写10道问卷，他们就会像本人（本宠物）一样回答。输入仅保存在本浏览器，不上架市场。"),
("공개 분신과 가족 분신을 한 자리에서 이어갑니다", "Public and family twins continue in one place", "公開の分身と家族の分身を一か所で続けます", "Bản sao công khai và gia đình tiếp nối một nơi", "公开分身与家人分身在同一处继续"),
("에서 세계 10개 도시 메이트에게, 또는", ": talk to mates in 10 cities in", "で世界10都市のメイトへ、または", ": nói chuyện với bạn bè 10 thành phố ở", "：与世界10座城市的伙伴，或"),
("에서 실제 사람에게 말을 걸면 여기에 쌓입니다.", ", or to a real person in", "で実際の人に話しかけるとここに貯まります。", ", hay người thật ở", "：与真人交谈，都会记在这里。"),
("가족만 보는 프라이빗 공간 · 마켓 미노출", "Private space for family · not on the market", "家族だけのプライベート空間・マーケット非表示", "Không gian riêng cho gia đình · không lên chợ", "仅家人可见的私密空间 · 不上架"),
("공개 마켓과 완전히 분리된 내 공간입니다. 부모님·자녀·배우자·친구, 그리고 강아지·고양이까지 —", "A space fully separated from the public market. Parents, children, spouse, friends, and dogs or cats —", "公開マーケットと完全に分かれた自分の空間です。両親・子ども・配偶者・友達、そして犬・猫まで —", "Không gian tách hoàn toàn khỏi chợ công khai. Bố mẹ, con, vợ/chồng, bạn, cả chó mèo —", "与公开市场完全分开的空间。父母、子女、配偶、朋友，还有狗和猫——"),
("10문항 설문", "10-question survey", "10問アンケート", "bảng 10 câu hỏi", "10道问卷"),
("(관계·생일·사시는 곳·말투·입버릇·성격·좋아하는 것·걱정·추억)을 적으면 그 사람(그 아이)의 AI 모델이 만들어지고, 마켓에는 절대 노출되지 않습니다. 그 대화에 마음이 담기면 실제 상대의 PANC로 안부를 전할 수 있습니다.", " (relationship, birthday, where they live, tone, catchphrases, character, likes, worries, memories) and the AI model of that person (that pet) is created, never shown on the market. When the talk carries your heart, you can send it to their real PANC.", " (関係・誕生日・住まい・口調・口癖・性格・好きなもの・心配・思い出)を書けばその人(その子)のAIモデルが作られ、マーケットには絶対に出ません。その会話に心がこもれば、実際の相手のPANCへ安否を伝えられます。", " (quan hệ, sinh nhật, nơi ở, giọng điệu, câu cửa miệng, tính cách, sở thích, lo lắng, kỷ niệm) là mô hình AI của người đó (bé đó) được tạo, không bao giờ hiện trên chợ. Khi cuộc trò chuyện có tình cảm, bạn có thể gửi đến PANC thật của họ.", "（关系、生日、居住地、语气、口头禅、性格、喜好、担忧、回忆），那个（只）的AI模型就会生成，绝不会出现在市场。对话有了心意，就能发送到对方的真实PANC。"),
("💬 최근 대화한 분신", "💬 Recently talked twins", "💬 最近話した分身", "💬 Bản sao vừa trò chuyện", "💬 最近对话的分身"),
]

import json, re, io, os

base = "/workspace/work/pro-aidodo/assets/lang"
idx = {"en": 1, "ja": 2, "vi": 3, "zh": 4}
for lang, i in idx.items():
    path = os.path.join(base, f"{lang}.js")
    src = open(path, encoding="utf-8").read()
    add = []
    for row in K:
        ko = row[0]
        val = row[i]
        key = json.dumps(ko, ensure_ascii=False)
        if re.search(r'^\s*' + re.escape(key) + r'\s*:', src, re.M):
            continue
        add.append(f"  {key}: {json.dumps(val, ensure_ascii=False)},")
    if not add:
        print(lang, "no new keys")
        continue
    cut = src.rstrip()
    assert cut.endswith("};"), path
    cut = cut[:-2].rstrip()
    src_new = cut + "\n  /* 2026-12-14 🌍 아마추어 · 판크 명함 · 가족/반려동물 10문항 */\n" + "\n".join(add) + "\n};\n"
    open(path, "w", encoding="utf-8").write(src_new)
    print(lang, "added", len(add))
