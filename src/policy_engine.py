"""Configurable deterministic checks with evidence excerpts."""
import json,re
from pathlib import Path
DEFAULT_POLICY_PATH=Path(__file__).resolve().parents[1]/"config"/"policies.json"
class PolicyEngine:
    def __init__(self,policy_path=DEFAULT_POLICY_PATH):
        self.rules=json.loads(Path(policy_path).read_text(encoding="utf-8")).get("rules",[])
        self.compiled=[(r,[re.compile(p,re.I) for p in r.get("patterns",[])],[re.compile(p,re.I) for p in r.get("exclusions",[])]) for r in self.rules]
    def evaluate(self,record):
        text=record["transcript"]; findings=[]
        for rule,patterns,exclusions in self.compiled:
            if rule.get("requires_unverified") and record["verification_status"]=="verified": continue
            matches=[m for pat in patterns for m in pat.finditer(text)]
            if not matches or any(p.search(text) for p in exclusions): continue
            m=matches[0]
            findings.append({"rule_id":rule["id"],"category":rule["category"],"severity":rule["severity"].upper(),"description":rule["description"],"evidence":text[max(0,m.start()-35):min(len(text),m.end()+35)]})
        return findings
