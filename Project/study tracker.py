
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="Study Tracker",
    layout="wide"
)

conn = sqlite3.connect("study.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS study (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    hours REAL,
    day TEXT
)
""")
conn.commit()

st.title("Study Tracker")
st.caption("A simple record of your learning.")

# Sidebar
st.sidebar.header("New Session")

subject = st.sidebar.selectbox(
    "Subject",
    ["Python", "Mathematics", "Physics", "English", "Other"]
)

hours = st.sidebar.number_input(
    "Hours studied",
    min_value=0.0,
    max_value=24.0,
    step=0.5
)

day = st.sidebar.date_input("Date", date.today())

if st.sidebar.button("Save"):
    if hours > 0:
        conn.execute(
            "INSERT INTO study (subject, hours, day) VALUES (?, ?, ?)",
            (subject, hours, day.isoformat())
        )
        conn.commit()
        st.rerun()

# Load data
df = pd.read_sql_query("SELECT * FROM study", conn)

# Daily goal
goal = 4

today = date.today().isoformat()

today_hours = (
    df[df["day"] == today]["hours"].sum()
    if not df.empty else 0
)

total_hours = df["hours"].sum() if not df.empty else 0

# Main dashboard
st.divider()

col1, col2 = st.columns(2)

col1.metric("Today", f"{today_hours:.1f} hours")
col2.metric("Total study time", f"{total_hours:.1f} hours")

st.subheader("Daily goal")

st.progress(min(today_hours / goal, 1.0))
st.caption(f"{today_hours:.1f} of {goal} hours")

st.divider()

if not df.empty:

    st.subheader("Study overview")

    subject_data = df.groupby("subject")["hours"].sum()
    st.bar_chart(subject_data)

    st.subheader("Recent sessions")

    st.dataframe(
        df[["day", "subject", "hours"]].sort_values(
            "day", ascending=False
        ),
        hide_index=True,
        use_container_width=True
    )

else:
    st.write("No study sessions recorded yet.")

st.divider()
st.caption("Study Tracker")

