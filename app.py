import streamlit as st

from src.rag_chain import answer_question
from src.vectorstore import load_index

# ---------- Page setup ----------
st.set_page_config(
    page_title="SkillSage | NSCT AI Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.block-container {padding-top: 1.2rem; max-width: 920px;}

.hero {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #06b6d4 100%);
    padding: 2rem 2.2rem; border-radius: 22px; margin-bottom: 1.3rem;
    box-shadow: 0 12px 32px rgba(79, 70, 229, 0.28);
}
.hero, .hero * {color: #ffffff !important;}
.hero-badge {
    display: inline-block; background: rgba(255,255,255,0.18);
    padding: 0.25rem 0.85rem; border-radius: 999px;
    font-size: 0.78rem; font-weight: 600; letter-spacing: 0.05em;
}
.hero-title {font-size: 2.7rem; font-weight: 800; line-height: 1.15; margin: 0.6rem 0 0.3rem;}
.hero-sub {font-size: 1.05rem; opacity: 0.95; max-width: 650px;}

.welcome {
    background: rgba(124, 58, 237, 0.08);
    border: 1px solid rgba(124, 58, 237, 0.25);
    border-radius: 16px; padding: 1rem 1.3rem; margin-bottom: 1rem;
}

.badge {
    display: inline-block; padding: 0.2rem 0.75rem; border-radius: 999px;
    font-size: 0.78rem; font-weight: 600; margin-top: 0.5rem;
}
.badge-guide {background: rgba(16,185,129,0.15); color: #059669; border: 1px solid rgba(16,185,129,0.4);}
.badge-general {background: rgba(59,130,246,0.15); color: #2563eb; border: 1px solid rgba(59,130,246,0.4);}
.badge-warn {background: rgba(245,158,11,0.15); color: #d97706; border: 1px solid rgba(245,158,11,0.4);}

.stButton > button {
    width: 100%; border-radius: 12px; padding: 0.6rem 0.9rem;
    border: 1px solid rgba(124, 58, 237, 0.35); transition: all 0.15s ease;
}
.stButton > button:hover {
    border-color: #7c3aed; transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(124, 58, 237, 0.2);
}

.side-title {font-size: 1.7rem; font-weight: 800;}
.side-sub {opacity: 0.7; font-size: 0.9rem; margin-bottom: 0.5rem;}
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Constants ----------
USER_AVATAR = "🧑‍🎓"
BOT_AVATAR = "🎓"
NOT_FOUND_PREFIX = "I couldn't find that in the NSCT guidance document"

SAMPLE_QUESTIONS = [
    "What is the structure of the NSCT?",
    "How many questions are in Part A?",
    "How is the prompt-writing task marked?",
    "What are the result bands?",
    "How many sittings are held each year?",
    "What are the NSCT results used for?",
]


# ---------- Load the knowledge base once ----------
@st.cache_resource(show_spinner="Loading the NSCT guide...")
def get_index():
    return load_index()


index, chunks = get_index()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None


# ---------- Helpers ----------
def source_badge(message):
    if message["content"].startswith(NOT_FOUND_PREFIX):
        return '<span class="badge badge-warn">🔎 Not found in the guide</span>'
    if message["mode"] == "pdf":
        pages = message.get("pages", [])
        if pages:
            word = "Page" if len(pages) == 1 else "Pages"
            label = f"📘 NSCT Guide · {word} {', '.join(str(p) for p in pages)}"
        else:
            label = "📘 NSCT Guide"
        return f'<span class="badge badge-guide">{label}</span>'
    return '<span class="badge badge-general">🌐 General knowledge</span>'


def render_message(message):
    avatar = USER_AVATAR if message["role"] == "user" else BOT_AVATAR
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            st.markdown(source_badge(message), unsafe_allow_html=True)


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown(
        '<div class="side-title">🎓 SkillSage</div>'
        '<div class="side-sub">NSCT 2027 AI Assistant</div>',
        unsafe_allow_html=True,
    )
    st.divider()

    col1, col2 = st.columns(2)
    col1.metric("Pages", max(c["page"] for c in chunks))
    col2.metric("Passages", len(chunks))

    st.divider()
    st.markdown("**How it works**")
    st.markdown(
        "1. Your question is matched against the NSCT 2027 guidance document.\n"
        "2. If the guide covers it, you get the answer with page references.\n"
        "3. Anything else is answered from general AI knowledge."
    )
    st.divider()

    if st.button("🗑️ Clear conversation"):
        st.session_state.messages = []
        st.session_state.pending = None
        st.rerun()

    st.caption(
        "SkillSage is an AI assistant. Answers can contain mistakes, so please "
        "verify important details in the original NSCT document."
    )

# ---------- Header ----------
st.markdown(
    """
<div class="hero">
    <div class="hero-badge">NSCT 2027 · AI ASSISTANT</div>
    <div class="hero-title">🎓 SkillSage</div>
    <div class="hero-sub">Ask anything about the National Skill Competency Test.
    Get answers from the guidance document with page references, plus general
    help for everything else.</div>
</div>
""",
    unsafe_allow_html=True,
)

# ---------- Chat history ----------
for message in st.session_state.messages:
    render_message(message)

# ---------- Input ----------
user_input = st.chat_input("Ask about NSCT 2027, or anything else...")
prompt = user_input or st.session_state.pending
st.session_state.pending = None

# ---------- Welcome screen with sample questions ----------
if not st.session_state.messages and not prompt:
    st.markdown(
        '<div class="welcome"><b>👋 Welcome!</b> Try one of these questions, '
        "or type your own below.</div>",
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for i, question in enumerate(SAMPLE_QUESTIONS):
        if cols[i % 2].button(question, key=f"sample_{i}"):
            st.session_state.pending = question
            st.rerun()

# ---------- Handle a new question ----------
if prompt:
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    user_message = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_message)
    render_message(user_message)

    with st.chat_message("assistant", avatar=BOT_AVATAR):
        with st.spinner("Searching the NSCT guide..."):
            try:
                result = answer_question(prompt, index, chunks, history)
            except Exception as error:
                st.session_state.messages.pop()  # remove the unanswered question
                st.error(
                    "Sorry, something went wrong while getting the answer. "
                    "Please try again in a moment."
                )
                st.caption(f"Details: {error}")
                st.stop()

        bot_message = {
            "role": "assistant",
            "content": result["answer"],
            "mode": result["mode"],
            "pages": result["pages"],
        }
        st.markdown(bot_message["content"])
        st.markdown(source_badge(bot_message), unsafe_allow_html=True)

    st.session_state.messages.append(bot_message)
    