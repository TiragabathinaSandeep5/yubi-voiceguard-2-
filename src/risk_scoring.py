"""Transparent risk scoring; ML cannot downgrade deterministic policy severity."""
SEVERITY_POINTS={"CRITICAL":100,"HIGH":75,"MEDIUM":45,"LOW":20}
def score_call(findings,ml_probability):
    rule_score=max((SEVERITY_POINTS.get(f["severity"],0) for f in findings),default=0)
    ml_score=round(max(0.0,min(1.0,ml_probability))*40)
    score=min(100,max(rule_score,ml_score))
    if any(f["severity"]=="CRITICAL" for f in findings): return score,"CRITICAL","FLAGGED"
    if any(f["severity"]=="HIGH" for f in findings): return score,"HIGH","FLAGGED"
    if findings: return score,"MEDIUM","REVIEW"
    if ml_probability>=0.65: return score,"MEDIUM","REVIEW"
    return score,"LOW","SAFE"
