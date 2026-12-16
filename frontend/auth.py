import streamlit as st
from frontend.api_client import signup_user, login_user


def render_auth_page():

    st.title("Welcome to Multi-Tenant RAG Platform")

    login_tab, signup_tab = st.tabs(["Login", "Register"])

    # LOGIN
    with login_tab:

        st.subheader("Login to your account")

        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not email or not password:
                st.warning("Please enter email and password.")

            else:
                try:
                    response = login_user(email.strip(), password)

                    if response.status_code == 200:
                        data = response.json()

                        st.session_state["access_token"] = data["access_token"]
                        st.session_state["refresh_token"] = data["refresh_token"]
                        st.session_state["user_id"] = data["user_id"]
                        st.session_state["authenticated"] = True

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error(f"Login failed: {response.status_code}")
                        st.write(response.text)

                except Exception as e:
                    st.error(f"Connection error: {e}")

    # REGISTRATION
    with signup_tab:

        st.subheader("Create a new account")

        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        if st.button("Register", use_container_width=True):

            if not new_email or not new_password:
                st.warning("Please enter email and password.")

            elif len(new_password) < 8:
                st.warning("Password must contain at least 8 characters.")

            else:
                try:
                    response = signup_user(new_email, new_password)

                    if response.status_code == 200:
                        st.success(
                            "Registration successful! Check your email if confirmation is required."
                        )
                    else:
                        st.error(
                            response.json().get("detail", "Registration failed.")
                        )

                except Exception as e:
                    st.error(f"Connection error: {e}")