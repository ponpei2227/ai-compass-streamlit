import streamlit as st
import time
import pandas as pd
import plotly.graph_objects as go

# --- ページ設定 ---
st.set_page_config(
    page_title="AIコンパス 2026",
    page_icon="🧭",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- カスタムCSS ---
st.markdown("""
<style>
.stProgress > div > div > div > div {
    background-color: #6366f1;
}
h1, h2, h3 {
    text-align: center;
}
.result-card {
    background-color: #f8fafc;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}
.Catchphrase {
    color: #475569;
    font-style: italic;
    text-align: center;
    margin-bottom: 20px;
}
.rank-card {
    padding: 15px;
    background-color: #ffffff;
    border-left: 5px solid #6366f1;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    margin-bottom: 10px;
}
.security-alert {
    background-color: #fef2f2;
    border: 1px solid #fecaca;
    padding: 20px;
    border-radius: 12px;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)

# --- データ定義 ---

QUESTIONS = [
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIに一番手伝ってほしいことは？",
        "options": [
            {"target": "ChatGPT", "text": "新しいアイデア出しや、壁打ちの相手"},
            {"target": "Gemini", "text": "大量の資料や長時間の動画のまとめ"},
            {"target": "Claude", "text": "ブログ執筆や、正確なプログラミング"},
            {"target": "Manus", "text": "ネットでの調べ物や予約作業の「代行」"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIとどうやってやり取りしたい？",
        "options": [
            {"target": "ChatGPT", "text": "スマホから声で楽しく会話したい"},
            {"target": "Gemini", "text": "箇条書きでテキパキと効率よく"},
            {"target": "Claude", "text": "丁寧な指示を出して、完璧な答えを待つ"},
            {"target": "Manus", "text": "「〇〇しておいて」と丸投げして放置"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "普段、パソコンやスマホでよく使うものは？",
        "options": [
            {"target": "ChatGPT", "text": "色々なアプリを気分で使い分ける"},
            {"target": "Gemini", "text": "GoogleドライブやGmail、YouTube"},
            {"target": "Claude", "text": "Wordやメモ帳、プログラミング画面"},
            {"target": "Manus", "text": "ブラウザを開いて色々なサイトを見る"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIに読み込ませたい情報の量は？",
        "options": [
            {"target": "ChatGPT", "text": "ちょっとした悩みや、数行の質問"},
            {"target": "Gemini", "text": "何百ページもあるPDFや、長い会議の動画"},
            {"target": "Claude", "text": "複雑なマニュアルや、長いプログラム"},
            {"target": "Manus", "text": "とにかく色々なWebサイトのURL"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIが「間違えた」ときのあなたの反応は？",
        "options": [
            {"target": "ChatGPT", "text": "「まあ、人間みたいで面白いか」と許せる"},
            {"target": "Gemini", "text": "「情報の出どころ（ソース）」があればOK"},
            {"target": "Claude", "text": "「ミスは困る。論理的に正しくあってほしい」"},
            {"target": "Manus", "text": "「途中のミスはどうでもいい、結果を出して」"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIの「性格」に例えるならどれが好き？",
        "options": [
            {"target": "ChatGPT", "text": "ユーモアがあって親しみやすい親友"},
            {"target": "Gemini", "text": "とにかく記憶力が良くて真面目な図書館員"},
            {"target": "Claude", "text": "表現力が豊かで、几帳面な職人"},
            {"target": "Manus", "text": "無口だけど、言われた作業を黙々とこなす秘書"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "あなたにとっての理想のゴールは？",
        "options": [
            {"target": "ChatGPT", "text": "AIと一緒に楽しく新しいものを創り出す"},
            {"target": "Gemini", "text": "仕事の情報を一瞬で整理して見やすくする"},
            {"target": "Claude", "text": "自分の能力では作れないレベルの作品を完成させる"},
            {"target": "Manus", "text": "面倒な作業をAIにやらせて、自分は休む"},
        ]
    },
    {
        "category": "基本の用途とプレイスタイル",
        "text": "AIに「画面」を見せるなら？",
        "options": [
            {"target": "ChatGPT", "text": "景色や物を見て説明して"},
            {"target": "Gemini", "text": "資料のスライドを読んで"},
            {"target": "Claude", "text": "画面上のコードを見て"},
            {"target": "Manus", "text": "画面を直接操作してほしい"},
        ]
    },
    {
        "category": "コストとシステム",
        "text": "料金の支払い方、どれが理想？",
        "options": [
            {"target": "ChatGPT", "text": "月額3,000円程度で「使い放題」が安心"},
            {"target": "Gemini", "text": "Googleの容量追加など、他の特典も欲しい"},
            {"target": "Claude", "text": "多少高くても「最高性能」なら納得できる"},
            {"target": "Manus", "text": "「1タスク完了ごとに数十円」の成果報酬型"},
        ]
    },
    {
        "category": "コストとシステム",
        "text": "「制限」についてどう考える？",
        "options": [
            {"target": "ChatGPT", "text": "混雑時に少し待たされるのは我慢できる"},
            {"target": "Gemini", "text": "制限は嫌。大量のデータを一気に処理したい"},
            {"target": "Claude", "text": "回数制限があっても、1回の質が高い方がいい"},
            {"target": "Manus", "text": "制限より「確実に作業が終わるか」が重要"},
        ]
    },
    {
        "category": "コストとシステム",
        "text": "予算の考え方は？",
        "options": [
            {"target": "ChatGPT", "text": "趣味や教養への「自己投資」"},
            {"target": "Gemini", "text": "仕事のツール代＋クラウド保存代"},
            {"target": "Claude", "text": "専門家を一人雇うよりは「安い」"},
            {"target": "Manus", "text": "自分の時給を考えて「時間を買う」代金"},
        ]
    },
    {
        "category": "セキュリティーとプライバシー",
        "text": "入力したデータの「その後」をどうしたい？",
        "options": [
            {"target": "ChatGPT", "text": "学習に使われても、賢くなるなら構わない"},
            {"target": "Gemini", "text": "巨大企業の強力な防壁で守ってほしい"},
            {"target": "Claude", "text": "1ミリも学習に使われず、即座に消してほしい"},
            {"target": "Manus", "text": "自分の代わりにパスワードを入力してほしい"},
        ]
    },
    {
        "category": "セキュリティーとプライバシー",
        "text": "AIに「個人的な情報」をどこまで教える？",
        "options": [
            {"target": "ChatGPT", "text": "趣味や悩みなど、自分の内面を知ってほしい"},
            {"target": "Gemini", "text": "仕事の機密やスケジュールを全て任せたい"},
            {"target": "Claude", "text": "創作物や機密文書など、著作権を守りたいもの"},
            {"target": "Manus", "text": "銀行やSNSのログイン情報など、実務に必要なもの"},
        ]
    },
    {
        "category": "セキュリティーとプライバシー",
        "text": "AIの「安全性」に何を一番求めている？",
        "options": [
            {"target": "ChatGPT", "text": "差別や攻撃的な発言をしない優しさ"},
            {"target": "Gemini", "text": "企業としての公的な認証やコンプライアンス"},
            {"target": "Claude", "text": "倫理観がプログラムされた「正義感」の強さ"},
            {"target": "Manus", "text": "自分の指示以外の勝手な行動をしない制御力"},
        ]
    }
]

RESULTS_INFO = {
    "ChatGPT": {
        "name": "ChatGPT (チャットジーピーティー)",
        "catchphrase": "万能なクリエイティブ・パートナー",
        "description": "話し相手から動画制作まで。万能で親しみやすいパートナー！意図をふんわり汲み取る能力において右に出るものはいません。",
        "strengths": "AIと楽しくやり取りしながら、新しいアイデアを形にしたい方にぴったり。",
        "weaknesses": "おしゃべりが上手な分、もっともらしい嘘（ハルシネーション）を語ることも。",
        "cost": "月額定額制（約20ドル〜）でほぼ使い放題。",
        "security": "「Private Mode 2.0」により学習への利用オフ設定が可能。デフォルト設定の確認は必須。",
        "radar": [3, 3, 5, 3, 4], # [保護, 自由, 創造, 論理, 効率]
        "advice": ["機密情報を入力する際は学習オフ設定を確認", "出力の事実確認を怠らない", "生体認証ロックを活用する"],
        "color": "#10A37F"
    },
    "Gemini": {
        "name": "Gemini (ジェミニ)",
        "catchphrase": "最強のビジネス図書館員",
        "description": "Googleの全情報を操り、あなたの仕事を半減させる「最強のビジネス図書館員」。圧倒的な処理能力を持ちます。",
        "strengths": "GoogleドライブやGmailのデータを文脈として理解。仕事や勉強の時短に最適です。",
        "weaknesses": "真面目で論理的なため、文章が少し優等生すぎて事務的だと感じることがあります。",
        "cost": "月額約3,000円。Googleドライブ容量等とセットでお得。",
        "security": "「Google Sovereign Cloud」で守られ、一般モデルの学習へは利用されません。",
        "radar": [4, 2, 3, 4, 5],
        "advice": ["Googleアカウントの2段階認証を必ず有効化する", "アプリへの権限付与を最小限に留める", "プライベート用と仕事用アカウントを分ける"],
        "color": "#4285F4"
    },
    "Claude": {
        "name": "Claude (クロード)",
        "catchphrase": "天才職人・エンジニア",
        "description": "ミスを嫌い、完璧な成果物を生み出す美しき「天才職人・エンジニア」。Artifacts機能によるプレビューも強力です。",
        "strengths": "ミスの許されない文章の執筆や、プログラミングなどの知的作業の手伝いに圧倒的におすすめ。",
        "weaknesses": "チャット画面の中での知的作業に特化しており、物理的・自律的なアクションは起こせません。",
        "cost": "「量より質」の体系。使った分だけのAPIや、時間単価で考えると非常に「安い」です。",
        "security": "学習に一切使用しないと公言しており、著作権保護や機密保持において最も高い信頼を得ています。",
        "radar": [5, 1, 4, 5, 4],
        "advice": ["機密性の高い業務データは優先的にClaudeを使用する", "APIキーの漏洩に気をつける", "長文プロンプトの再利用で効率を高める"],
        "color": "#D97757"
    },
    "Manus": {
        "name": "Manus (マヌス)",
        "catchphrase": "自律型デジタルエージェント",
        "description": "あなたの代わりにマウスを動かし、作業を完遂する「自律型デジタルエージェント」です。",
        "strengths": "「この面倒な作業を誰か代わりにやってくれ！」と願う人に最適。寝ている間に作業を終わらせます。",
        "weaknesses": "アイデア出しや人生相談など、自律行動に関係ないクリエイティブ作業は畑違いです。",
        "cost": "タスクごとの成果報酬型（数十円〜）。自分の時給を考えれば圧倒的なコスパです。",
        "security": "エージェントログで後から操作を確認可能。重要な際はスマホへの通知で許可を行います。",
        "radar": [4, 5, 1, 3, 5],
        "advice": ["無制限の決済権限を与えず、常に人間が最終確認を行う", "エージェント・ログを定期的に確認する", "銀行など重要サイトのパスワードは都度入力で運用する"],
        "color": "#00D1FF"
    }
}

# --- セッションステート初期化 ---
if 'state' not in st.session_state:
    st.session_state.state = 'start'
if 'scores' not in st.session_state:
    st.session_state.scores = {"ChatGPT": 0, "Gemini": 0, "Claude": 0, "Manus": 0}
if 'current_q' not in st.session_state:
    st.session_state.current_q = 0

# --- 関数 ---
def reset():
    st.session_state.state = 'start'
    st.session_state.scores = {"ChatGPT": 0, "Gemini": 0, "Claude": 0, "Manus": 0}
    st.session_state.current_q = 0

def answer(target):
    st.session_state.scores[target] += 1
    if st.session_state.current_q + 1 < len(QUESTIONS):
        st.session_state.current_q += 1
    else:
        st.session_state.state = 'loading'

# --- 画面描画 ---
st.title("🧭 AIコンパス 2026")

if st.session_state.state != 'start':
    if st.button("🏠 ホームに戻る"):
        reset()
        st.rerun()

st.divider()

if st.session_state.state == 'start':
    st.markdown("### あなたの『やりたいこと』を最速で叶える相棒を見つけよう")
    st.write("日常の悩みや働き方について、全14問のに回答してください。直感や理想に一番近いものを選ぶと、あなたに最適なAIパートナーをご提案します。")
    st.write("")
    if st.button("診断をスタートする", use_container_width=True, type="primary"):
        st.session_state.state = 'playing'
        st.rerun()

elif st.session_state.state == 'playing':
    idx = st.session_state.current_q
    q = QUESTIONS[idx]
    
    st.progress((idx) / len(QUESTIONS))
    st.caption(f"質問 {idx + 1} / {len(QUESTIONS)} - {q['category']}")
    
    st.markdown(f"## {q['text']}")
    st.write("")
    
    for i, opt in enumerate(q['options']):
        if st.button(opt['text'], key=f"btn_{idx}_{i}", use_container_width=True):
            answer(opt['target'])
            st.rerun()

elif st.session_state.state == 'loading':
    with st.spinner('あなたの回答を分析中... 最適なAIパートナーを探しています...'):
        time.sleep(2)  # ローディング演出
        st.session_state.state = 'result'
        st.rerun()

elif st.session_state.state == 'result':
    # 結果の集計とソート
    scores = st.session_state.scores
    sorted_ais = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    top_ai_key = sorted_ais[0][0]
    top_score = sorted_ais[0][1]
    top_percentage = int((top_score / len(QUESTIONS)) * 100)
    
    info = RESULTS_INFO[top_ai_key]
    
    # 👑トップの結果
    st.markdown("<h3 style='text-align: center; color:#64748b;'>あなたにぴったりの相棒は...</h3>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align: center; color: {info['color']}; font-size: 3rem;'>{info['name']}</h1>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align: center;'>おすすめ度: {top_percentage}%</h3>", unsafe_allow_html=True)
    st.markdown(f"<div class='Catchphrase'>「{info['catchphrase']}」</div>", unsafe_allow_html=True)
    
    # 詳細コンテンツ
    st.markdown(f"<div class='result-card'>{info['description']}</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.success("**✅ 強み**\n\n" + info['strengths'])
        st.warning("**⚠️ 注意点**\n\n" + info['weaknesses'])
        st.info("**💰 コスト**\n\n" + info['cost'])
        
    with col2:
        # レーダーチャートの描画
        categories = ['データ保護', '行動の自由度', 'クリエイティブ', '論理性', '効率性']
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
              r=info['radar'] + [info['radar'][0]], # 閉じるため最後に最初を追加
              theta=categories + [categories[0]],
              fill='toself',
              name=info['name'],
              marker=dict(color=info['color'])
        ))
        fig.update_layout(
          polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
          showlegend=False,
          margin=dict(l=20, r=20, t=20, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)

    # セキュリティアドバイス
    st.markdown("<div class='security-alert'>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='color:#b91c1c; margin-top:0;'>🛡️ セキュリティー・アドバイス</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:#7f1d1d'>このAIを安全に使うための3つのアドバイス:</p>", unsafe_allow_html=True)
    for adv in info['advice']:
        st.markdown(f"- <span style='color:#991b1b;'>{adv}</span>", unsafe_allow_html=True)
    st.markdown("</div><br/>", unsafe_allow_html=True)

    # ランキング
    st.header("🏆 総合ランキング")
    for idx, (ai_key, score) in enumerate(sorted_ais):
        if idx == 0: continue
        percentage = int((score / len(QUESTIONS)) * 100)
        cinfo = RESULTS_INFO[ai_key]
        st.markdown(f"""
        <div class='rank-card' style='border-left-color: {cinfo['color']};'>
            <h4>{idx+1}位: {cinfo['name']} <span style='font-size: 0.9em; font-weight: normal; color: #64748b;'>({percentage}%)</span></h4>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    if st.button("もう一度診断する", use_container_width=True, type="primary"):
        reset()
        st.rerun()
