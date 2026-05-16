import io
import os
import sys
import streamlit as st
from dotenv import load_dotenv

# Ensure project root is in sys.path so `from app.xxx` works regardless of cwd
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

load_dotenv()

st.set_page_config(
    page_title="UX 주제 검증",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css');

html, body, [class*="css"], * {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif !important;
    letter-spacing: -0.02em !important;
    line-height: 1.4 !important;
}

/* Restore Material Icons — broken by * font override */
.material-icons,
.material-icons-round,
.material-icons-outlined,
.material-icons-sharp,
.material-symbols-outlined,
.material-symbols-rounded,
.material-symbols-sharp,
[class*="material-icon"],
[class*="material-symbol"] {
    font-family: 'Material Icons', 'Material Icons Round', 'Material Symbols Outlined' !important;
    letter-spacing: normal !important;
    line-height: 1 !important;
    font-feature-settings: "liga" !important;
    -webkit-font-feature-settings: "liga" !important;
    font-variant-ligatures: common-ligatures !important;
}

/* Tables */
table { border-collapse: collapse !important; width: 100% !important; background: #fff !important; }
th {
    background: #000 !important;
    color: #fff !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    padding: 8px 14px !important;
    text-align: left !important;
    border: none !important;
    letter-spacing: -0.02em !important;
}
td {
    color: #333 !important;
    background: #fff !important;
    font-size: 13px !important;
    padding: 8px 14px !important;
    border: none !important;
    border-bottom: 1px solid #EBEBEB !important;
}
tr:last-child td { border-bottom: none !important; }

/* Spinner */
[data-testid="stSpinner"],
[data-testid="stSpinnerContainer"] {
    width: 100% !important;
    text-align: left !important;
    padding: 24px 0 !important;
}
[data-testid="stSpinner"] p,
[data-testid="stSpinner"] span {
    font-size: 14px !important;
    color: #333 !important;
}

.stApp { background-color: #ffffff !important; }
section[data-testid="stSidebar"] {
    background-color: #F5F5F5 !important;
    border-right: 1px solid #E8E8E8 !important;
    display: flex !important;
    transform: translateX(0) !important;
    visibility: visible !important;
    min-width: 244px !important;
    width: 244px !important;
}

#MainMenu, header, footer { display: none !important; }
.stDecoration { display: none !important; }

h1 { font-size: 22px !important; font-weight: 700 !important; color: #000 !important; }
h2 { font-size: 17px !important; font-weight: 600 !important; color: #000 !important; }
h3 { font-size: 14px !important; font-weight: 600 !important; color: #000 !important; }
p, li { font-size: 14px !important; color: #333 !important; }

.stButton > button {
    border-radius: 2px !important;
    border: 1px solid #000 !important;
    background-color: #fff !important;
    color: #000 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 6px 16px !important;
    box-shadow: none !important;
}
.stButton > button:hover {
    background-color: #000 !important;
    color: #fff !important;
}
[data-testid="baseButton-primary"] {
    background-color: #000 !important;
    color: #fff !important;
}
[data-testid="baseButton-primary"]:hover {
    background-color: #333 !important;
}
.stButton > button:disabled {
    border-color: #999 !important;
    color: #999 !important;
    background: #fff !important;
}

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    border-radius: 2px !important;
    border: 1px solid #999 !important;
    font-size: 14px !important;
    color: #000 !important;
    background: #fff !important;
    box-shadow: none !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: #000 !important;
    box-shadow: none !important;
    outline: none !important;
}

.stRadio label p { font-size: 14px !important; color: #333 !important; }
.stRadio [data-testid="stWidgetLabel"] p { font-size: 14px !important; }

div[data-testid="stProgressBar"] > div {
    border-radius: 0 !important;
    background: #F0F0F0 !important;
    height: 2px !important;
}
div[data-testid="stProgressBar"] > div > div {
    border-radius: 0 !important;
    background: #000 !important;
}

hr {
    border: none !important;
    border-top: 1px solid #EBEBEB !important;
    margin: 20px 0 !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid #000 !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 0 !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    margin-bottom: -1px !important;
    padding: 8px 20px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #999 !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    color: #000 !important;
    border-bottom: 2px solid #000 !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab-panel"] { padding: 20px 0 0 0 !important; }

[data-testid="stFileUploaderDropzone"] {
    border: 1px solid #999 !important;
    border-radius: 2px !important;
    background: #fff !important;
    padding: 20px !important;
}

/* Hide broken upload button entirely — dropzone click still works */
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderDropzoneInstructions"] button,
[data-testid="stFileUploaderDropzoneInstructions"] > div:first-child {
    display: none !important;
}

/* Replace with + */
[data-testid="stFileUploaderDropzoneInstructions"]::before {
    content: "+";
    display: block;
    font-size: 28px;
    font-weight: 300;
    color: #999;
    text-align: center;
    line-height: 1;
    margin-bottom: 10px;
    font-family: 'Pretendard', sans-serif !important;
    letter-spacing: 0 !important;
}

[data-testid="stExpander"] { border: 1px solid #EBEBEB !important; border-radius: 2px !important; }
[data-testid="stExpander"] summary p { font-size: 13px !important; color: #999 !important; }
[data-testid="stExpander"] summary svg { fill: #999 !important; }

[data-testid="stForm"] { border: none !important; padding: 0 !important; background: transparent !important; }
[data-testid="stForm"] > div { border: none !important; }

[data-testid="caption"] p, .stCaptionContainer p { font-size: 12px !important; color: #999 !important; }
[data-testid="stAlert"] {
    border-radius: 2px !important;
    width: 100% !important;
    max-width: 100% !important;
    box-sizing: border-box !important;
    text-align: left !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] div {
    text-align: left !important;
    width: 100% !important;
}

blockquote { border-left: 2px solid #EBEBEB !important; padding-left: 12px !important; margin-left: 0 !important; }
blockquote p { color: #333 !important; }

section[data-testid="stSidebar"] .stButton > button {
    font-size: 12px !important;
    padding: 4px 10px !important;
    white-space: nowrap !important;
}

/* Hide sidebar collapse/expand toggle entirely */
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
button[data-testid="stBaseButton-headerNoPadding"],
[data-testid="stSidebar"] button[kind="headerNoPadding"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)

# ── 상수 ───────────────────────────────────────────────────────────────────────

MODE_MAP = {
    "공모전 제출용": "competition",
    "취업 포트폴리오용": "job",
    "개인 프로젝트용": "personal",
}

QUESTIONS = [
    {
        "key": "mode",
        "label": "이 프로젝트의 목적은 무엇인가요?",
        "type": "radio",
        "options": list(MODE_MAP.keys()),
    },
    {
        "key": "competition_name",
        "label": "어떤 공모전에 제출할 예정인가요?",
        "placeholder": "예: 레드닷 어워드, iF 디자인 어워드 (모르면 건너뛰세요)",
        "type": "text",
        "optional": True,
        "condition": ("mode", "공모전 제출용"),
    },
    {
        "key": "topic",
        "label": "프로젝트 주제가 무엇인가요?",
        "placeholder": "예: 자취생의 식재료 폐기 문제를 줄이는 앱",
        "type": "textarea",
    },
    {
        "key": "problem",
        "label": "해결하고자 하는 핵심 문제는 무엇인가요?",
        "placeholder": "예: 구매한 식재료를 유통기한 내에 소비하지 못해 반복적으로 낭비가 발생한다.",
        "type": "textarea",
    },
    {
        "key": "solution_approach",
        "label": "어떤 방법이나 솔루션으로 해결하려고 하나요?",
        "placeholder": "예: 냉장고 속 식재료를 등록하면 유통기한 순으로 레시피를 추천해주는 앱\n아직 정하지 않았다면 비워두세요.",
        "type": "textarea",
        "optional": True,
    },
    {
        "key": "main_target",
        "label": "메인 타겟은 누구인가요?",
        "placeholder": "예: 혼자 사는 20대 대학생",
        "type": "text",
    },
    {
        "key": "sub_target",
        "label": "서브 타겟이 있나요?",
        "placeholder": "예: 30대 맞벌이 직장인 (없으면 건너뛰세요)",
        "type": "text",
        "optional": True,
    },
    {
        "key": "project_docs",
        "label": "진행한 프로젝트 자료가 있다면 업로드해주세요.",
        "help": "데스크 리서치, 인사이트 정리, 이전 인터뷰 결과 등 PDF/txt/md 파일을 올리면 인터뷰 가이드와 리서치 플랜 생성에 반영됩니다.",
        "type": "file",
        "optional": True,
    },
    {
        "key": "research_type",
        "label": "어떤 유형의 리서치를 계획하고 있나요?",
        "type": "radio",
        "options": [
            "탐색적 — 문제를 발견하고 이해하는 단계",
            "검증적 — 기존 가설·프로토타입을 검증하는 단계",
        ],
    },
    {
        "key": "duration",
        "label": "리서치에 사용 가능한 기간은 얼마나 되나요?",
        "placeholder": "예: 2주 / 방학 중 6주 / 1개월",
        "type": "text",
    },
    {
        "key": "team_type",
        "label": "팀 프로젝트인가요, 개인 프로젝트인가요?",
        "type": "radio",
        "options": ["개인", "2인 팀", "3인 이상 팀"],
    },
]

STEP_WELCOME = -1
STEP_CONFIRM = 100
STEP_RESULTS = 101


# ── 헬퍼 ───────────────────────────────────────────────────────────────────────

def _visible(answers: dict) -> list[int]:
    out = []
    for i, q in enumerate(QUESTIONS):
        cond = q.get("condition")
        if cond and answers.get(cond[0]) != cond[1]:
            continue
        out.append(i)
    return out


def _next_idx(cur: int, answers: dict) -> int | None:
    vis = _visible(answers)
    try:
        pos = vis.index(cur)
        return vis[pos + 1] if pos + 1 < len(vis) else None
    except ValueError:
        return None


def _prev_idx(cur: int, answers: dict) -> int | None:
    vis = _visible(answers)
    try:
        pos = vis.index(cur)
        return vis[pos - 1] if pos > 0 else None
    except ValueError:
        return None


def _progress(cur: int, answers: dict) -> tuple[int, int]:
    vis = _visible(answers)
    try:
        return vis.index(cur) + 1, len(vis)
    except ValueError:
        return 1, len(vis)


def _get_mode_key(answers: dict) -> str:
    return MODE_MAP.get(answers.get("mode", ""), "competition")


def _extract_text(f) -> str:
    if f.name.lower().endswith(".pdf"):
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(f.read()))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return f.read().decode("utf-8", errors="ignore")


def _index_files(files) -> str:
    from app.vectorstore.chroma_store import add_documents
    texts, metas = [], []
    for f in files:
        content = _extract_text(f)
        chunks = [content[i:i + 800] for i in range(0, len(content), 800)]
        texts.extend(chunks)
        metas.extend([{"source": f.name, "category": "project_docs"}] * len(chunks))
    count = add_documents(texts, metas)
    return f"{len(files)}개 파일 · {count}청크 인덱싱됨"


# ── 세션 초기화 ────────────────────────────────────────────────────────────────

def _init():
    defaults = {
        "step": STEP_WELCOME,
        "answers": {},
        "result": None,
        "auto_scanned": False,
        "logged_in": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _reset():
    st.session_state.step = STEP_WELCOME
    st.session_state.answers = {}
    st.session_state.result = None
    st.rerun()


def render_login():
    st.markdown(
        "<div style='margin-top:100px;margin-bottom:32px;'>"
        "<h1 style='font-size:22px;font-weight:700;'>로그인</h1>"
        "</div>",
        unsafe_allow_html=True,
    )
    with st.form("login_form"):
        username = st.text_input("아이디")
        password = st.text_input("비밀번호", type="password")
        submitted = st.form_submit_button("로그인", use_container_width=True)

    if submitted:
        expected_id = os.getenv("APP_USERNAME", "admin")
        expected_pw = os.getenv("APP_PASSWORD", "")
        if username == expected_id and password == expected_pw and expected_pw:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("아이디 또는 비밀번호가 올바르지 않습니다.")


_init()

# ── 로그인 체크 ────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    render_login()
    st.stop()

if not st.session_state.auto_scanned:
    try:
        from app.vectorstore.indexer import scan_and_index
        scan_and_index()
    except Exception:
        pass
    st.session_state.auto_scanned = True


def _timeline_html(answers: dict, step_now: int) -> str:
    vis = _visible(answers)
    items = []

    if step_now == STEP_CONFIRM:
        items.append({"label": "입력 확인", "value": "", "state": "current"})
        for i in reversed(vis):
            q = QUESTIONS[i]
            val = answers.get(q["key"], "")
            items.append({"label": q["label"], "value": val, "state": "done" if val else "skipped"})
    elif step_now == STEP_RESULTS:
        result = st.session_state.result or {}
        verdict = result.get("verdict", "")
        items.append({"label": "최종 판정", "value": verdict, "state": "verdict"})
        for i in reversed(vis):
            q = QUESTIONS[i]
            val = answers.get(q["key"], "")
            items.append({"label": q["label"], "value": val, "state": "done" if val else "skipped"})
    elif isinstance(step_now, int) and 0 <= step_now < len(QUESTIONS):
        items.append({"label": QUESTIONS[step_now]["label"], "value": "", "state": "current"})
        past_vis = [i for i in vis if i < step_now]
        for i in reversed(past_vis):
            q = QUESTIONS[i]
            val = answers.get(q["key"], "")
            items.append({"label": q["label"], "value": val, "state": "done" if val else "skipped"})

    if not items:
        return ""

    # Grayscale dot symbols
    DOT = {
        "current": ("●", "#000000"),
        "done":    ("●", "#000000"),
        "skipped": ("○", "#999999"),
        "verdict": ("■", "#000000"),
    }
    LINE_COLOR = "#D0D0D0"

    rows = []
    for idx, item in enumerate(items):
        is_last = idx == len(items) - 1
        dot_char, dot_color = DOT.get(item["state"], ("●", "#999999"))

        if item["state"] == "current":
            val_display = "진행 중"
            val_color = "#333333"
        elif item["value"]:
            val_display = item["value"]
            val_color = "#000000"
        else:
            val_display = "건너뜀"
            val_color = "#999999"

        line_part = (
            ""
            if is_last
            else f'<div style="width:1px;background:{LINE_COLOR};flex:1;min-height:16px;"></div>'
        )
        rows.append(f"""
<div style="display:flex;gap:10px;align-items:flex-start;">
  <div style="display:flex;flex-direction:column;align-items:center;width:12px;flex-shrink:0;padding-top:3px;">
    <span style="color:{dot_color};font-size:9px;line-height:1;flex-shrink:0;">{dot_char}</span>
    {line_part}
  </div>
  <div style="padding-bottom:14px;min-width:0;flex:1;">
    <div style="color:#999;font-size:10px;margin-bottom:2px;word-break:keep-all;font-weight:400;">{item['label']}</div>
    <div style="color:{val_color};font-size:12px;font-weight:500;word-break:break-word;">{val_display}</div>
  </div>
</div>""")

    return '<div style="font-family:Pretendard,sans-serif;padding:4px 0;">' + "".join(rows) + "</div>"


# ── Sidebar (로그인 후) ────────────────────────────────────────────────────────
with st.sidebar:
    username = os.getenv("APP_USERNAME", "admin")
    st.markdown(
        f"<div style='font-size:13px;font-weight:600;color:#000;padding:2px 0 8px 0;'>{username}</div>",
        unsafe_allow_html=True,
    )
    if st.button("로그아웃", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.step = STEP_WELCOME
        st.session_state.answers = {}
        st.session_state.result = None
        st.rerun()

    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

    step_now = st.session_state.step

    if step_now == STEP_WELCOME:
        st.markdown(
            "<div style='font-size:12px;color:#999;'>시작 전</div>",
            unsafe_allow_html=True,
        )
    else:
        timeline = _timeline_html(st.session_state.answers, step_now)
        if timeline:
            st.markdown(timeline, unsafe_allow_html=True)

    if step_now != STEP_WELCOME:
        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        if st.button("처음부터", type="secondary", use_container_width=True):
            _reset()


# ── Main ───────────────────────────────────────────────────────────────────────

st.markdown(
    "<h1 style='font-size:22px;font-weight:700;margin-bottom:4px;'>UX 프로젝트 주제 검증</h1>",
    unsafe_allow_html=True,
)

step = st.session_state.step


# ── Welcome ────────────────────────────────────────────────────────────────────
if step == STEP_WELCOME:
    st.markdown(
        "<div style='color:#999;font-size:13px;margin-bottom:32px;line-height:1.6;'>"
        "질문에 순서대로 답하면 타당성 판정 후 리서치 플랜, 경쟁사 분석, 인터뷰 가이드를 자동 생성합니다."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='font-size:14px;color:#333;margin-bottom:24px;'>"
        "<div style='margin-bottom:8px;'><strong>GO / CONDITIONAL GO / NO-GO</strong> — 타당성 판정</div>"
        "<div style='margin-bottom:8px;'>GO 판정 시 리서치 플랜 + 경쟁사 분석 + 인터뷰 가이드 병렬 생성</div>"
        "<div>기존 프로젝트 자료 업로드 시 인터뷰 가이드에 반영</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    if st.button("시작하기 →", type="primary"):
        st.session_state.step = _visible({})[0]
        st.rerun()


# ── Questions ──────────────────────────────────────────────────────────────────
elif isinstance(step, int) and 0 <= step < len(QUESTIONS):
    q = QUESTIONS[step]
    answers = st.session_state.answers
    cur_pos, total = _progress(step, answers)

    st.progress(cur_pos / total, text=f"{cur_pos} / {total}")
    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # Current question
    st.subheader(q["label"])
    if q.get("help"):
        st.caption(q["help"])

    existing = answers.get(q["key"], "")
    optional = q.get("optional", False)
    answer = ""
    can_next = True
    uploaded_files = None

    if q["type"] == "radio":
        opts = q["options"]
        idx = opts.index(existing) if existing in opts else 0
        answer = st.radio("선택", opts, index=idx, label_visibility="collapsed")
        can_next = True

    elif q["type"] == "textarea":
        answer = st.text_area(
            "답변", value=existing,
            placeholder=q.get("placeholder", ""),
            height=100, label_visibility="collapsed",
        )
        can_next = optional or bool(answer.strip())

    elif q["type"] == "text":
        answer = st.text_input(
            "답변", value=existing,
            placeholder=q.get("placeholder", ""),
            label_visibility="collapsed",
        )
        can_next = optional or bool(answer.strip())

    elif q["type"] == "file":
        uploaded_files = st.file_uploader(
            "파일 업로드",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=f"uploader_{step}",
        )
        if existing:
            st.caption(f"업로드 완료: {existing}")
        can_next = True

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    col_back, col_next, col_skip, _ = st.columns([1, 1, 1, 3])

    prev_q = _prev_idx(step, answers)
    next_q = _next_idx(step, {**answers, q["key"]: answer or existing})

    with col_back:
        if prev_q is not None and st.button("← 이전"):
            if q["type"] != "file":
                answers[q["key"]] = answer
            st.session_state.answers = answers
            st.session_state.step = prev_q
            st.rerun()

    with col_next:
        btn_label = "다음 →" if next_q is not None else "완료 →"
        if st.button(btn_label, type="primary", disabled=not can_next):
            if q["type"] == "file":
                if uploaded_files:
                    with st.spinner("파일 인덱싱 중..."):
                        label = _index_files(uploaded_files)
                    answers[q["key"]] = label
                else:
                    answers[q["key"]] = existing
            else:
                answers[q["key"]] = answer
            st.session_state.answers = answers
            st.session_state.step = next_q if next_q is not None else STEP_CONFIRM
            st.rerun()

    with col_skip:
        if optional and q["type"] != "radio":
            if st.button("건너뛰기 →"):
                if q["type"] != "file":
                    answers[q["key"]] = ""
                st.session_state.answers = answers
                st.session_state.step = next_q if next_q is not None else STEP_CONFIRM
                st.rerun()


# ── Confirm ────────────────────────────────────────────────────────────────────
elif step == STEP_CONFIRM:
    answers = st.session_state.answers

    st.markdown(
        "<h2 style='font-size:17px;font-weight:600;margin-bottom:20px;'>입력 내용 확인</h2>",
        unsafe_allow_html=True,
    )
    vis = _visible(answers)
    for i in vis:
        q = QUESTIONS[i]
        val = answers.get(q["key"], "")
        st.markdown(f"**{q['label']}**")
        st.markdown(f"> {val if val else '(없음)'}")

    st.divider()
    col1, col2, _ = st.columns([1, 1, 4])

    with col1:
        if st.button("← 수정", type="secondary"):
            st.session_state.step = _visible(answers)[-1]
            st.rerun()

    do_run = False
    with col2:
        if st.button("평가 시작 →", type="primary"):
            do_run = True

    if do_run:
        missing = [k for k in ("OPENAI_API_KEY", "TAVILY_API_KEY") if not os.getenv(k)]
        if missing:
            st.error(f"API 키 누락: {', '.join(missing)}")
            st.stop()

        ctx = dict(answers)
        comp_name = ctx.get("competition_name", "").strip()
        if comp_name and ctx.get("mode") == "공모전 제출용":
            ctx["topic"] = f"[대상 공모전: {comp_name}]\n" + ctx.get("topic", "")

        mode_key = _get_mode_key(answers)

        with st.spinner("타당성 평가 → GO 판정 시 리서치 플랜·경쟁사 분석·인터뷰 가이드 병렬 생성 중... (2~4분 소요)"):
            try:
                from app.agents.feasibility_agent import run_full_pipeline
                result = run_full_pipeline(ctx, mode_key)
                st.session_state.result = result
                st.session_state.step = STEP_RESULTS
                st.rerun()
            except Exception as e:
                st.error(f"오류: {e}")


# ── Results ────────────────────────────────────────────────────────────────────
elif step == STEP_RESULTS:
    result = st.session_state.result

    if not result:
        st.error("결과 없음.")
        if st.button("처음부터"):
            _reset()
    else:
        verdict = result.get("verdict", "UNKNOWN")

        st.markdown(
            f"<div style='border-left:3px solid #000;padding-left:16px;margin-bottom:28px;'>"
            f"<div style='font-size:11px;font-weight:500;color:#999;letter-spacing:0.04em;"
            f"text-transform:uppercase;margin-bottom:6px;'>최종 판정</div>"
            f"<div style='font-size:24px;font-weight:700;color:#000;letter-spacing:-0.03em;'>{verdict}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        if verdict in ("GO", "CONDITIONAL GO"):
            tab_eval, tab_plan, tab_comp, tab_interview = st.tabs([
                "타당성 평가",
                "리서치 플랜",
                "경쟁사 분석",
                "인터뷰 가이드",
            ])
            with tab_eval:
                st.markdown(result["evaluation"])
            with tab_plan:
                st.markdown(result.get("research_plan", "—"))
            with tab_comp:
                st.markdown(result.get("competitors", "—"))
            with tab_interview:
                st.markdown(result.get("interview_guide", "—"))
        else:
            st.markdown(result["evaluation"])
