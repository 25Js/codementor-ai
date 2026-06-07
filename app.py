import os
import uuid
import streamlit as st
from dotenv import load_dotenv
from mentor.dsa_mentor import DSAMentor
from mentor.memory import ChatMemory

load_dotenv()

st.set_page_config(
    page_title="CodeMentor AI",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(
    """
    <style>
        body {
            background-color: #0b1118;
            color: #e6edf3;
            font-family: 'JetBrains Mono', monospace;
        }
        .stApp {
            background: #0b1118;
        }
        [data-testid='stToolbar'] {
            display: none;
        }
        .nav-pill {
            display: inline-block;
            margin-right: 10px;
            padding: 10px 18px;
            border-radius: 999px;
            border: 1px solid #30363d;
            color: #7d8590;
        }
        .nav-pill.active {
            background: #0c2316;
            color: #00ff88;
            border-color: #00ff88;
        }
        .card {
            border: 1px solid #20272f;
            background: #0f161f;
            border-radius: 20px;
            padding: 22px;
            margin-bottom: 18px;
        }
        .small-card {
            border: 1px solid #20272f;
            background: #111821;
            border-radius: 15px;
            padding: 14px;
        }
        .label-pill {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 999px;
            background: #111821;
            color: #00ff88;
            font-size: 0.8rem;
            margin-right: 8px;
            margin-bottom: 8px;
        }
        .user-bubble, .assistant-bubble {
            border-radius: 18px;
            padding: 18px;
            margin-bottom: 14px;
            line-height: 1.65;
        }
        .user-bubble {
            background: #111821;
            border: 1px solid #30363d;
            text-align: right;
        }
        .assistant-bubble {
            background: #0c2117;
            border: 1px solid #0f2b24;
        }
        .stButton>button:hover {
            background-color: #00d56b !important;
        }
        .stTextArea textarea {
            background: #0d141f !important;
            color: #e6edf3 !important;
            border: 1px solid #30363d !important;
            border-radius: 16px !important;
        }
        .stSelectbox select {
            background: #0d141f !important;
            color: #e6edf3 !important;
            border: 1px solid #30363d !important;
            border-radius: 16px !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session():
    defaults = {
        "session_id": str(uuid.uuid4()),
        "messages": [],
        "mode": "DSA Mentor",
        "current_problem": "",
        "language": "Python",
        "difficulty": "Easy",
        "problem_input": "",
        "code_review_input": "",
        "followup_input": "",
        "thinking": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session()


@st.cache_resource
def get_memory():
    return ChatMemory()


@st.cache_resource
def get_mentor():
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key != "your_gemini_api_key_here":
        return DSAMentor(api_key=api_key)
    return None


mentor = get_mentor()
memory = get_memory()
api_ready = mentor is not None

if not api_ready:
    st.warning("GEMINI_API_KEY is missing or invalid. The app can still run, but AI responses will be placeholders.")


def render_sidebar():
    st.sidebar.markdown("## CodeMentor AI")
    st.sidebar.markdown("---")
    st.sidebar.radio(
        label="Mode",
        options=["DSA Mentor", "Code Review", "Ask Follow-up"],
        key="mode",
    )
    st.sidebar.selectbox(
        label="Language",
        options=["Python", "Java", "C++", "JavaScript"],
        key="language",
    )
    st.sidebar.select_slider(
        label="Difficulty",
        options=["Easy", "Medium", "Hard"],
        key="difficulty",
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Quick Start")
    quick_problems = {
        "Two Sum": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
        "Longest Substring": "Given a string s, find the length of the longest substring without repeating characters.",
        "Merge Intervals": "Given an array of intervals, merge all overlapping intervals.",
        "LRU Cache": "Design a data structure that follows Least Recently Used (LRU) cache constraints.",
        "Binary Search": "Implement binary search to find a target value in a sorted array.",
    }
    for title, prompt in quick_problems.items():
        if st.sidebar.button(title, key=f"quick_{title}"):
            st.session_state.current_problem = prompt
            st.session_state.problem_input = prompt
            st.session_state.messages.clear()
    st.sidebar.markdown("---")
    if st.sidebar.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.current_problem = ""
        st.session_state.problem_input = ""
        st.session_state.code_review_input = ""
        st.session_state.followup_input = ""
        st.experimental_rerun()


def render_progress():
    stats = memory.get_problem_stats(st.session_state.session_id)
    easy = stats.get("easy", 0)
    medium = stats.get("medium", 0)
    hard = stats.get("hard", 0)
    total = stats.get("total", 0)
    st.markdown(
        f"<div class='card'><div style='display:grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap:12px;'>"
        f"<div class='small-card'><div style='font-size:1.8rem; color:#00ff88;'>{easy}</div><div style='color:#7d8590;'>Easy</div></div>"
        f"<div class='small-card'><div style='font-size:1.8rem; color:#ffcc00;'>{medium}</div><div style='color:#7d8590;'>Medium</div></div>"
        f"<div class='small-card'><div style='font-size:1.8rem; color:#ff5c5c;'>{hard}</div><div style='color:#7d8590;'>Hard</div></div>"
        f"<div class='small-card'><div style='font-size:1.8rem; color:#6699ff;'>{total}</div><div style='color:#7d8590;'>Total</div></div>"
        f"</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='card'><div style='margin-bottom:8px; color:#7d8590;'>Weekly Goal</div>"
        "<div style='background:#0d141f; border-radius:999px; height:10px; overflow:hidden;'>"
        "<div style='width:50%; background:#00ff88; height:100%;'></div></div>"
        "<div style='margin-top:10px; color:#7d8590;'>10 / 20</div></div>",
        unsafe_allow_html=True,
    )


def format_chat():
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"<div class='user-bubble'>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='assistant-bubble'>{msg['content']}</div>", unsafe_allow_html=True)


def get_placeholder_response(action: str) -> str:
    if action == "analyze":
        return (
            "I need a valid GEMINI_API_KEY to generate the full analysis. "
            "Once the key is configured, I will explain the problem, show brute-force and optimal approaches, "
            "and provide complexity analysis with sample code."
        )
    if action == "review":
        return (
            "I need a valid GEMINI_API_KEY to review your code. "
            "With the key configured, I will check correctness, complexity, edge cases, and style."
        )
    return "I need a valid GEMINI_API_KEY to generate results. Please set it in .env and restart the app."


render_sidebar()

st.markdown("<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:24px;'>"
            "<div><h1 style='margin:0; color:#e6edf3;'>CodeMentor AI</h1>"
            "<div style='color:#7d8590; margin-top:8px;'>Your DSA mentor for problem analysis, code review, and follow-up guidance.</div></div>"
            "</div>", unsafe_allow_html=True)

main_col, side_col = st.columns([3.8, 1.8])

with main_col:
    st.markdown("<div class='card' style='margin-bottom:18px;'>"
                f"<div style='font-size:0.95rem; color:#7d8590; margin-bottom:12px;'>Mode: {st.session_state.mode}</div>"
                f"<div style='font-size:1.05rem; color:#e6edf3; margin-bottom:8px;'>Current language: {st.session_state.language}</div>"
                f"<div style='color:#7d8590;'>Problem difficulty: {st.session_state.difficulty}</div>"
                "</div>", unsafe_allow_html=True)

    if st.session_state.mode == "DSA Mentor":
        st.session_state.problem_input = st.text_area(
            "Paste your DSA problem here",
            value=st.session_state.problem_input,
            height=170,
            placeholder="Example: Given an array of integers, find the two numbers that add up to a target sum and return their indices.",
            key="problem_input_widget"
        )
        st.session_state.thinking = st.text_area(
            "What have you tried so far? (optional)",
            value=st.session_state.thinking,
            height=100,
            placeholder="Describe your current approach or where you are stuck.",
            key="thinking_widget"
        )
        col1, col2 = st.columns([1, 1])
        analyze_clicked = col1.button("Analyze Problem", key="analyze_problem")
        hint_clicked = col2.button("Get Hint", key="get_hint")

        if analyze_clicked:
            if not st.session_state.problem_input.strip():
                st.warning("Please paste the DSA problem before requesting analysis.")
            else:
                st.session_state.current_problem = st.session_state.problem_input
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"**Problem:** {st.session_state.problem_input}"
                })
                if api_ready:
                    response_placeholder = st.empty()
                    assistant_text = ""
                    for chunk in mentor.analyze_problem(
                        st.session_state.session_id,
                        st.session_state.problem_input,
                        st.session_state.language,
                    ):
                        assistant_text += chunk
                        response_placeholder.markdown(assistant_text + "|")
                    response_placeholder.markdown(assistant_text)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_text})
                else:
                    placeholder_text = get_placeholder_response("analyze")
                    st.session_state.messages.append({"role": "assistant", "content": placeholder_text})
                    st.info(placeholder_text)

        if hint_clicked:
            if not st.session_state.problem_input.strip():
                st.warning("Please paste the problem to get a hint.")
            else:
                st.session_state.current_problem = st.session_state.problem_input
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"[Hint request] {st.session_state.thinking or 'I need a hint.'}"
                })
                if api_ready:
                    response_placeholder = st.empty()
                    assistant_text = ""
                    for chunk in mentor.get_hint(
                        st.session_state.session_id,
                        st.session_state.problem_input,
                        st.session_state.thinking or "I need a hint.",
                    ):
                        assistant_text += chunk
                        response_placeholder.markdown(assistant_text + "|")
                    response_placeholder.markdown(assistant_text)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_text})
                else:
                    placeholder_text = get_placeholder_response("hint")
                    st.session_state.messages.append({"role": "assistant", "content": placeholder_text})
                    st.info(placeholder_text)

    elif st.session_state.mode == "Code Review":
        if not st.session_state.current_problem:
            st.info("Analyze a DSA problem first in DSA Mentor mode before using Code Review.")
        else:
            st.markdown(f"**Problem:** {st.session_state.current_problem}")
            st.session_state.code_review_input = st.text_area(
                "Paste your solution here",
                value=st.session_state.code_review_input,
                height=240,
                placeholder="def solution(nums, target):\n    pass",
                key="code_review_widget"
            )
            if st.button("Review My Code", key="review_code"):
                if not st.session_state.code_review_input.strip():
                    st.warning("Please paste your solution before requesting a review.")
                else:
                    st.session_state.messages.append({
                        "role": "user",
                        "content": f"**Code review request:**\n```{st.session_state.language.lower()}\n{st.session_state.code_review_input}\n```"
                    })
                    if api_ready:
                        response_placeholder = st.empty()
                        assistant_text = ""
                        for chunk in mentor.review_code(
                            st.session_state.session_id,
                            st.session_state.current_problem,
                            st.session_state.code_review_input,
                        ):
                            assistant_text += chunk
                            response_placeholder.markdown(assistant_text + "|")
                        response_placeholder.markdown(assistant_text)
                        st.session_state.messages.append({"role": "assistant", "content": assistant_text})
                    else:
                        placeholder_text = get_placeholder_response("review")
                        st.session_state.messages.append({"role": "assistant", "content": placeholder_text})
                        st.info(placeholder_text)

    else:
        st.session_state.followup_input = st.text_area(
            "Ask a follow-up question",
            value=st.session_state.followup_input,
            height=140,
            placeholder="Why does this approach use a hash map?",
            key="followup_widget"
        )
        if st.button("Ask Follow-up", key="ask_followup"):
            if not st.session_state.followup_input.strip():
                st.warning("Please enter a follow-up question.")
            else:
                st.session_state.messages.append({
                    "role": "user",
                    "content": st.session_state.followup_input,
                })
                if api_ready:
                    response_placeholder = st.empty()
                    assistant_text = ""
                    for chunk in mentor.ask_followup(
                        st.session_state.session_id,
                        st.session_state.followup_input,
                    ):
                        assistant_text += chunk
                        response_placeholder.markdown(assistant_text + "|")
                    response_placeholder.markdown(assistant_text)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_text})
                else:
                    placeholder_text = get_placeholder_response("followup")
                    st.session_state.messages.append({"role": "assistant", "content": placeholder_text})
                    st.info(placeholder_text)

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    format_chat()
    st.markdown("</div>", unsafe_allow_html=True)

with side_col:
    render_progress()
    st.markdown("<div class='card'>"
                "<div style='font-size:0.95rem; color:#7d8590; margin-bottom:12px;'>Hints Available</div>"
                "<div class='small-card'>What number do you need to find when you see each element?</div>"
                "<div class='small-card'>What data structure gives you O(1) lookup?</div>"
                "<div class='small-card'>Full solution approach (locked)</div>"
                "</div>", unsafe_allow_html=True)
    st.markdown("<div class='card'>"
                "<div style='font-size:0.95rem; color:#7d8590; margin-bottom:12px;'>Related Topics</div>"
                "<span class='label-pill'>Arrays</span>"
                "<span class='label-pill'>Hash Map</span>"
                "<span class='label-pill'>Sliding Window</span>"
                "<span class='label-pill'>Two Pointers</span>"
                "</div>", unsafe_allow_html=True)
