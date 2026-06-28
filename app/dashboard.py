import streamlit as st
from gtts import gTTS
import tempfile

from content_engine import get_topic_content
from quiz_generator import generate_quiz, parse_quiz
from translator import translate_content
from api_utils import clean_text_for_speech, get_explanation
from tracker import track_progress, compute_overall

# ------------------ Session State Init ------------------
if "quiz" not in st.session_state:
    st.session_state.quiz = []

if "show_quiz" not in st.session_state:
    st.session_state.show_quiz = False

if "content_shown" not in st.session_state:
    st.session_state.content_shown = False

if "quiz_only_mode" not in st.session_state:
    st.session_state.quiz_only_mode = False

# 🔥 NEW: quiz counter (VERY IMPORTANT)
if "quiz_counter" not in st.session_state:
    st.session_state.quiz_counter = 0

# 🔥 Learning Streak & Badges
if "learning_streak" not in st.session_state:
    st.session_state.learning_streak = 0

if "badges" not in st.session_state:
    st.session_state.badges = []

# ------------------ UI ------------------
st.title("📘 Agentic AI Tutor for Class 1–10")

# 🏆 Badges
if st.session_state.badges:
    st.subheader("🏆 Achievements")
    for badge in st.session_state.badges:
        st.markdown(f"🏅 **{badge}**")

name = st.text_input("Enter your name")
grade = st.selectbox("Select Grade", list(range(1, 11)))
subject = st.selectbox("Subject", ["Math", "Science", "English", "EVS"])

languages = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Tamil": "ta",
    "Bengali": "bn",
    "Telugu": "te",
    "Kannada": "kn",
}

language = st.selectbox("Preferred Language", list(languages.keys()))
selected_lang_code = languages[language]

topic = st.text_input("Enter the topic you want to learn")
level = st.selectbox("Difficulty Level", ["easy", "medium", "hard"])
num_questions = st.slider("Number of Quiz Questions", 1, 10, 5)

# ------------------ Teach Me ------------------
if st.button("Teach Me!"):
    st.session_state.quiz_only_mode = False
    st.session_state.content_shown = False
    st.session_state.show_quiz = False
    st.session_state.quiz = []

# ------------------ CONTENT (ONLY ONCE) ------------------
if topic and not st.session_state.content_shown and not st.session_state.quiz_only_mode:
    content = get_topic_content(subject, topic, grade)
    translated = translate_content(content, selected_lang_code)

    st.subheader("📖 Topic Explanation")
    st.write(translated)

    explanation = get_explanation(f"Explain {topic} in {level} way")
    st.subheader("📘 AI Explanation")
    st.markdown(explanation)

    cleaned = clean_text_for_speech(explanation)
    tts = gTTS(text=cleaned, lang=selected_lang_code)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        tts.save(tmp.name)
        st.audio(tmp.name)

    st.session_state.content_shown = True

# ------------------ QUIZ GENERATOR ------------------
def start_quiz():
    st.session_state.quiz_counter += 1  # 🔥 FORCE NEW QUIZ
    quiz_data = generate_quiz(topic, level, num_questions)
    st.session_state.quiz = parse_quiz(quiz_data)
    st.session_state.show_quiz = True

if st.session_state.content_shown and not st.session_state.show_quiz:
    start_quiz()

# ------------------ Quiz Section ------------------
if st.session_state.show_quiz and st.session_state.quiz:
    st.subheader("📝 Quiz Time")

    for idx, q in enumerate(st.session_state.quiz):
        ans = st.radio(
            f"**Q{idx+1}. {q['question']}**",
            q["options"],
            key=f"user_answer_{st.session_state.quiz_counter}_{idx}"  # 🔥 UNIQUE KEY
        )
        st.session_state.quiz[idx]["user_choice_index"] = q["options"].index(ans)

# ------------------ Submit Answers ------------------
if st.button("Submit Answers") and st.session_state.quiz:
    score = sum(
        1 for q in st.session_state.quiz
        if q.get("user_choice_index") == q.get("correct_index")
    )

    st.success(f"✅ Your Score: {score}/{len(st.session_state.quiz)}")

    percentage = (score / len(st.session_state.quiz)) * 100
    if percentage >= 60:
        st.session_state.learning_streak += 1
    else:
        st.session_state.learning_streak = 0

    if st.session_state.learning_streak == 3 and "Smart Learner" not in st.session_state.badges:
        st.session_state.badges.append("Smart Learner")
        st.balloons()

    st.subheader("🧠 Learn From Your Mistakes")
    wrong = False

    for idx, q in enumerate(st.session_state.quiz):
        if q["user_choice_index"] != q["correct_index"]:
            wrong = True
            st.markdown(f"### ❌ Question {idx+1}")
            st.write(q["question"])
            st.write(f"Correct Answer: {q['options'][q['correct_index']]}")

            explain = get_explanation(
                f"Explain simply for class {grade}: {q['question']} "
                f"Correct answer is {q['options'][q['correct_index']]}"
            )
            st.write(explain)

    if not wrong:
        st.success("🎉 Perfect! All answers correct!")

    # ------------------ NEXT ACTION ------------------
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔁 More Quiz (Same Topic)"):
            st.session_state.quiz_only_mode = True
            st.session_state.show_quiz = False
            st.session_state.quiz = []
            start_quiz()
            st.experimental_rerun()

    with col2:
        if st.button("🔄 Change Topic"):
            st.session_state.quiz = []
            st.session_state.show_quiz = False
            st.session_state.content_shown = False
            st.session_state.quiz_only_mode = False
            st.experimental_rerun()

    # ------------------ Progress ------------------
    saved = track_progress(name, grade, subject, topic, st.session_state.quiz, score)
    st.info(f"Saved: {saved['correct']}/{saved['total']} ({saved['percent']}%)")

    overall = compute_overall()
    st.subheader("📊 Overall Performance")
    for row in overall:
        st.write(f"{row['name']}: {row['percent']}%")
