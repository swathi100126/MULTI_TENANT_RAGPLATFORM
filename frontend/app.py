import streamlit as st

from frontend.auth import render_auth_page
from frontend.dashboard import render_dashboard
from frontend.chatbot import render_chatbot_page


st.set_page_config(
    page_title="Multi-Tenant RAG Platform",
    page_icon="🤖",
    layout="wide"
)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False


if not st.session_state.authenticated:

    render_auth_page()

else:

    render_dashboard()

    st.divider()

    render_chatbot_page()

    st.divider()

    if st.button("Logout"):
        st.session_state.clear()
        st.rerun()