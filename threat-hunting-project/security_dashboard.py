import streamlit as st
import datetime
import time
from collections import defaultdict



# ---------------- DARK HACKER UI ----------------
st.markdown("""
<style>
.stApp {background-color: #0b0f0c; color: #00ff9f;}
h1, h2, h3 {color: #00ff9f;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
@keyframes pulse {
    0% {opacity: 1;}
    50% {opacity: 0.3;}
    100% {opacity: 1;}
}

.live-indicator {
    color: red;
    font-weight: bold;
    animation: pulse 1s infinite;
}
</style>
""", unsafe_allow_html=True)

st.title("🛡️ CYBER SECURITY OPERATIONS CENTER")

# ---------------- ALERT SOUND ----------------
def play_alert_sound():
    st.markdown("""
    <audio autoplay>
        <source src="https://www.soundjay.com/buttons/sounds/beep-07.mp3" type="audio/mpeg">
    </audio>
    """, unsafe_allow_html=True)

# ---------------- POPUP NOTIFICATION ----------------
def show_notification(message):
    st.markdown(f"""
    <div style="
        position: fixed;
        top: 20px;
        right: 20px;
        background-color: #ff0033;
        color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 0 15px red;
        z-index: 9999;
    ">
        🚨 {message}
    </div>
    """, unsafe_allow_html=True)

# ---------------- SOC LOGIN ----------------
SEC_USER = "soc_admin"
SEC_PASS = "secure123"

if "auth" not in st.session_state:
    st.session_state.auth = False

if not st.session_state.auth:
    st.subheader("🔐 SOC LOGIN")

    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user == SEC_USER and pwd == SEC_PASS:
            st.session_state.auth = True
            st.rerun()
        else:
            st.error("Invalid Credentials")

    st.stop()

# ---------------- SYSTEM CONTROL ----------------
st.sidebar.markdown("### ⚙️ System Control")
live_mode = st.sidebar.toggle("Enable Live Monitoring", value=True)

# ---------------- LOAD LOGS ----------------
log_file = "logs/access_logs.txt"

try:
    with open(log_file, "r") as f:
        lines = f.readlines()
except:
    lines = []

# ---------------- PARSE LOG ----------------
def parse_log(line):
    try:
        parts = line.strip().split()
        return {
            "time": parts[0] + " " + parts[1],
            "system": parts[2].split("=")[1],
            "user": parts[3].split("=")[1],
            "ip": parts[4].split("=")[1],
            "event": parts[5].split("=")[1],
            "extra": " ".join(parts[6:])
        }
    except:
        return None

logs = [parse_log(line) for line in lines if parse_log(line)]

# ---------------- THREAT HUNTING ----------------
failed_counts = defaultdict(int)
file_access_count = defaultdict(int)
user_ips = defaultdict(set)

alerts = []
risk_scores = defaultdict(int)

for log in logs:

    user = log["user"]

    # -------- BRUTE FORCE --------
    if log["event"] == "LOGIN_FAILED":
        failed_counts[user] += 1
        if failed_counts[user] >= 5:
            alerts.append((user, "BRUTE FORCE", 50))

    # -------- ODD LOGIN TIME --------
    if log["event"] == "LOGIN_SUCCESS":
        time_obj = datetime.datetime.strptime(log["time"], "%Y-%m-%d %H:%M:%S")
        if 0 <= time_obj.hour <= 4:
            alerts.append((user, "ODD LOGIN TIME", 20))

    # -------- DATA EXFILTRATION --------
    if log["event"] == "FILE_ACCESS":
        file_access_count[user] += 1
        if file_access_count[user] >= 3:
            alerts.append((user, "DATA EXFILTRATION", 40))

    # -------- SUSPICIOUS COMMAND --------
    if log["event"] == "CMD_EXEC":
        if "curl" in log["extra"]:
            alerts.append((user, "SUSPICIOUS COMMAND", 30))

    # -------- MULTIPLE IP ACCESS --------
    user_ips[user].add(log["ip"])
    if len(user_ips[user]) >= 3:
        alerts.append((user, "MULTIPLE IP ACCESS", 30))

# ---------------- RISK SCORING ----------------
for user, threat, score in alerts:
    risk_scores[user] += score

def classify(score):
    if score >= 80:
        return "HIGH"
    elif score >= 50:
        return "MEDIUM"
    return "LOW"

# ---------------- DISPLAY ----------------
st.subheader("🚨 ACTIVE THREATS")

high_threat_detected = False

for user, score in risk_scores.items():
    level = classify(score)

    if level == "HIGH":
        high_threat_detected = True
        st.error(f"{user} → HIGH RISK ({score})")

# 🔊 Trigger sound + popup

# ---------------- CHART ----------------
st.subheader("📊 Risk Overview")
st.bar_chart(risk_scores)

# ---------------- BLOCKED USERS ----------------
st.subheader("🚫 Blocked Users")

try:
    with open("data/blocked_users.txt", "r") as f:
        blocked = f.read().splitlines()
    for user in blocked:
        st.error(f"{user} is BLOCKED")
except:
    st.write("No blocked users")

# ---------------- TIMELINE ----------------
st.subheader("📅 Activity Timeline")
for line in lines[-20:]:
    st.text(line)

# ---------------- AUTO REFRESH ----------------
if live_mode:
    st.markdown('<p class="live-indicator">🔴 LIVE MONITORING ACTIVE</p>', unsafe_allow_html=True)
else:
    st.markdown("⏸️ Monitoring Paused")
