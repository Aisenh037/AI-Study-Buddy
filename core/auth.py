import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY")

def _ensure_session():
    if "user" not in st.session_state:
        st.session_state.user = None

def _init_supabase():
    if SUPABASE_URL and SUPABASE_KEY:
        try:
            from supabase import create_client
            return create_client(SUPABASE_URL, SUPABASE_KEY)
        except Exception:
            pass
    return None

def login_tab() -> None:
    """Render login form with Supabase auth."""
    _ensure_session()
    client = _init_supabase()
    if not client:
        st.warning("Supabase not configured. Using demo mode.")
        st.subheader("Login (local demo)")
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login", key="login_btn"):
            if username and username.strip():
                st.session_state.user = {"username": username.strip(), "id": username.strip()}
                st.success(f"Logged in as {username.strip()}")
            else:
                st.error("Enter a username to login (demo).")
        return

    st.subheader("Login")
    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login", key="login_btn"):
        if email and password:
            try:
                resp = client.auth.sign_in_with_password({"email": email, "password": password})
                user = resp.user
                if user:
                    st.session_state.user = {"email": user.email, "id": user.id, "username": user.email.split('@')[0]}
                    st.success(f"Logged in as {user.email}")
                    st.rerun()
                else:
                    st.error("Login failed.")
            except Exception as e:
                error_msg = str(e)
                if "Email not confirmed" in error_msg:
                    st.error("Email not confirmed. Please check your email and confirm your account before logging in.")
                else:
                    st.error(f"Login error: {error_msg}")
        else:
            st.error("Enter email and password.")

def signup_tab() -> None:
    """Render signup form with Supabase auth."""
    _ensure_session()
    client = _init_supabase()
    if not client:
        st.warning("Supabase not configured. Using demo mode.")
        st.subheader("Sign up (local demo)")
        username = st.text_input("Choose username", key="signup_user")
        password = st.text_input("Choose password", type="password", key="signup_pass")
        if st.button("Sign up", key="signup_btn"):
            if username and username.strip():
                st.session_state.user = {"username": username.strip(), "id": username.strip()}
                st.success(f"Account created (demo). Logged in as {username.strip()}")
            else:
                st.error("Enter a username to sign up (demo).")
        return

    st.subheader("Sign up")
    email = st.text_input("Email", key="signup_email")
    password = st.text_input("Password", type="password", key="signup_pass")
    if st.button("Sign up", key="signup_btn"):
        if email and password:
            try:
                resp = client.auth.sign_up({"email": email, "password": password})
                user = resp.user
                if user:
                    st.session_state.user = {"email": user.email, "id": user.id, "username": user.email.split('@')[0]}
                    st.success(f"Account created for {user.email}. Please check your email for confirmation link and login after confirming.")
                    st.info("Note: Supabase requires email confirmation. Confirm before logging in.")
                    st.rerun()
                else:
                    st.error("Signup failed.")
            except Exception as e:
                st.error(f"Signup error: {str(e)}")
        else:
            st.error("Enter email and password.")

def display_user_info() -> None:
    """Show current user info and allow logout."""
    _ensure_session()
    client = _init_supabase()
    if st.session_state.user:
        st.markdown(f"**User:** {st.session_state.user.get('email', st.session_state.user.get('username'))}")
        if st.button("Logout", key="logout_btn"):
            if client:
                try:
                    client.auth.sign_out()
                except Exception:
                    pass
            st.session_state.user = None
            st.success("Logged out.")
            st.rerun()
    else:
        st.info("Not logged in. Use Login / Sign up.")
