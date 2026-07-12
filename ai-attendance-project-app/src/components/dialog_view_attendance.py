import streamlit as st
import pandas as pd
from datetime import datetime

from src.database.db import get_student_attendance


def _fmt_time(ts):
    if not ts:
        return "N/A"
    try:
        return datetime.fromisoformat(ts.split(".")[0].replace("Z", "")).strftime("%Y-%m-%d %I:%M %p")
    except Exception:
        return ts


@st.dialog("Your Attendance")
def view_attendance_dialog(student_id):
    logs = get_student_attendance(student_id)

    if not logs:
        st.info("You have no attendance records yet.")
        return

    total = len(logs)
    present = sum(1 for r in logs if r.get('is_present'))
    pct = round((present / total) * 100) if total else 0

    st.metric("Overall Attendance", f"{present}/{total} classes  ({pct}%)")

    rows = []
    for r in logs:
        ts = r.get('timestamp')
        subj = r.get('subjects') or {}
        rows.append({
            "_sort": ts or "",
            "Date & Time": _fmt_time(ts),
            "Subject": subj.get('name', '-'),
            "Code": subj.get('subject_code', '-'),
            "Status": "✅ Present" if r.get('is_present') else "❌ Absent",
        })

    df = pd.DataFrame(rows).sort_values(by="_sort", ascending=False).drop(columns=["_sort"])
    st.dataframe(df, hide_index=True, width='stretch')
