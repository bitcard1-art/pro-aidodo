# -*- coding: utf-8 -*-
"""pro.aidodo.kr — 내 피클·AI 비서에 PRO 연결 패널 문구를 4개 언어 사전에 추가."""
import io, json, re, sys

ROOT = '/workspace/work/pro-aidodo'

K = [
 "내 피클·AI 비서에 PRO 연결하기",
 "안내문 복사",
 "내 피클·AI 비서에 연결",
 "안내문 복사 한 번 · MCP",
 "아래 안내문을 그대로 복사해 내 피클이나 다른 AI(ChatGPT · Claude)에게 붙여 넣으면, pro.aidodo.kr의 주소·기능·연결 방법(MCP)을 한 번에 이해합니다. 복사는 로그인 없이 됩니다.",
 "대화 시작·가족 보관함 저장·정산은 통합 로그인 후에 열립니다.",
 "안내문 언어",
 "AI 비서에게 줄 연결 안내문",
 "{name} 님 · 통합 로그인 상태입니다. 안내문 복사는 누구나 되고, 대화·보관함·정산은 이 계정에 기록됩니다.",
 "통합 로그인 상태입니다. 안내문 복사는 누구나 되고, 대화·보관함·정산은 이 계정에 기록됩니다.",
 "로그인 체험 중입니다. 안내문 복사는 그대로 되고, 이 브라우저에만 저장되며 실제 결제·전송은 없습니다.",
 "지금은 비로그인(둘러보기)입니다. 안내문 복사는 로그인 없이 되고, 대화 시작·가족 보관함 저장·정산은 통합 로그인 후에 열립니다.",
 "MCP https://api.aidodo.kr/mcp 는 지금도 실제로 열려 있습니다 — 조회 도구는 토큰 없이 응답하고, 내 계정에 쓰는 도구는 위임 토큰이 필요합니다. AI용 사이트 안내문: ",
 "연결 안내문을 복사했습니다. AI 비서 대화창에 그대로 붙여 넣으세요.",
 "자동 복사가 막혔습니다. 열린 상자에서 직접 선택해 복사해 주세요.",
]

T = {
 "en": [
  "Connect PRO to my Pickle · AI assistant",
  "Copy the guide",
  "Connect to my Pickle · AI assistant",
  "One copy · MCP",
  "Copy the guide below and paste it into your Pickle or another AI (ChatGPT · Claude): it learns the pro.aidodo.kr address, features and how to connect (MCP) in one go. Copying needs no login.",
  "Starting chats, saving to the family shelf and settlement open after integrated login.",
  "Guide language",
  "Connection guide to give an AI assistant",
  "{name} · signed in. Anyone can copy the guide; chats, the shelf and settlement are recorded on this account.",
  "Signed in. Anyone can copy the guide; chats, the shelf and settlement are recorded on this account.",
  "Sign-in demo. Copying still works; data stays in this browser and no real payment or sending happens.",
  "You are browsing without login. Copying the guide needs no login; chats, family-shelf saving and settlement open after integrated login.",
  "MCP https://api.aidodo.kr/mcp is live right now — read tools answer without a token; tools that write to your account need a delegation token. Site guide for AI: ",
  "Copied the connection guide. Paste it into your AI assistant chat.",
  "Automatic copy was blocked. Select the text in the box and copy it.",
 ],
 "ja": [
  "マイピクル・AIアシスタントにPROを接続する",
  "案内文をコピー",
  "マイピクル・AIアシスタントに接続",
  "案内文を1回コピー・MCP",
  "下の案内文をそのままコピーして、マイピクルや他のAI（ChatGPT・Claude）に貼り付けると、pro.aidodo.krの住所・機能・接続方法（MCP）を一度に理解します。コピーはログインなしでできます。",
  "会話の開始・家族保管庫への保存・精算は統合ログイン後に開きます。",
  "案内文の言語",
  "AIアシスタントに渡す接続案内文",
  "{name} さん・統合ログイン中です。案内文のコピーは誰でもでき、会話・保管庫・精算はこのアカウントに記録されます。",
  "統合ログイン中です。案内文のコピーは誰でもでき、会話・保管庫・精算はこのアカウントに記録されます。",
  "ログイン体験中です。案内文のコピーはそのままでき、このブラウザにのみ保存され、実際の決済・送信はありません。",
  "現在は未ログイン（閲覧のみ）です。案内文のコピーはログインなしででき、会話の開始・家族保管庫への保存・精算は統合ログイン後に開きます。",
  "MCP https://api.aidodo.kr/mcp は今も実際に開いています — 参照ツールはトークンなしで応答し、自分のアカウントに書き込むツールは委任トークンが必要です。AI向けサイト案内文: ",
  "接続案内文をコピーしました。AIアシスタントのチャットにそのまま貼り付けてください。",
  "自動コピーがブロックされました。開いた枠内で直接選択してコピーしてください。",
 ],
 "vi": [
  "Kết nối PRO với Pickle · trợ lý AI của tôi",
  "Sao chép hướng dẫn",
  "Kết nối với Pickle · trợ lý AI",
  "Sao chép một lần · MCP",
  "Sao chép nguyên văn hướng dẫn bên dưới rồi dán vào Pickle hoặc AI khác (ChatGPT · Claude): nó hiểu ngay địa chỉ, tính năng và cách kết nối (MCP) của pro.aidodo.kr. Việc sao chép không cần đăng nhập.",
  "Bắt đầu trò chuyện, lưu vào tủ gia đình và quyết toán mở sau khi đăng nhập tích hợp.",
  "Ngôn ngữ hướng dẫn",
  "Hướng dẫn kết nối để đưa cho trợ lý AI",
  "{name} · đã đăng nhập tích hợp. Ai cũng sao chép được hướng dẫn; hội thoại, tủ gia đình và quyết toán ghi vào tài khoản này.",
  "Đã đăng nhập tích hợp. Ai cũng sao chép được hướng dẫn; hội thoại, tủ gia đình và quyết toán ghi vào tài khoản này.",
  "Đang dùng thử đăng nhập. Sao chép vẫn chạy; dữ liệu chỉ ở trình duyệt này, không thanh toán hay gửi thật.",
  "Hiện chưa đăng nhập (chỉ xem). Sao chép hướng dẫn không cần đăng nhập; bắt đầu trò chuyện, lưu tủ gia đình và quyết toán mở sau khi đăng nhập tích hợp.",
  "MCP https://api.aidodo.kr/mcp hiện vẫn mở thật — công cụ tra cứu trả lời không cần token; công cụ ghi vào tài khoản cần token ủy quyền. Hướng dẫn cho AI: ",
  "Đã sao chép hướng dẫn kết nối. Dán nguyên văn vào khung chat của trợ lý AI.",
  "Sao chép tự động bị chặn. Hãy chọn trực tiếp trong khung đang mở và sao chép.",
 ],
 "zh": [
  "把我的 Pickle・AI 助手连接到 PRO",
  "复制说明",
  "连接到我的 Pickle・AI 助手",
  "一次复制・MCP",
  "把下面的说明原样复制，粘贴到我的 Pickle 或其他 AI（ChatGPT・Claude）里，就能一次理解 pro.aidodo.kr 的地址、功能和连接方法（MCP）。复制无需登录。",
  "开始对话、保存到家庭保管箱、结算需在统一登录后开启。",
  "说明语言",
  "交给 AI 助手的连接说明",
  "{name} ・已统一登录。任何人都能复制说明；对话、保管箱和结算记入此账户。",
  "已统一登录。任何人都能复制说明；对话、保管箱和结算记入此账户。",
  "登录体验中。说明仍可复制，只保存在此浏览器，不会真实支付或发送。",
  "目前未登录（仅浏览）。复制说明无需登录；开始对话、保存家庭保管箱和结算需统一登录后开启。",
  "MCP https://api.aidodo.kr/mcp 现在真实开放 — 查询工具无需令牌即可响应，写入自己账户的工具需要委托令牌。给 AI 的站点说明：",
  "已复制连接说明。请原样粘贴到 AI 助手对话框。",
  "自动复制被阻止。请在打开的框中手动选择并复制。",
 ],
}

for lang in ('en', 'ja', 'vi', 'zh'):
    vals = T[lang]
    assert len(vals) == len(K), (lang, len(vals), len(K))
    p = f'{ROOT}/assets/lang/{lang}.js'
    s = io.open(p, encoding='utf-8').read()
    add = []
    for key, val in zip(K, vals):
        if ('"' + key + '":') in s:
            continue
        add.append('  ' + json.dumps(key, ensure_ascii=False) + ': ' + json.dumps(val, ensure_ascii=False) + ',')
    if not add:
        print(lang, 'no change')
        continue
    idx = s.rstrip().rfind('};')
    s = s[:idx] + '\n'.join(add) + '\n' + s[idx:]
    io.open(p, 'w', encoding='utf-8').write(s)
    print(lang, 'added', len(add))
