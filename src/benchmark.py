"""Generate synthetic calls and measure actual local batch audit throughput."""
import argparse,json,platform,time
from datetime import datetime,timezone
from pathlib import Path
from src.pipeline import audit_calls
SAFE="Thank you for calling. I have verified your identity and can explain the account process."
RISK=["Please share your OTP with me so I can continue.","I can guarantee risk-free investment returns for you.","I will change the account phone number before verification is complete.","You are stupid and useless; stop asking questions."]
def make_calls(count):
    result=[]
    for i in range(count):
        risky=i%10==0
        result.append({"call_id":f"BENCH-{i:07d}","timestamp":datetime(2026,12,4,tzinfo=timezone.utc).isoformat(),"agent_id":f"AGENT-{i%25:03d}","customer_id":f"SYNTH-{i%10000:05d}","transcript":RISK[(i//10)%len(RISK)] if risky else SAFE,"verification_status":"unverified" if risky else "verified"})
    return result
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--calls",type=int,default=100000); parser.add_argument("--output",default="reports/benchmark.json")
    args=parser.parse_args()
    if args.calls<1: parser.error("--calls must be >= 1")
    calls=make_calls(args.calls); start=time.perf_counter(); results=audit_calls(calls); elapsed=time.perf_counter()-start
    report={"calls_processed":len(results),"elapsed_seconds":round(elapsed,4),"calls_per_second":round(len(results)/elapsed,2),"synthetic_risk_fraction":0.1,"environment":{"python":platform.python_version(),"platform":platform.platform()},"note":"Synthetic local benchmark; not a production capacity guarantee."}
    path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
