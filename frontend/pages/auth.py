import streamlit as st
import requests
from datetime import datetime
from utils.constants import API_BASE

# ================= API =================
def login_api(phone, password):
    res = requests.post(
        f"{API_BASE}/auth/login",
        headers={
            "accept": "application/json",
            "Content-Type": "application/json",
        },
        json={
            "phone": phone.strip(),
            "password": password.strip()
        },
        timeout=15
    )
    res.raise_for_status()
    return res.json()


# ================= AUTH PAGES =================
def login_page():
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.header("Login")

        with st.form("login_form"):
            phone = st.text_input("Phone")
            password = st.text_input("Password", type="password")
            c1, c2 = st.columns(2)
            login = c1.form_submit_button("Login")
            signup = c2.form_submit_button("Signup")

        if login:
            try:
                data = login_api(phone, password)
                st.session_state.token = data["access_token"]
                st.session_state.logged_in = True
                st.rerun()
            except Exception as e:
                st.error("Invalid credentials")

        if signup:
            st.session_state.auth_page = "signup"
            st.rerun()


def signup_page():
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.header("Signup")
        st.info("Signup flow can be added here")
        if st.button("Back to Login"):
            st.session_state.auth_page = "login"
            st.rerun()


