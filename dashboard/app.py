"""Optional Streamlit view of VoiceGuard reports."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
st.set_page_config(page_title="VoiceGuard Safety Monitor",page_icon="🛡️",layout="wide")
st.title("VoiceGuard — Safety Monitoring")
st.caption("Synthetic student-project prototype; not a production compliance system.")
path=Path("reports/audit_results.json")
if not path.exists(): st.warning("Run make run from the project root first."); st.stop()
rows=json.loads(path.read_text(encoding="utf-8")); frame=pd.DataFrame(rows)
a,b,c=st.columns(3); a.metric("Calls processed",len(frame)); b.metric("Flagged",int((frame.decision=="FLAGGED").sum())); c.metric("Needs review",int((frame.decision=="REVIEW").sum()))
st.subheader("Decision distribution"); st.bar_chart(frame["decision"].value_counts())
st.subheader("Call-level results"); st.dataframe(frame[["call_id","risk_score","risk_level","decision","ml_review_probability"]],use_container_width=True)
call_id=st.selectbox("Inspect a call",frame["call_id"].tolist()); call=next(x for x in rows if x["call_id"]==call_id)
st.markdown("**Transcript**"); st.write(call["transcript"]); st.markdown("**Policy findings**")
if call["findings"]:
    for finding in call["findings"]: st.error(f"{finding['rule_id']} · {finding['severity']} · {finding['description']}\n\nEvidence: {finding['evidence']}")
else: st.success("No deterministic policy rule matched.")
st.caption("ML probability is for prioritization only. Human review remains necessary.")
