import streamlit as st
import time
import datetime
import random


# ---------------- DARK UI ----------------
st.markdown("""
<style>
.stApp {background-color: #0b0f0c; color: #00ff9f;}
h1, h2, h3 {color: #00ff9f; text-align: center;}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "failed_attempts" not in st.session_state:
    st.session_state.failed_attempts = 0

# ---------------- USER DATABASE ----------------
users = {
    "alice": "1234",
    "bob": "password",
    "admin": "admin123"
}

# ---------------- LOG FUNCTION ----------------
def log_event(event_type, username, system="HR-PC01", extra=""):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ip = f"192.168.1.{random.randint(1,255)}"
    log_line = f"{timestamp} SYSTEM={system} USER={username} IP={ip} EVENT={event_type} {extra}\n"

    with open("logs/access_logs.txt", "a") as f:
        f.write(log_line)

# ---------------- LOGIN SCREEN ----------------
if not st.session_state.logged_in:

    st.title("🔐 EMPLOYEE ACCESS TERMINAL")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            # Load blocked users
            try:
                with open("data/blocked_users.txt", "r") as f:
                    blocked = f.read().splitlines()
            except:
                blocked = []

            if username in blocked:
                st.error("🚫 ACCESS DENIED: USER BLOCKED")
                st.stop()

            if username in users and users[username] == password:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.failed_attempts = 0

                log_event("LOGIN_SUCCESS", username)
                st.rerun()

            else:
                st.session_state.failed_attempts += 1
                log_event("LOGIN_FAILED", username)

                st.error(f"❌ LOGIN FAILED ({st.session_state.failed_attempts}/5)")

                # Block user after 5 attempts
                if st.session_state.failed_attempts >= 5:
                    with open("data/blocked_users.txt", "a") as f:
                        f.write(username + "\n")

                    st.error("🚫 USER BLOCKED AFTER MULTIPLE FAILED ATTEMPTS")
                    st.stop()

# ---------------- DASHBOARD AFTER LOGIN ----------------
else:
    st.title("🟢 ACCESS GRANTED")
    st.markdown("### 📂 ENTERPRISE NETWORK STORAGE")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.text("Connecting to network...")
        time.sleep(1)
        st.text("Loading directories...")
        time.sleep(1)

        # Simulate activity logs
        log_event("FILE_ACCESS", st.session_state.username, extra="FILE=sensitive.txt")
        log_event("CMD_EXEC", st.session_state.username, extra="CMD=curl http://malicious.com")

        st.markdown("### 📁 Finance")
        st.write("💰 Budget")
        st.write("📊 Reports")

        st.markdown("### 📁 HR")
        st.write("👥 Employee Records")

        st.markdown("### 📁 IT")
        st.write("🖥️ System Config")
        st.write("🔐 Credentials")

        st.warning("⚠️ All activities are monitored")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

