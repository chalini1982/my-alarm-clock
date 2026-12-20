import streamlit as st
from datetime import datetime
import time
from zoneinfo import ZoneInfo

# Anchor to Perth local time
PERTH_TZ = ZoneInfo("Australia/Perth")

st.set_page_config(page_title="My Custom Alarm Clock", page_icon="⏰", layout="centered")
st.title("⏰ My Custom Alarm Clock")

# Store multiple alarms in session memory
if "alarms" not in st.session_state:
    st.session_state.alarms = []

# 1. Add a New Alarm (Supports multiple alarms & day schedules)
with st.form("add_alarm_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        alarm_time = st.time_input("Set Alarm Time")
    with col2:
        label = st.text_input("Label", placeholder="Wake up / School / Medicine")

    days = st.multiselect(
        "Repeat on Days",
        ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        default=["Mon", "Tue", "Wed", "Thu", "Fri"]
    )
    submitted = st.form_submit_button("➕ Add Alarm", use_container_width=True)

    if submitted and days:
        st.session_state.alarms.append({
            "time": alarm_time.strftime("%H:%M"),
            "label": label or "Alarm",
            "days": days,
            "active": True
        })
        st.success(f"Alarm set for {alarm_time.strftime('%I:%M %p')}!")

st.divider()

# 2. Show Active Alarms
st.subheader("Your Scheduled Alarms")
if not st.session_state.alarms:
    st.info("No alarms set yet. Add one above!")
else:
    for idx, alarm in enumerate(st.session_state.alarms):
        c1, c2, c3 = st.columns([3, 2, 1])
        c1.write(f"**{alarm['time']}** — {alarm['label']}")
        c2.write(", ".join(alarm["days"]))
        if c3.button("🗑️", key=f"del_{idx}"):
            st.session_state.alarms.pop(idx)
            st.rerun()

# 3. Live Perth Clock & Alarm Trigger
now = datetime.now(PERTH_TZ)
current_hhmm = now.strftime("%H:%M")
current_day = now.strftime("%a")

st.metric("Current Perth Time", now.strftime("%I:%M:%S %p (%a)"))

# Check if any active alarm matches right now
for alarm in st.session_state.alarms:
    if alarm["active"] and alarm["time"] == current_hhmm and current_day in alarm["days"]:
        st.error(f"🔔 ALARM RINGING: {alarm['label']} ({alarm['time']})!")
        # Play an audio chime in the browser
        st.audio("https://cdn.jsdelivr.net/gh/wanniethecharacter/mp3-files@main/We%20Wish%20You%20a%20Merry%20Christmas.mp3", autoplay=True)

# Refresh every second while open
time.sleep(1)
st.rerun()
