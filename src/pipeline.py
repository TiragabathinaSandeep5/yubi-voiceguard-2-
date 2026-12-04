"""Orchestrate policy checks, ML review signal and call-level results."""
from src.classifier import batch_review_probabilities,train_classifier
from src.policy_engine import PolicyEngine
from src.risk_scoring import score_call
def audit_calls(records,training_path=None,model=None,policy_engine=None):
    if not records: return []
    if model is None: model=train_classifier(training_path) if training_path else train_classifier()
    engine=policy_engine or PolicyEngine()
    probabilities=batch_review_probabilities(model,[r["transcript"] for r in records])
    output=[]
    for record,probability in zip(records,probabilities):
        findings=engine.evaluate(record); score,level,decision=score_call(findings,probability)
        output.append({**record,"ml_review_probability":round(probability,4),"risk_score":score,"risk_level":level,"decision":decision,"findings":findings,"finding_count":len(findings)})
    return output
