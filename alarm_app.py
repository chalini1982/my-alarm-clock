import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime, timedelta
import time
from zoneinfo import ZoneInfo

# Anchor to Perth local time
PERTH_TZ = ZoneInfo("Australia/Perth")

st.set_page_config(page_title="My Custom Alarm Clock", page_icon="⏰", layout="centered")
st.title("⏰ My Custom Alarm Clock")

# Keep mobile screen awake while this alarm app is open
components.html(
    """
    <script>
      async function keepScreenAwake() {
        try {
          if ('wakeLock' in navigator) {
            await navigator.wakeLock.request('screen');
          }
        } catch (err) {
          console.log('Wake Lock error:', err);
        }
      }
      keepScreenAwake();
      document.addEventListener('visibilitychange', () => {
        if (document.visibilityState === 'visible') keepScreenAwake();
      });
    </script>
    """,
    height=0,
)

# Helper function to speak any text out loud on the phone/browser
def speak_text(text_to_read):
    safe_text = text_to_read.replace('"', '').replace("'", "")
    components.html(
        f"""
        <script>
          window.speechSynthesis.cancel();
          const msg = new SpeechSynthesisUtterance("{safe_text}");
          msg.rate = 0.95;
          msg.pitch = 1.0;
          window.speechSynthesis.speak(msg);
        </script>
        """,
        height=0,
    )

# Store multiple alarms in session memory
if "alarms" not in st.session_state:
    st.session_state.alarms = []

# Button to unlock audio on mobile browsers & test the voice
if st.button("🔊 Enable & Test Spoken Voice", use_container_width=True):
    speak_text("Voice enabled! Your alarm clock will read your labels out loud.")
    st.success("Audio unlocked! Your phone will speak your alarm labels when they ring.")

# 1. Add a New Alarm
with st.form("add_alarm_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        alarm_time = st.time_input("Set Alarm Time")
    with col2:
        label = st.text_input("Alarm Message to Speak", placeholder="Time to check the oven!")

    days = st.multiselect(
        "Repeat on Days",
        ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        default=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    )
    submitted = st.form_submit_button("➕ Add Alarm", use_container_width=True)

    if submitted and days:
        st.session_state.alarms.append({
            "time": alarm_time.strftime("%H:%M"),
            "label": label or "Alarm ringing!",
            "days": days,
            "active": True
        })
        st.success(f"Alarm set for {alarm_time.strftime('%I:%M %p')}!")

st.divider()

# 2. Show Scheduled Alarms
st.subheader("Your Scheduled Alarms")
if not st.session_state.alarms:
    st.info("No alarms set yet. Add one above!")
else:
    for idx, alarm in enumerate(st.session_state.alarms):
        c1, c2, c3 = st.columns([3, 2, 1])
        status_icon = "🔔" if alarm["active"] else "⏸️"
        c1.write(f"{status_icon} **{alarm['time']}** — {alarm['label']}")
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
for idx, alarm in enumerate(st.session_state.alarms):
    if alarm["active"] and alarm["time"] == current_hhmm and current_day in alarm["days"]:
        st.error(f"🔔 ALARM RINGING: {alarm['label']} ({alarm['time']})!")

        # Speak every 5 seconds during the alarm minute so words don't overlap
        if now.second % 5 == 0:
            speak_text(f"Alarm! {alarm['label']}")

        # Stop and Snooze buttons side-by-side
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("⏹️ Stop Alarm", key=f"stop_{idx}", use_container_width=True):
                alarm["active"] = False
                st.rerun()
        with btn_col2:
            if st.button("💤 Snooze (5 mins)", key=f"snooze_{idx}", use_container_width=True):
                alarm["active"] = False
                snooze_dt = now + timedelta(minutes=5)
                st.session_state.alarms.append({
                    "time": snooze_dt.strftime("%H:%M"),
                    "label": f"Snoozed: {alarm['label']}",
                    "days": [snooze_dt.strftime("%a")],
                    "active": True
                })
                st.toast(f"Snoozed until {snooze_dt.strftime('%I:%M %p')}!")
                st.rerun()

# Refresh every second while open
time.sleep(1)
st.rerun()
