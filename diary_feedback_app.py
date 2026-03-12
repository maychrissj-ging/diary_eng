import streamlit as st
import google.generativeai as genai
import json
from datetime import date

# ── 페이지 설정 ──────────────────────────────────────────
st.set_page_config(
    page_title="영어 일기 피드백",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── 스타일 ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&family=Merriweather:ital,wght@0,300;0,400;1,300&display=swap');

/* 전체 배경 */
.stApp { background-color: #f0f4f8; }
[data-testid="stAppViewContainer"] { background-color: #f0f4f8; }

/* 헤더 */
.app-header {
    background: linear-gradient(135deg, #1e3a5f 0%, #2d6a9f 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    color: white;
    display: flex;
    align-items: center;
    gap: 1.2rem;
    box-shadow: 0 4px 20px rgba(30,58,95,0.25);
}
.header-emoji { font-size: 2.8rem; }
.header-title {
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
    margin: 0;
    color: white;
}
.header-sub {
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 0.9rem;
    color: rgba(255,255,255,0.75);
    margin: 0.2rem 0 0;
}

/* 카드 */
.panel {
    background: white;
    border-radius: 14px;
    padding: 1.6rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    height: 100%;
}
.panel-title {
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #1e3a5f;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding-bottom: 0.7rem;
    border-bottom: 2px solid #e8f0fa;
}

/* 점수 카드 */
.score-card {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    color: white;
    display: flex;
    align-items: center;
    gap: 1.2rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 15px rgba(30,58,95,0.2);
}
.score-circle {
    width: 72px; height: 72px;
    border-radius: 50%;
    border: 3px solid rgba(255,255,255,0.4);
    background: rgba(255,255,255,0.12);
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    flex-shrink: 0;
}
.score-num { font-size: 1.8rem; font-weight: 700; line-height: 1; }
.score-denom { font-size: 0.62rem; color: rgba(255,255,255,0.6); }
.score-comment { font-size: 0.88rem; line-height: 1.6; color: rgba(255,255,255,0.9); }
.score-label { font-size: 0.68rem; letter-spacing: 1.5px; text-transform: uppercase;
               color: rgba(255,255,255,0.5); margin-bottom: 0.3rem; }

/* 피드백 아이템 */
.fb-item {
    border-radius: 10px;
    margin-bottom: 0.9rem;
    overflow: hidden;
    border: 1px solid;
}
.fb-item.error   { border-color: #fbc8c8; }
.fb-item.improve { border-color: #b8dfc8; }
.fb-item.vocab   { border-color: #c0cef0; }
.fb-item.praise  { border-color: #f0dca0; }

.fb-head {
    padding: 0.45rem 0.9rem;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    font-family: 'Noto Sans KR', sans-serif;
}
.fb-item.error   .fb-head { background: #fde8e8; color: #c0392b; }
.fb-item.improve .fb-head { background: #e0f5ec; color: #1e8449; }
.fb-item.vocab   .fb-head { background: #e0e8f8; color: #2054b8; }
.fb-item.praise  .fb-head { background: #fef5dc; color: #9a7010; }

.fb-body { padding: 0.8rem 0.9rem; background: #fdfeff; }

.fb-original {
    font-family: 'Merriweather', serif;
    font-size: 0.92rem;
    color: #c0392b;
    text-decoration: line-through;
    margin-bottom: 0.3rem;
}
.fb-corrected {
    font-family: 'Merriweather', serif;
    font-size: 0.92rem;
    color: #1e8449;
    font-weight: 400;
    margin-bottom: 0.3rem;
}
.fb-improved {
    font-family: 'Merriweather', serif;
    font-size: 0.92rem;
    color: #2054b8;
    margin-bottom: 0.3rem;
}
.fb-explanation {
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 0.78rem;
    color: #5a6a7a;
    line-height: 1.55;
    padding-top: 0.4rem;
    border-top: 1px solid rgba(0,0,0,0.05);
    margin-top: 0.3rem;
}
.alt-chip {
    display: inline-block;
    background: #e8eef8;
    color: #2054b8;
    border: 1px solid #c0cef0;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    margin: 2px 3px 2px 0;
    font-family: monospace;
}
.praise-text {
    font-family: 'Merriweather', serif;
    font-size: 0.92rem;
    font-style: italic;
    color: #6a5010;
    line-height: 1.6;
}
.corrected-box {
    font-family: 'Merriweather', serif;
    font-size: 0.94rem;
    line-height: 2rem;
    color: #1a2a3a;
    background: #f8faff;
    border: 1px dashed #a0b8d8;
    border-radius: 8px;
    padding: 1.2rem;
    white-space: pre-wrap;
}
.empty-state {
    text-align: center;
    padding: 3rem 1.5rem;
    color: #8a9ab0;
}
.empty-icon { font-size: 3rem; margin-bottom: 0.8rem; }
.empty-title {
    font-family: 'Noto Sans KR', sans-serif;
    font-size: 1rem;
    font-weight: 500;
    color: #6a7a8a;
    margin-bottom: 0.4rem;
}
.empty-desc { font-size: 0.82rem; line-height: 1.6; }
.feature-row { display: flex; flex-wrap: wrap; gap: 0.4rem; justify-content: center; margin-top: 1rem; }
.feature-chip {
    background: #e8f0fa;
    color: #2d6a9f;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.75rem;
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 500;
}
.stat-row {
    display: flex;
    gap: 0.8rem;
    margin-bottom: 1rem;
    flex-wrap: wrap;
}
.stat-chip {
    flex: 1;
    min-width: 70px;
    background: #f0f4f8;
    border-radius: 8px;
    padding: 0.6rem 0.5rem;
    text-align: center;
}
.stat-num { font-size: 1.3rem; font-weight: 700; }
.stat-label { font-size: 0.68rem; color: #6a7a8a; font-family: 'Noto Sans KR', sans-serif; }
.red  { color: #c0392b; }
.green{ color: #1e8449; }
.blue { color: #2054b8; }
.gold { color: #9a7010; }

/* 버튼 커스텀 */
.stButton > button {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.5rem !important;
    font-family: 'Noto Sans KR', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    width: 100% !important;
    transition: all 0.2s !important;
    box-shadow: 0 3px 12px rgba(30,58,95,0.25) !important;
}
.stButton > button:hover {
    opacity: 0.92 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 5px 18px rgba(30,58,95,0.35) !important;
}

/* textarea */
.stTextArea textarea {
    font-family: 'Merriweather', serif !important;
    font-size: 0.95rem !important;
    line-height: 1.85 !important;
    border-radius: 10px !important;
    border: 1.5px solid #d0dcea !important;
    background: #fdfeff !important;
    color: #1a2a3a !important;
}
.stTextArea textarea:focus {
    border-color: #2d6a9f !important;
    box-shadow: 0 0 0 3px rgba(45,106,159,0.1) !important;
}

/* 탭 */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.3rem;
    background: #f0f4f8;
    border-radius: 10px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    font-family: 'Noto Sans KR', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: white !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.1) !important;
}

/* word count badge */
.wc-badge {
    display: inline-block;
    background: #e8f0fa;
    color: #2d6a9f;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.75rem;
    font-family: 'Noto Sans KR', sans-serif;
    font-weight: 500;
    margin-left: 0.5rem;
}

/* 구분선 */
hr { border: none; border-top: 1px solid #e0eaf5; margin: 1rem 0; }
</style>
""", unsafe_allow_html=True)


# ── 함수 ─────────────────────────────────────────────────

def get_word_count(text: str) -> int:
    return len(text.strip().split()) if text.strip() else 0


def analyze_diary(diary_text: str, api_key: str) -> dict:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""You are an expert English writing coach specializing in diary/journal writing.
Analyze the English diary entry below and provide structured feedback.
Respond with ONLY a raw JSON object — no markdown, no code fences, no explanation.

Diary Entry:
---
{diary_text}
---

Return exactly this JSON structure:
{{
  "overall_score": <integer 1-100>,
  "overall_comment": "<2-3 sentence overall assessment in Korean>",
  "grammar_errors": [
    {{"original": "<exact wrong text>", "corrected": "<fixed version>", "explanation": "<Korean explanation>"}}
  ],
  "style_improvements": [
    {{"original": "<original phrasing>", "improved": "<better phrasing>", "explanation": "<Korean explanation>"}}
  ],
  "vocabulary_suggestions": [
    {{"word": "<used word/phrase>", "alternatives": ["<better1>", "<better2>"], "explanation": "<Korean explanation>"}}
  ],
  "good_points": ["<Korean praise point>"],
  "corrected_diary": "<full diary with all corrections applied>"
}}"""

    response = model.generate_content(prompt)
    raw = response.text.strip()
    # 마크다운 펜스 제거
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1].lstrip("json").strip() if len(parts) > 1 else raw
    return json.loads(raw)


def render_grammar(errors):
    if not errors:
        st.success("🎉 문법 오류가 없어요! 정말 훌륭합니다.")
        return
    for e in errors:
        st.markdown(f"""
        <div class="fb-item error">
            <div class="fb-head">❌ Grammar Error</div>
            <div class="fb-body">
                <div class="fb-original">{e.get('original','')}</div>
                <div class="fb-corrected">✓ &nbsp;{e.get('corrected','')}</div>
                <div class="fb-explanation">💡 {e.get('explanation','')}</div>
            </div>
        </div>""", unsafe_allow_html=True)


def render_style(improvements):
    if not improvements:
        st.success("👏 표현이 자연스러워요! 잘 쓰셨습니다.")
        return
    for s in improvements:
        st.markdown(f"""
        <div class="fb-item improve">
            <div class="fb-head">✨ Style Improvement</div>
            <div class="fb-body">
                <div class="fb-original" style="text-decoration:none;color:#5a6a7a;">{s.get('original','')}</div>
                <div class="fb-improved">→ &nbsp;{s.get('improved','')}</div>
                <div class="fb-explanation">💡 {s.get('explanation','')}</div>
            </div>
        </div>""", unsafe_allow_html=True)


def render_vocab(vocab):
    if not vocab:
        st.success("💪 어휘 선택이 좋아요!")
        return
    for v in vocab:
        alts_html = "".join(f'<span class="alt-chip">{a}</span>' for a in v.get("alternatives", []))
        st.markdown(f"""
        <div class="fb-item vocab">
            <div class="fb-head">📚 Vocabulary</div>
            <div class="fb-body">
                <div style="font-size:0.9rem;margin-bottom:0.35rem;">
                    📌 &nbsp;<strong>'{v.get('word','')}'</strong> 대신:
                </div>
                <div>{alts_html}</div>
                <div class="fb-explanation">💡 {v.get('explanation','')}</div>
            </div>
        </div>""", unsafe_allow_html=True)


def render_praise(points):
    if not points:
        st.info("분석 결과에 칭찬 항목이 없어요.")
        return
    for p in points:
        st.markdown(f"""
        <div class="fb-item praise">
            <div class="fb-head">⭐ Well Done</div>
            <div class="fb-body">
                <div class="praise-text">{p}</div>
            </div>
        </div>""", unsafe_allow_html=True)


# ── 세션 초기화 ───────────────────────────────────────────
if "feedback" not in st.session_state:
    st.session_state.feedback = None
if "analyzed_text" not in st.session_state:
    st.session_state.analyzed_text = ""


# ── 헤더 ─────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div class="header-emoji">📖</div>
    <div>
        <div class="header-title">영어 일기 피드백</div>
        <div class="header-sub">AI가 문법 오류와 표현을 분석하고 교정해 드립니다</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ── API 키: st.secrets에서 읽기 ───────────────────────────
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = None

if not api_key:
    st.error("⚠️ Streamlit Cloud의 Secrets에 GEMINI_API_KEY가 설정되지 않았습니다.")
    st.stop()

# ── 사이드바: 앱 정보 ─────────────────────────────────────
with st.sidebar:
    st.markdown("### 📖 영어 일기 피드백")
    st.markdown("---")
    st.markdown("**분석 항목**")
    st.markdown("""
- 🔴 문법 오류 교정
- 🟢 어색한 표현 개선
- 🔵 어휘 향상 제안
- ⭐ 잘한 점 칭찬
- ✅ 전체 교정본 제공
""")
    st.markdown("---")
    st.markdown("Powered by **Gemini 2.5 Flash**")


# ── 메인 레이아웃 ─────────────────────────────────────────
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="panel-title">✍️ 오늘의 일기</div>', unsafe_allow_html=True)

    diary_date = st.date_input("날짜", value=date.today(), label_visibility="collapsed")

    diary_text = st.text_area(
        label="일기 내용",
        label_visibility="collapsed",
        placeholder=(
            "Today was a really good day. I went to the park with my friend "
            "and we talked about many things. The weather was so beautiful and "
            "I feel very happy...\n\n"
            "✏️ 자유롭게 영어 일기를 써보세요. 완벽하지 않아도 괜찮아요!"
        ),
        height=380,
        key="diary_input"
    )

    wc = get_word_count(diary_text)
    col_wc, col_date = st.columns([1, 1])
    with col_wc:
        st.markdown(f'<span class="wc-badge">📝 {wc} words</span>', unsafe_allow_html=True)
    with col_date:
        st.markdown(f'<span class="wc-badge">📅 {diary_date.strftime("%Y년 %m월 %d일")}</span>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🔍 AI 피드백 받기", use_container_width=True):
        if not diary_text.strip():
            st.error("⚠️ 일기 내용을 입력해주세요.")
        elif wc < 8:
            st.warning("⚠️ 조금 더 길게 작성해주세요 (최소 8단어 이상).")
        else:
            with st.spinner("🤖 AI가 일기를 분석하고 있어요..."):
                try:
                    result = analyze_diary(diary_text, api_key)
                    st.session_state.feedback = result
                    st.session_state.analyzed_text = diary_text
                    st.rerun()
                except json.JSONDecodeError:
                    st.error("❌ 응답 파싱 오류가 발생했어요. 다시 시도해주세요.")
                except Exception as e:
                    st.error(f"❌ 오류: {str(e)}")


# ── 오른쪽: 피드백 ────────────────────────────────────────
with col_right:
    st.markdown('<div class="panel-title">💬 AI 피드백</div>', unsafe_allow_html=True)

    fb = st.session_state.feedback

    if fb is None:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🪶</div>
            <div class="empty-title">왼쪽에 영어 일기를 작성하고<br>피드백 받기 버튼을 눌러보세요</div>
            <div class="empty-desc">문법, 표현, 어휘까지<br>꼼꼼하게 분석해 드려요</div>
            <div class="feature-row">
                <span class="feature-chip">문법 교정</span>
                <span class="feature-chip">표현 개선</span>
                <span class="feature-chip">어휘 제안</span>
                <span class="feature-chip">교정본 제공</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # 점수 카드
        score = fb.get("overall_score", 0)
        comment = fb.get("overall_comment", "")
        st.markdown(f"""
        <div class="score-card">
            <div class="score-circle">
                <div class="score-num">{score}</div>
                <div class="score-denom">/ 100</div>
            </div>
            <div class="score-text">
                <div class="score-label">Overall Score</div>
                <div class="score-comment">{comment}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # 통계 요약
        g_cnt = len(fb.get("grammar_errors", []))
        s_cnt = len(fb.get("style_improvements", []))
        v_cnt = len(fb.get("vocabulary_suggestions", []))
        p_cnt = len(fb.get("good_points", []))
        st.markdown(f"""
        <div class="stat-row">
            <div class="stat-chip"><div class="stat-num red">{g_cnt}</div><div class="stat-label">문법 오류</div></div>
            <div class="stat-chip"><div class="stat-num green">{s_cnt}</div><div class="stat-label">표현 개선</div></div>
            <div class="stat-chip"><div class="stat-num blue">{v_cnt}</div><div class="stat-label">어휘 제안</div></div>
            <div class="stat-chip"><div class="stat-num gold">{p_cnt}</div><div class="stat-label">잘한 점</div></div>
        </div>
        """, unsafe_allow_html=True)

        # 탭
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            f"🔴 문법 ({g_cnt})",
            f"🟢 표현 ({s_cnt})",
            f"🔵 어휘 ({v_cnt})",
            f"⭐ 잘한점 ({p_cnt})",
            "✅ 교정본"
        ])

        with tab1:
            render_grammar(fb.get("grammar_errors", []))

        with tab2:
            render_style(fb.get("style_improvements", []))

        with tab3:
            render_vocab(fb.get("vocabulary_suggestions", []))

        with tab4:
            render_praise(fb.get("good_points", []))

        with tab5:
            corrected = fb.get("corrected_diary", "")
            st.markdown(
                '<p style="font-size:0.8rem;color:#6a7a8a;margin-bottom:0.6rem;">'
                '모든 수정사항이 반영된 일기입니다:</p>',
                unsafe_allow_html=True
            )
            st.markdown(
                f'<div class="corrected-box">{corrected}</div>',
                unsafe_allow_html=True
            )
            st.download_button(
                "📥 교정본 다운로드",
                data=corrected,
                file_name=f"corrected_diary_{date.today()}.txt",
                mime="text/plain",
                use_container_width=True
            )

        # 다시 분석 버튼
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 새 일기 분석하기", use_container_width=True):
            st.session_state.feedback = None
            st.session_state.analyzed_text = ""
            st.rerun()
