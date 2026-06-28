import os
import sys
import streamlit as st

sys.path.append(os.path.dirname(__file__))

from login import login_page
import main_ui

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    login_page()
else:
    main_ui
