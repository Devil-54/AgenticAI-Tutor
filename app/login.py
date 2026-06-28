import streamlit as st
import json
import os

# users.json same folder me rahe
USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")


def load_users():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            json.dump({}, f)
        return {}

    with open(USERS_FILE, "r") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)


def login_page():
    st.title("🎓 Agentic AI Tutor")

    # -------- Session safety --------
    st.session_state.setdefault("logged_in", False)
    st.session_state.setdefault("username", "")
    st.session_state.setdefault("auth_mode", "Login")

    # -------- Toggle buttons --------
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔐 Login"):
            st.session_state.auth_mode = "Login"
    with col2:
        if st.button("📝 Register"):
            st.session_state.auth_mode = "Register"

    st.divider()

    users = load_users()

    # ================= LOGIN =================
    if st.session_state.auth_mode == "Login":
        st.subheader("🔐 Student Login")

        username = st.text_input("👤 Username")
        password = st.text_input("🔑 Password", type="password")

        if st.button("Login Now"):
            if not username or not password:
                st.warning("⚠️ Please enter username and password")
            elif username in users and users[username] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success("✅ Login successful!")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")

    # ================= REGISTER =================
    else:
        st.subheader("📝 Create New Account")

        new_user = st.text_input("👤 Choose Username")
        new_pass = st.text_input("🔑 Choose Password", type="password")
        confirm_pass = st.text_input("🔁 Confirm Password", type="password")

        if st.button("Create Account"):
            if not new_user or not new_pass or not confirm_pass:
                st.warning("⚠️ All fields are required")
            elif new_user in users:
                st.error("❌ Username already exists")
            elif new_pass != confirm_pass:
                st.error("❌ Passwords do not match")
            else:
                users[new_user] = new_pass
                save_users(users)
                st.success("✅ Account created successfully! Please login.")
                st.session_state.auth_mode = "Login"
                st.rerun()
