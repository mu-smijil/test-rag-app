
import streamlit as st
import hashlib
import hmac
import secrets
import uuid
import re

from database import create_user, get_user


ITERATIONS = 600_000


def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(32)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return password_hash.hex(), salt.hex()


def verify_password(password, salt, stored_hash):

    try:
        password_hash, _ = hash_password(
            password,
            bytes.fromhex(salt)
        )

        return hmac.compare_digest(
            password_hash,
            stored_hash
        )

    except (ValueError, TypeError):
        return False


def register_user(username, password):

    username = username.strip().lower()

    if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
        return False, "Username must be 3-30 characters and contain only letters, numbers or underscores."

    if len(password) < 12:
        return False, "Password must contain at least 12 characters."

    password_hash, salt = hash_password(password)

    user_id = str(uuid.uuid4())

    success = create_user(
        user_id,
        username,
        password_hash,
        salt
    )

    if not success:
        return False, "Username already exists."

    return True, "Account created successfully!"


def authenticate(username, password):

    username = username.strip().lower()

    user = get_user(username)

    if not user:
        return None

    if verify_password(
        password,
        user["salt"],
        user["password_hash"]
    ):
        return {
            "id": user["id"],
            "username": user["username"]
        }

    return None


def login():

    st.title("🔐 AI Assistant")
    st.caption("Sign in to access your workspace.")

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    with login_tab:

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                user = authenticate(
                    username,
                    password
                )

                if user:

                    st.session_state.authenticated = True
                    st.session_state.user_id = user["id"]
                    st.session_state.username = user["username"]

                    st.rerun()

                else:
                    st.error("Invalid username or password.")

    with register_tab:

        with st.form("register_form"):

            new_username = st.text_input(
                "Choose username"
            )

            new_password = st.text_input(
                "Choose password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:

                if new_password != confirm_password:

                    st.error("Passwords do not match.")

                else:

                    success, message = register_user(
                        new_username,
                        new_password
                    )

                    if success:
                        st.success(
                            "Account created! Please log in."
                        )
                    else:
                        st.error(message)


def require_authentication():

    if not st.session_state.get("authenticated", False):

        login()
        st.stop()


def logout():

    # Clear user-specific session information
    for key in list(st.session_state.keys()):
        del st.session_state[key]

    st.rerun()
