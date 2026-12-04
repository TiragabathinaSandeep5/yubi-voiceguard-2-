"""Export JSON/CSV reports and aggregate metrics."""
import csv,json
from collections import Counter
from pathlib import Path
def summarize(results):
    decisions=Counter(r["decision"] for r in results); severity=Counter(r["risk_level"] for r in results)
    return {"total_calls":len(results),"safe_calls":decisions.get("SAFE",0),"review_calls":decisions.get("REVIEW",0),"flagged_calls":decisions.get("FLAGGED",0),"decision_distribution":dict(decisions),"severity_distribution":dict(severity)}
def write_reports(results,output_dir):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    jp=out/"audit_results.json"; cp=out/"audit_results.csv"; sp=out/"summary.json"
    jp.write_text(json.dumps(results,indent=2),encoding="utf-8")
    fields=["call_id","timestamp","agent_id","customer_id","verification_status","risk_score","risk_level","decision","ml_review_probability","finding_count","transcript"]
    with cp.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=fields); writer.writeheader()
        for row in results: writer.writerow({k:row.get(k,"") for k in fields})
    sp.write_text(json.dumps(summarize(results),indent=2),encoding="utf-8")
    return {"json":str(jp),"csv":str(cp),"summary":str(sp)}
