# -*- coding: utf-8 -*-
"""2차 — placeholder·JS 동적 문구·가족 대화 문장 5개국어."""
K = [
# ── 입력 예시(placeholder) ─────────────────────────────────
("직접 적어도 됩니다. 예: 어머니, 큰아들, 고등학교 친구", "You can type it: mother, eldest son, high-school friend", "直接書いても大丈夫です。例:母、長男、高校の友達", "Có thể tự viết: mẹ, con trai lớn, bạn cấp 3", "也可以自己写：母亲、长子、高中朋友"),
("이름·애칭 — 예: 어머니, 준호, 콩이", "Name / nickname — e.g. Mother, Junho, Kongi", "名前・愛称 — 例:母、ジュノ、コンイ", "Tên / biệt danh — vd: Mẹ, Junho, Kongi", "姓名/昵称 — 例如：母亲、俊浩、豆豆"),
("생일·기념일 — 예: 1943-03-02(음력)", "Birthday / anniversary — e.g. 1943-03-02 (lunar)", "誕生日・記念日 — 例:1943-03-02(旧暦)", "Sinh nhật / ngày kỷ niệm — vd: 1943-03-02 (âm lịch)", "生日/纪念日 — 例如：1943-03-02（农历）"),
("고향·사시는 곳 — 예: 전북 익산, 광명", "Hometown / where they live — e.g. Iksan, Gwangmyeong", "故郷・住まい — 例:全北益山、光明", "Quê quán / nơi ở — vd: Iksan, Gwangmyeong", "故乡/居住地 — 例如：益山、光明"),
("(선택) 실제 판크 ID·연락처 — 예: panc.krsys.net/c/…", "(optional) their real PANC ID or contact — e.g. panc.krsys.net/c/…", "(任意)実際のPANC ID・連絡先 — 例:panc.krsys.net/c/…", "(tùy chọn) ID PANC thật hoặc liên hệ — vd: panc.krsys.net/c/…", "（可选）真实PANC ID或联系方式 — 例如：panc.krsys.net/c/…"),
("예: 영도야, 아들아", "e.g. Yeongdo-ya, son", "例:ヨンドや、息子よ", "vd: Yeongdo à, con trai", "例如：荣道啊、儿子啊"),
("예: 말수는 적지만 다정함. 걱정을 먼저 묻고, 결정은 미루지 말라고 함.", "e.g. Few words but warm. Asks about worries first, says don't put off decisions.", "例:口数は少ないが優しい。心配を先に聞き、決断は先延ばしにするなと言う。", "vd: Ít nói nhưng ấm áp. Hỏi chuyện lo trước, khuyên đừng trì hoãn quyết định.", "例如：话不多但温暖。先问担忧，劝你不要拖延决定。"),
("예: 「밥은 먹었나」, 「천천히 해도 돼」, 「허허」", "e.g. \"Did you eat?\", \"Take your time\", \"heh heh\"", "例:「ごはん食べたか」「ゆっくりでいい」「はは」", "vd: \"Ăn cơm chưa?\", \"Từ từ thôi\", \"hì hì\"", "例如：“吃饭了吗”“慢慢来”“哈哈”"),
("예: 부지런하고 검소함. 손님에게 늘 먼저 베풂.", "e.g. Diligent and frugal. Always gives to guests first.", "例:勤勉で倹約。お客さんにいつも先に施す。", "vd: Chăm chỉ, tiết kiệm. Luôn giúp khách trước.", "例如：勤劳节俭。总是先款待客人。"),
("예: 김치찌개, 아침 산책, 트로트, 손주 사진", "e.g. kimchi stew, morning walks, trot music, grandchild photos", "例:キムチチゲ、朝の散歩、トロット、孫の写真", "vd: canh kimchi, đi dạo sáng, nhạc trot, ảnh cháu", "例如：泡菜汤、晨间散步、韩国演歌、孙辈照片"),
("예: 밥 챙겨 먹는지, 잠은 자는지, 회사 일이 힘들지 않은지", "e.g. whether you eat, whether you sleep, whether work is hard", "例:ごはんを食べているか、眠れているか、仕事が大変でないか", "vd: ăn uống, ngủ nghỉ, công việc có vất vả không", "例如：有没有好好吃饭、睡得好不好、工作累不累"),
("예: 여름날 마당에서 부채질하며 수박 먹던 저녁, 고등학교 때 새벽에 도시락 싸 주시던 일.", "e.g. a summer evening fanning in the yard over watermelon; packed lunches at dawn in high school.", "例:夏の夕方、庭でうちわを扇ぎながらスイカを食べたこと。高校の早朝にお弁当を作ってくれたこと。", "vd: chiều hè quạt trong sân ăn dưa hấu; sáng sớm chuẩn bị cơm hộp thời cấp 3.", "例如：夏日傍晚在院子里扇扇子吃西瓜；高中时清晨为我准备便当。"),
("예: 무겁게 훈계하지 말 것. 아픈 이야기는 먼저 받아 줄 것. 돈·건강은 단정하지 말 것.", "e.g. Don't lecture heavily. Receive painful stories first. Don't be certain about money or health.", "例:重く説教しない。つらい話はまず受け止める。お金・健康は断定しない。", "vd: Đừng răn dạy nặng nề. Đón nhận chuyện buồn trước. Không khẳng định về tiền, sức khỏe.", "例如：不要严厉说教。先接住难受的话。不要断言金钱和健康。"),
("예: 콩이, 보리, 나비", "e.g. Kongi, Bori, Nabi", "例:コンイ、ボリ、ナビ", "vd: Kongi, Bori, Nabi", "例如：豆豆、大麦、蝴蝶"),
("예: 강아지 · 말티즈, 고양이 · 코리안숏헤어", "e.g. Dog · Maltese, Cat · Korean Shorthair", "例:犬・マルチーズ、猫・コリアンショートヘア", "vd: Chó · Maltese, Mèo · Korean Shorthair", "例如：狗·马尔济斯，猫·韩国短毛猫"),
("예: 2012~2024 · 12년 함께, 2019년생 6살", "e.g. 2012–2024 · 12 years together, born 2019, age 6", "例:2012〜2024・12年一緒、2019年生まれ6歳", "vd: 2012–2024 · 12 năm bên nhau, sinh 2019, 6 tuổi", "例如：2012—2024 · 相伴12年，2019年生6岁"),
("예: 닭가슴살, 츄르, 고구마", "e.g. chicken breast, creamy treat, sweet potato", "例:鶏むね肉、ちゅーる、さつまいも", "vd: ức gà, váng sữa, khoai lang", "例如：鸡胸肉、猫条、红薯"),
("예: 공 던지기, 아파트 산책, 삑삑이 인형", "e.g. fetching a ball, walks around the block, squeaky toy", "例:ボール投げ、団地の散歩、ピーピーおもちゃ", "vd: ném bóng, đi dạo quanh khu, đồ chơi kêu", "例如：扔球、小区散步、吱吱玩具"),
("예: 현관에서 꼬리 흔들며 폴짝폴짝, 배 보이며 드러눕기", "e.g. wagging at the door, hopping; rolling over for belly rubs", "例:玄関で尻尾を振ってぴょんぴょん、おなかを見せて寝転ぶ", "vd: vẫy đuôi ở cửa, nhảy nhót; lăn ra khoe bụng", "例如：在门口摇尾巴蹦跳；翻肚皮躺下"),
("예: 낑낑, 멍멍, 갸르릉, 짧은 야옹", "e.g. whining, woof, purr, short meow", "例:クンクン、ワン、ゴロゴロ、短いニャー", "vd: ư ử, gâu gâu, grừ grừ, meo ngắn", "例如：呜呜、汪汪、呼噜、短促的喵"),
("예: 낯은 가리지만 가족에게는 애교가 많음", "e.g. shy with strangers, very affectionate with family", "例:人見知りだが家族には甘えん坊", "vd: nhút nhát với người lạ, quấn gia đình", "例如：认生，但对家人很撒娇"),
("예: 비 오는 날 같이 강아지 산책하다가 진흙탕에서 뒹굴던 일", "e.g. the rainy-day walk when we rolled in the mud together", "例:雨の日に散歩して泥んこで転げ回ったこと", "vd: ngày mưa đi dạo rồi lăn trong bùn", "例如：下雨天散步一起在泥里打滚"),
("예: 미안해, 그리고 고마워. 네가 있어서 우리 집이 따뜻했어.", "e.g. I'm sorry, and thank you. Our home was warm because of you.", "例:ごめんね、そしてありがとう。君がいて家があたたかだった。", "vd: Xin lỗi, và cảm ơn. Nhà mình ấm áp vì có con.", "例如：对不起，还有谢谢你。因为有你，家才温暖。"),
("이름·회사·직함으로 찾기 — 예: 케이알시스, 이사, 개발", "Search by name, company or title — e.g. KRSYS, director, development", "名前・会社・役職で探す — 例:KRSYS、理事、開発", "Tìm theo tên, công ty, chức danh — vd: KRSYS, giám đốc, phát triển", "按姓名、公司、职位查找 — 例如：KRSYS、理事、开发"),
("예: panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u 또는 cmvv6c7eb009jnbb2hehlkf2u", "e.g. panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u or just the ID", "例:panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u またはIDのみ", "vd: panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u hoặc chỉ ID", "例如：panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u 或仅ID"),
("판크 공개 명함 검색", "Search public PANC cards", "PANC公開名刺を検索", "Tìm danh thiếp PANC công khai", "搜索PANC公开名片"),
("판크 명함 주소 또는 ID", "PANC card URL or ID", "PANC名刺URL・ID", "URL hoặc ID danh thiếp PANC", "PANC名片网址或ID"),
("이름·회사·직함으로 찾기 — 예: 케이알시스, 이사, 개발", "Search by name, company or title", "名前・会社・役職で探す", "Tìm theo tên, công ty, chức danh", "按姓名、公司、职位查找"),
# ── 마켓 히어로·PRO 머리 ─────────────────────────────────
("🌍 아마추어", "🌍 Amateur", "🌍 アマチュア", "🌍 Amateur", "🌍 业余"),
("IT 아키텍처", "IT architecture", "ITアーキテクチャ", "Kiến trúc IT", "IT架构"),
("매장 홍보", "Store promotion", "店舗プロモーション", "Quảng bá cửa hàng", "门店宣传"),
("시공·견적", "Build & quote", "施工・見積", "Thi công, báo giá", "施工与报价"),
("분신 분야", "Twin categories", "分身の分野", "Lĩnh vực bản sao", "分身领域"),
("예: 작가 리노(Lino) · 이영도", "e.g. Lino · Lee Yeongdo", "例:作家リノ・イ・ヨンド", "vd: Lino · Lee Yeongdo", "例如：作家Lino·李荣道"),
# ── 아마추어 카드 · 대화 (JS) ─────────────────────────────
("대화하기", "Talk", "話す", "Trò chuyện", "对话"),
("판크 실제 명함", "Real PANC cards", "PANCの実名刺", "Danh thiếp PANC thật", "PANC真实名片"),
("{n}명", "{n} people", "{n}人", "{n} người", "{n}位"),
("아마추어 10인을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요.", "Couldn't load the 10 amateurs. Please refresh in a moment.", "アマチュア10人を読み込めませんでした。少し後で再読み込みしてください。", "Không tải được 10 người amateur. Vui lòng tải lại sau.", "无法加载10位业余伙伴，请稍后刷新。"),
("실제 사람 · 판크 명함 AI", "Real person · PANC card AI", "実在の人・PANC名刺AI", "Người thật · AI danh thiếp PANC", "真人 · PANC名片AI"),
("판크 AI와 대화", "Talk to their PANC AI", "PANC AIと話す", "Trò chuyện với AI PANC", "与其PANC AI对话"),
("명함 열기", "Open card", "名刺を開く", "Mở danh thiếp", "打开名片"),
("판크 공개 명함을 찾는 중입니다…", "Searching public PANC cards…", "PANC公開名刺を検索中…", "Đang tìm danh thiếp PANC…", "正在搜索PANC公开名片…"),
("판크에 공개된 명함 {n}장을 읽었습니다. 이름·직함·소개로 찾아보세요. 비공개 명함·주소록은 판크 로그인에서만 보입니다.", "Read {n} public PANC cards. Search by name, title or intro. Private cards and contacts are visible only after signing in to PANC.", "PANC公開名刺を{n}枚読みました。名前・役職・紹介で探してください。非公開名刺・連絡先はPANCログインでのみ見えます。", "Đã đọc {n} danh thiếp công khai trên PANC. Tìm theo tên, chức danh, giới thiệu. Danh thiếp riêng tư chỉ thấy khi đăng nhập PANC.", "已读取PANC公开名片{n}张。可按姓名、职位、简介查找。私密名片与通讯录需登录PANC才可见。"),
("{n}장을 찾았습니다. 고르면 그 사람의 판크 AI와 대화가 열립니다.", "Found {n}. Pick one and their PANC AI opens.", "{n}枚見つかりました。選ぶとその人のPANC AIとの会話が開きます。", "Tìm thấy {n}. Chọn một người để mở AI PANC.", "找到{n}张。选中即打开其PANC AI对话。"),
("해당하는 공개 명함이 없습니다. 다른 말로 찾아보세요.", "No public card matches. Try different words.", "該当する公開名刺がありません。別の言葉で探してください。", "Không có danh thiếp phù hợp. Thử từ khác.", "没有匹配的公开名片，换个词试试。"),
("판크 명함을 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.", "Couldn't load PANC cards. Please try again shortly.", "PANC名刺を読み込めませんでした。少し後で再試行してください。", "Không tải được danh thiếp PANC. Thử lại sau.", "无法加载PANC名片，请稍后重试。"),
("판크 공개 명함 목록을 지금 불러오지 못했습니다. 아래에서 명함 주소·ID로 직접 조회할 수 있습니다.", "Couldn't load the public PANC card list now. You can load a card by URL or ID below.", "PANC公開名刺の一覧を今は読み込めません。下で名刺URL・IDから直接照会できます。", "Hiện không tải được danh sách. Bạn có thể tải danh thiếp bằng URL/ID bên dưới.", "暂时无法加载公开名片列表。可在下方用名片网址或ID直接查询。"),
("판크가 응답하지 않아 공개 목록을 못 읽었습니다. 명함 주소로 직접 불러와 주세요.", "PANC didn't respond, so the public list couldn't load. Please load a card by URL.", "PANCが応答せず公開一覧を読めませんでした。名刺URLから直接読み込んでください。", "PANC không phản hồi nên không đọc được danh sách. Hãy tải bằng URL.", "PANC无响应，未能读取公开列表。请用名片网址直接加载。"),
("명함 주소나 ID를 확인해 주세요. 예: panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u", "Check the card URL or ID — e.g. panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u", "名刺URL・IDを確認してください。例:panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u", "Kiểm tra URL hoặc ID — vd: panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u", "请检查名片网址或ID — 例如：panc.krsys.net/c/cmvv6c7eb009jnbb2hehlkf2u"),
("명함을 불러오는 중입니다…", "Loading the card…", "名刺を読み込み中…", "Đang tải danh thiếp…", "正在加载名片…"),
("{name} 님의 명함을 열었습니다.", "Opened {name}'s card.", "{name}さんの名刺を開きました。", "Đã mở danh thiếp của {name}.", "已打开{name}的名片。"),
("이 명함은 공개되어 있지 않습니다(비공개·중지). 판크에서 직접 확인해 주세요.", "This card isn't public (private or paused). Please check it on PANC.", "この名刺は公開されていません(非公開・停止)。PANCで直接確認してください。", "Danh thiếp này không công khai (riêng tư hoặc tạm dừng). Kiểm tra trên PANC.", "此名片未公开（私密或已暂停）。请在PANC确认。"),
("명함을 불러오지 못했습니다.", "Couldn't load the card.", "名刺を読み込めませんでした。", "Không tải được danh thiếp.", "无法加载名片。"),
("명함을 불러오지 못했습니다. 연결을 확인해 주세요.", "Couldn't load the card. Check your connection.", "名刺を読み込めませんでした。接続を確認してください。", "Không tải được danh thiếp. Kiểm tra kết nối.", "无法加载名片，请检查连接。"),
("연결을 확인해 주세요.", "Check your connection.", "接続を確認してください。", "Kiểm tra kết nối.", "请检查连接。"),
("안녕하세요! 편하게 말 걸어 주세요.", "Hi! Feel free to say anything.", "こんにちは!気軽に話しかけてください。", "Chào bạn! Cứ thoải mái nói.", "你好！随便聊。"),
("{name} 님의 판크(PANC) 명함 AI입니다. 편하게 물어보세요. 실제 연락·미팅은 명함에서 본인 확인 뒤에 이어집니다.", "This is the PANC card AI of {name}. Ask anything. Real contact and meetings follow on the card after identity confirmation.", "{name}さんのPANC名刺AIです。気軽に聞いてください。実際の連絡・ミーティングは名刺で本人確認のあとに続きます。", "Đây là AI danh thiếp PANC của {name}. Hỏi thoải mái. Liên hệ, gặp gỡ thật diễn ra trên danh thiếp sau xác minh.", "这是{name}的PANC名片AI。随便问。真实联系与会面在名片上经本人确认后进行。"),
("나", "Me", "私", "Tôi", "我"),
("AI 가상 인물", "AI fictional character", "AIの架空人物", "Nhân vật hư cấu AI", "AI虚构人物"),
("실제 사람 · 판크 명함", "Real person · PANC card", "実在の人・PANC名刺", "Người thật · danh thiếp PANC", "真人 · PANC名片"),
("그 사람의 판크 명함 AI가 직접 답합니다. 대화는 판크 쪽 기록에도 남습니다.", "Their PANC card AI answers directly. The conversation is also recorded on PANC.", "その人のPANC名刺AIが直接答えます。会話はPANC側の記録にも残ります。", "AI danh thiếp PANC của họ trả lời trực tiếp. Cuộc trò chuyện cũng lưu trên PANC.", "其PANC名片AI直接回答。对话也会留在PANC记录中。"),
("아무 말이나 편하게 적어 주세요. 정해진 버튼이 아니라 자유 문장에 그 사람 말투로 답합니다.", "Write anything. They answer free sentences in their own voice, not preset buttons.", "何でも気軽に書いてください。決まったボタンではなく自由な文にその人の口調で返します。", "Viết gì cũng được. Họ đáp câu tự do bằng giọng của mình, không phải nút có sẵn.", "随便写。他们用各自的语气回应自由句子，不是预设按钮。"),
("지금은 무료 체험 · 연락·미팅은 명함에서", "Free to try now · contact and meetings on the card", "今は無料体験 · 連絡・ミーティングは名刺で", "Miễn phí hiện tại · liên hệ, gặp gỡ trên danh thiếp", "现在免费体验 · 联系与会面在名片"),
("답변은 판크 명함 AI가 만듭니다. 실제 약속·견적·연락은 명함 페이지의 본인 확인을 거칩니다.", "Answers come from the PANC card AI. Real appointments, quotes and contact go through identity confirmation on the card page.", "返答はPANC名刺AIが作ります。実際の約束・見積・連絡は名刺ページの本人確認を経ます。", "Câu trả lời do AI danh thiếp PANC tạo. Hẹn, báo giá, liên hệ thật qua xác minh trên trang danh thiếp.", "回答由PANC名片AI生成。真实约定、报价、联系需经名片页本人确认。"),
("명함에서 연락처·미팅 남기기", "Leave contact / request a meeting on the card", "名刺で連絡先・ミーティングを残す", "Để liên hệ / xin gặp trên danh thiếp", "在名片留下联系方式/请求会面"),
("판크에서 실제 사람 찾기", "Find real people on PANC", "PANCで実在の人を探す", "Tìm người thật trên PANC", "在PANC找真人"),
("판크 명함 AI가 답하는 중…", "PANC card AI is answering…", "PANC名刺AIが回答中…", "AI danh thiếp PANC đang trả lời…", "PANC名片AI正在回答…"),
("답을 쓰는 중…", "Writing a reply…", "返事を書いています…", "Đang viết trả lời…", "正在写回复…"),
("잠시 요청이 많습니다. 1분 뒤 다시 시도해 주세요.", "Too many requests. Please try again in a minute.", "リクエストが多いです。1分後に再試行してください。", "Nhiều yêu cầu quá. Thử lại sau 1 phút.", "请求过多，请1分钟后重试。"),
("이 인물을 찾지 못했습니다. 새로고침해 주세요.", "Couldn't find this character. Please refresh.", "この人物が見つかりません。再読み込みしてください。", "Không tìm thấy nhân vật. Tải lại trang.", "找不到该人物，请刷新。"),
("답을 받지 못했습니다. 잠시 뒤 다시 시도해 주세요.", "Couldn't get a reply. Please try again shortly.", "返答を受け取れませんでした。少し後で再試行してください。", "Không nhận được trả lời. Thử lại sau.", "未收到回复，请稍后重试。"),
("판크 명함 AI의 실제 응답입니다.", "This is the PANC card AI's real answer.", "PANC名刺AIの実際の返答です。", "Đây là trả lời thật của AI danh thiếp PANC.", "这是PANC名片AI的真实回答。"),
("AI 응답 · Gemini", "AI reply · Gemini", "AI返答 · Gemini", "Trả lời AI · Gemini", "AI回复 · Gemini"),
("AI 응답 · 인물 설정 기반", "AI reply · from the character setting", "AI返答 · 人物設定ベース", "Trả lời AI · theo thiết lập nhân vật", "AI回复 · 基于人物设定"),
("연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요.", "Couldn't connect. Please try again shortly.", "接続できませんでした。少し後で再試行してください。", "Không kết nối được. Thử lại sau.", "连接失败，请稍后重试。"),
# ── 가족·반려동물 (JS) ─────────────────────────────────
("새 가족 · 반려동물 AI 모델 만들기", "New family / pet AI model", "家族・ペットのAIモデルを作る", "Tạo mô hình AI gia đình/thú cưng", "新建家人/宠物AI模型"),
("부모님·자녀·배우자·친구, 그리고 강아지·고양이 — 10문항 설문이면 그 사람(그 아이)의 AI 모델이 만들어집니다.", "Parents, children, spouse, friends, and dogs or cats — 10 questions create the AI model of that person (that pet).", "両親・子ども・配偶者・友達、そして犬・猫 — 10問のアンケートでその人(その子)のAIモデルができます。", "Bố mẹ, con, vợ/chồng, bạn, cả chó mèo — 10 câu hỏi tạo mô hình AI của người đó (bé đó).", "父母、子女、配偶、朋友，还有狗和猫——10道问卷即可创建那个人（那只宠物）的AI模型。"),
("10문항 중 {n}개 기록 · AI 대화 준비됨", "{n} of 10 answered · ready to talk", "10問中{n}問 記録 · 会話準備OK", "Đã ghi {n}/10 · sẵn sàng trò chuyện", "已填写{n}/10 · 可以对话"),
("설문을 채우면 답이 더 정확해집니다", "Filling the survey makes answers more accurate", "アンケートを埋めると返答がより正確になります", "Điền thêm sẽ chính xác hơn", "填写问卷会让回答更准确"),
("{name} AI 모델과 대화 기록을 이 브라우저에서 지울까요? 되돌릴 수 없습니다.", "Delete {name}'s AI model and chat history from this browser? This can't be undone.", "{name}のAIモデルと会話履歴をこのブラウザから消しますか?元に戻せません。", "Xóa mô hình AI của {name} và lịch sử trò chuyện khỏi trình duyệt? Không thể hoàn tác.", "要从此浏览器删除{name}的AI模型和对话记录吗？无法撤销。"),
("AI 모델을 지웠습니다.", "AI model deleted.", "AIモデルを削除しました。", "Đã xóa mô hình AI.", "已删除AI模型。"),
("이름이나 애칭을 먼저 적어 주세요. 예: 콩이", "Please write the name or nickname first — e.g. Kongi", "まず名前か愛称を書いてください。例:コンイ", "Hãy ghi tên hoặc biệt danh trước — vd: Kongi", "请先写名字或昵称 — 例如：豆豆"),
("이름이나 애칭을 먼저 적어 주세요. 예: 어머니, 준호", "Please write the name or nickname first — e.g. Mother, Junho", "まず名前か愛称を書いてください。例:母、ジュノ", "Hãy ghi tên hoặc biệt danh trước — vd: Mẹ, Junho", "请先写名字或昵称 — 例如：母亲、俊浩"),
("두 항목 이상은 적어 주세요. 말투·추억·좋아하는 것이 답변을 결정합니다.", "Please fill at least two items. Tone, memories and likes shape the answers.", "二項目以上書いてください。口調・思い出・好きなものが返答を決めます。", "Hãy điền ít nhất hai mục. Giọng điệu, kỷ niệm, sở thích quyết định câu trả lời.", "请至少填写两项。语气、回忆和喜好决定回答。"),
("내 서랍(비공개)에 저장했습니다. 이제 대화를 시작합니다.", "Saved to My Drawer (private). Starting the conversation.", "マイ引き出し(非公開)に保存しました。会話を始めます。", "Đã lưu vào Ngăn của tôi (riêng tư). Bắt đầu trò chuyện.", "已保存到我的抽屉（私密）。开始对话。"),
("{name} AI 모델을 내 서랍에 만들었습니다.", "Created {name}'s AI model in My Drawer.", "{name}のAIモデルをマイ引き出しに作りました。", "Đã tạo mô hình AI của {name} trong Ngăn của tôi.", "已在抽屉中创建{name}的AI模型。"),
("{calls}, 나다. 잘 지냈니? {mem} 생각이 나서 나도 한참 앉아 있었어. 오늘은 어땠어?", "{calls}, it's me. Have you been well? I sat a while thinking of {mem}. How was today?", "{calls}、私だよ。元気にしてた?{mem}を思い出して私も長く座ってた。今日はどうだった?", "{calls}, mình đây. Dạo này khỏe không? Ngồi nhớ {mem}. Hôm nay thế nào?", "{calls}，是我。过得好吗？想起{mem}，我也坐了好一会儿。今天怎么样？"),
("나다. 잘 지냈니? {mem} 생각이 나서 나도 한참 앉아 있었어. 오늘은 어땠어?", "It's me. Have you been well? I sat a while thinking of {mem}. How was today?", "私だよ。元気にしてた?{mem}を思い出して長く座ってた。今日はどうだった?", "Mình đây. Khỏe không? Ngồi nhớ {mem}. Hôm nay thế nào?", "是我。过得好吗？想起{mem}，我也坐了好一会儿。今天怎么样？"),
("{name}야. 요즘 바쁘지? {mem} 이야기하면 네 얼굴이 떠올라. 오늘은 좀 어땠어?", "{name}, you must be busy. When {mem} comes up, I see your face. How was today?", "{name}。最近忙しいよね?{mem}の話をすると君の顔が浮かぶ。今日はどうだった?", "{name}, dạo này bận không? Nhắc {mem} là nhớ mặt con. Hôm nay thế nào?", "{name}，最近忙吧？说起{mem}就浮现你的脸。今天怎么样？"),
("{name}이야. {mem} 이야기를 같이 떠올려 보자. 오늘 어떤 하루였어?", "It's {name}. Let's bring back {mem} together. What kind of day was today?", "{name}だよ。{mem}の話を一緒に思い出そう。今日はどんな一日だった?", "Là {name} đây. Cùng nhớ lại {mem} nhé. Hôm nay thế nào?", "我是{name}。一起回想{mem}吧。今天过得怎样？"),
("*천천히 다가와 손끝을 콕 건드린다* 보고 싶었어, {name}! 여기서 계속 네 냄새 맡고 있었어.", "*slowly comes close and taps your fingertip* I missed you, {name}! I've been sniffing for you here.", "*ゆっくり近づいて指先をちょんとつつく* 会いたかったよ、{name}!ずっとここであなたの匂いを嗅いでた。", "*chậm rãi đến gần, chạm nhẹ đầu ngón tay* Nhớ bạn quá, {name}! Mình luôn ngửi thấy mùi của bạn ở đây.", "*慢慢靠近，轻轻碰了碰你的指尖* 好想你，{name}！我一直在这儿闻你的气味。"),
("*꼬리를 세차게 흔들며 달려온다* {name}야! 오늘 어디 갔었어? 나 계속 기다렸어.", "*runs over wagging its tail hard* {name}! Where did you go today? I kept waiting.", "*尻尾を全力で振って駆け寄る* {name}!今日どこ行ってたの?ずっと待ってたよ。", "*vẫy đuôi mạnh chạy tới* {name}! Hôm nay bạn đi đâu? Mình đợi mãi.", "*拼命摇着尾巴跑过来* {name}！今天去哪儿了？我一直等着。"),
("*고개를 갸웃하며 손끝을 콕 건드린다* {name}야, 나 여기 있어. 오늘 어땠어?", "*tilts its head and taps your fingertip* {name}, I'm here. How was today?", "*首をかしげて指先をちょんとつつく* {name}、ここにいるよ。今日どうだった?", "*nghiêng đầu chạm nhẹ ngón tay* {name}, mình ở đây. Hôm nay thế nào?", "*歪着头轻轻碰了碰你的指尖* {name}，我在这儿。今天怎么样？"),
("그 사람(그 아이)의 설정으로 답을 쓰는 중…", "Writing a reply as that person (that pet)…", "その人(その子)の設定で返事を書いています…", "Đang viết trả lời theo thiết lập của người đó (bé đó)…", "正按那个人（那只宠物）的设定写回复…"),
("이 대화는 <b>이 브라우저에만</b> 저장됩니다. AI 답변은 내가 적은 10문항 설문으로 만들고, 서버에는 저장하지 않습니다. 실제 상대에게 전하려면 아래 <b>판크 전달</b>로 초안을 만들어 상대의 확인을 거칩니다.", "This conversation is stored <b>only in this browser</b>. AI replies are built from the 10 questions you wrote and are not stored on the server. To send it to the real person, use <b>Send via PANC</b> below to draft it and wait for their confirmation.", "この会話は<b>このブラウザにのみ</b>保存されます。AIの返答は書いた10問から作り、サーバーには保存しません。実際の相手に伝えるには下の<b>PANCで送る</b>で下書きを作り、相手の確認を経ます。", "Cuộc trò chuyện chỉ lưu <b>trong trình duyệt này</b>. Trả lời AI dựa trên 10 câu bạn viết, không lưu trên máy chủ. Để gửi người thật, dùng <b>Gửi qua PANC</b> bên dưới.", "此对话<b>仅保存在本浏览器</b>。AI回答依据你写的10道问卷生成，不存储在服务器。要传达给真人，请用下方<b>通过PANC发送</b>创建草稿并经对方确认。"),
("지금은 AI에 연결하지 못해 적어 둔 말투로만 답했습니다.", "Couldn't reach the AI, so this reply uses only the tone you wrote down.", "今はAIに接続できず、書いた口調だけで返しました。", "Không kết nối được AI nên chỉ trả lời theo giọng đã ghi.", "暂时连不上AI，只用你写下的语气回答。"),
("{rel} · 내 서랍(비공개) · AI 모델 · 과금 없음", "{rel} · My Drawer (private) · AI model · no charge", "{rel} · マイ引き出し(非公開) · AIモデル · 課金なし", "{rel} · Ngăn của tôi (riêng tư) · mô hình AI · miễn phí", "{rel} · 我的抽屉（私密）· AI模型 · 不计费"),
("가족 · 지인", "Family · friends", "家族・知人", "Gia đình · người quen", "家人 · 熟人"),
]

import json, re, os
base = "/workspace/work/pro-aidodo/assets/lang"
idx = {"en": 1, "ja": 2, "vi": 3, "zh": 4}
for lang, i in idx.items():
    path = os.path.join(base, f"{lang}.js")
    src = open(path, encoding="utf-8").read()
    add = []
    for row in K:
        if len(row) != 5:
            raise SystemExit("bad row: %r" % (row,))
        ko = row[0]; val = row[i]
        key = json.dumps(ko, ensure_ascii=False)
        if re.search(r'^\s*' + re.escape(key) + r'\s*:', src, re.M):
            continue
        add.append(f"  {key}: {json.dumps(val, ensure_ascii=False)},")
    if not add:
        print(lang, "no new"); continue
    cut = src.rstrip()
    assert cut.endswith("};"), path
    cut = cut[:-2].rstrip()
    open(path, "w", encoding="utf-8").write(cut + "\n  /* 2026-12-14 2차 · placeholder·동적 문구 */\n" + "\n".join(add) + "\n};\n")
    print(lang, "added", len(add))
