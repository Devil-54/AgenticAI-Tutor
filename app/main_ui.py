import os
import sys
import streamlit as st
from gtts import gTTS
import tempfile

sys.path.append(os.path.dirname(__file__))

from content_engine import get_topic_content
from quiz_generator import generate_quiz, parse_quiz
from translator import translate_content
from api_utils import clean_text_for_speech, get_explanation
from tracker import track_progress, compute_overall

# ------------------ LOGIN CHECK ------------------
st.session_state.setdefault("logged_in", False)
st.session_state.setdefault("username", "")

if not st.session_state.logged_in:
    from login import login_page
    login_page()
    st.stop()

# ------------------ Session State Init ------------------
st.session_state.setdefault("quiz", [])
st.session_state.setdefault("show_quiz", False)
st.session_state.setdefault("content_shown", False)
st.session_state.setdefault("quiz_counter", 0)
st.session_state.setdefault("quiz_submitted", False)

# ------------------ UI ------------------
st.title("📘 Agentic AI Tutor for Class 1–10")

st.sidebar.markdown(f"👋 Welcome **{st.session_state.username}**")
if st.sidebar.button("🚪 Logout"):
    st.session_state.clear()
    st.rerun()

# ------------------ Inputs ------------------
name = st.text_input("Enter your name", value=st.session_state.username)
grade = st.selectbox("Select Grade", list(range(1, 11)))
subject = st.selectbox("Subject", ["Math", "Science", "English", "EVS"])

language_map = {
    "English": "en", "Hindi": "hi", "Marathi": "mr",
    "Gujarati": "gu", "Tamil": "ta", "Bengali": "bn",
    "Telugu": "te", "Kannada": "kn"
}
language = st.selectbox("Preferred Language", list(language_map.keys()))

topic = st.text_input("Enter the topic you want to learn")
level = st.selectbox("Difficulty Level", ["easy", "medium", "hard"])
num_questions = st.slider("Number of Quiz Questions", 1, 10, 5)

# ------------------ Teach Me ------------------
if st.button("📖 Teach Me"):
    st.session_state.content_shown = False
    st.session_state.show_quiz = False
    st.session_state.quiz_submitted = False
    st.session_state.quiz = []
    st.rerun()

# ------------------ CONTENT ------------------
if topic and not st.session_state.content_shown:
    content = get_topic_content(subject, topic, grade)
    translated = translate_content(content, language_map[language])

    st.subheader("📖 Topic Explanation")
    st.write(translated)

    explanation = get_explanation(
        f"Explain {topic} in {level} way for class {grade}"
    )

    st.subheader("🤖 AI Explanation")
    st.write(explanation)

    audio_text = clean_text_for_speech(explanation)
    if audio_text.strip():
        tts = gTTS(text=audio_text, lang="en")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tts.save(tmp.name)
            st.audio(tmp.name)

    st.session_state.content_shown = True

# ------------------ START QUIZ ------------------
def start_quiz():
    for k in list(st.session_state.keys()):
        if k.startswith("q_"):
            del st.session_state[k]

    st.session_state.quiz_counter += 1
    st.session_state.quiz = parse_quiz(
        generate_quiz(topic, level, num_questions)
    )
    st.session_state.show_quiz = True
    st.session_state.quiz_submitted = False

if st.session_state.content_shown and not st.session_state.show_quiz:
    if st.button("📝 Start Quiz"):
        start_quiz()
        st.rerun()

# ------------------ QUIZ UI (FIXED) ------------------
if st.session_state.show_quiz and not st.session_state.quiz_submitted:
    st.subheader("📝 Quiz Time")

    for i, q in enumerate(st.session_state.quiz):
        ans = st.radio(
            f"Q{i+1}. {q['question']}",
            q["options"],
            index=None,  # 🔥 no default selection
            key=f"q_{st.session_state.quiz_counter}_{i}"
        )

        if ans is not None:
            q["user_choice_index"] = q["options"].index(ans)
        else:
            q["user_choice_index"] = None

    # 🔥 Submit validation
    if st.button("✅ Submit Answers"):
        if any(q.get("user_choice_index") is None for q in st.session_state.quiz):
            st.warning("⚠️ Please answer all questions")
        else:
            st.session_state.quiz_submitted = True
            st.rerun()

# ------------------ RESULT ------------------
if st.session_state.quiz_submitted:
    score = 0
    st.subheader("📊 Quiz Result")

    for i, q in enumerate(st.session_state.quiz):
        user_idx = q["user_choice_index"]
        correct_idx = q["correct_index"]

        st.markdown(f"### Q{i+1}. {q['question']}")
        st.write(f"👉 Your Answer: **{q['options'][user_idx]}**")

        if user_idx == correct_idx:
            score += 1
            st.success("✅ Correct Answer")
        else:
            st.error("❌ Wrong Answer")
            st.write(f"✅ Correct Answer: **{q['options'][correct_idx]}**")

            explanation = get_explanation(
                f"Explain simply for class {grade} why "
                f"{q['options'][correct_idx]} is correct "
                f"and {q['options'][user_idx]} is wrong "
                f"for question: {q['question']}"
            )

            st.info("📘 Explanation")
            st.write(explanation)

            audio_text = clean_text_for_speech(explanation)
            if audio_text.strip():
                tts = gTTS(text=audio_text, lang="en")
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                    tts.save(tmp.name)
                    st.audio(tmp.name)

        st.divider()

    st.success(f"🎯 Final Score: {score}/{len(st.session_state.quiz)}")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔁 More Quiz"):
            st.session_state.show_quiz = False
            start_quiz()
            st.rerun()

    with col2:
        if st.button("🔄 Change Topic"):
            st.session_state.quiz = []
            st.session_state.show_quiz = False
            st.session_state.content_shown = False
            st.session_state.quiz_submitted = False
            st.rerun()

    saved = track_progress(name, grade, subject, topic, st.session_state.quiz, score)
    st.info(f"Saved: {saved['correct']}/{saved['total']} ({saved['percent']}%)")

    overall = compute_overall()
    st.subheader("📊 Overall Performance")
    for row in overall:
        st.write(f"{row['name']} → {row['percent']}%")