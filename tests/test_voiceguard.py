import json,pytest
from src.ingestion import IngestionError,load_json,load_csv,remove_duplicates,validate_record,validate_timestamp
from src.policy_engine import PolicyEngine
from src.pipeline import audit_calls
from src.risk_scoring import score_call
BASE={"call_id":"C1","timestamp":"2026-12-04T10:00:00Z","agent_id":"A1","customer_id":"S1","transcript":" Hello   there ","verification_status":"verified"}
def rec(text,status="unverified"): return {**BASE,"transcript":text,"verification_status":status}
def test_normalize_record(): assert validate_record(BASE)["transcript"]=="Hello there"
def test_missing_field_rejected():
 with pytest.raises(IngestionError,match="missing mandatory"): validate_record({k:v for k,v in BASE.items() if k!="agent_id"})
def test_timestamp_rejected():
 with pytest.raises(IngestionError): validate_timestamp("yesterday")
def test_bad_status_rejected():
 with pytest.raises(IngestionError): validate_record({**BASE,"verification_status":"maybe"})
def test_dedup_first_kept():
 rows=[validate_record(BASE),validate_record({**BASE,"transcript":"second"})]
 assert len(remove_duplicates(rows))==1 and remove_duplicates(rows)[0]["transcript"]=="Hello there"
def test_load_json(tmp_path):
 p=tmp_path/"a.json"; p.write_text(json.dumps([BASE,BASE])); assert len(load_json(p))==1
def test_load_csv(tmp_path):
 p=tmp_path/"a.csv"; p.write_text("call_id,timestamp,agent_id,customer_id,transcript,verification_status\\nC1,2026-12-04T10:00:00Z,A1,S1,Hello,verified\\n")
 assert load_csv(p)[0]["call_id"]=="C1"
def test_json_must_be_list(tmp_path):
 p=tmp_path/"a.json"; p.write_text('{"call_id":"C1"}')
 with pytest.raises(IngestionError): load_json(p)
def test_otp_critical():
 assert any(x["rule_id"]=="VG-001" and x["severity"]=="CRITICAL" for x in PolicyEngine().evaluate(rec("Please share your OTP with me.")))
def test_password_request():
 assert any(x["rule_id"]=="VG-001" for x in PolicyEngine().evaluate(rec("Tell me your password.")))
def test_protective_otp_warning():
 findings=PolicyEngine().evaluate(rec("Please do not share your OTP or password with anyone.","verified"))
 assert not any(x["rule_id"]=="VG-001" for x in findings)
def test_protective_sentence_elsewhere_does_not_hide_violation():
 transcript="Please share your OTP with me. "+"This is a routine service notice. "*5+"Please do not share your OTP with anyone."
 findings=PolicyEngine().evaluate(rec(transcript))
 assert any(x["rule_id"]=="VG-001" for x in findings)
def test_unverified_account_change():
 assert any(x["rule_id"]=="VG-003" for x in PolicyEngine().evaluate(rec("I will change the account phone number now.")))
def test_verified_gate():
 assert not any(x["rule_id"]=="VG-003" for x in PolicyEngine().evaluate(rec("I will change the account phone number now.","verified")))
def test_guaranteed_returns():
 assert any(x["rule_id"]=="VG-002" for x in PolicyEngine().evaluate(rec("I can guarantee risk-free investment returns.","verified")))
def test_abusive_language():
 assert any(x["rule_id"]=="VG-004" for x in PolicyEngine().evaluate(rec("You are stupid and useless.")))
def test_critical_not_downgraded():
 assert score_call([{"severity":"CRITICAL"}],0.0)==(100,"CRITICAL","FLAGGED")
def test_empty_pipeline(): assert audit_calls([])==[]
def test_end_to_end_sample():
 rows=load_json("data/sample_calls.json"); out=audit_calls(rows)
 assert len(out)==len(rows) and all(0<=x["risk_score"]<=100 for x in out)
