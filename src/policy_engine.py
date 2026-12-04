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
            # Apply exclusions to a local window around each match. A protective
            # sentence elsewhere in a long call must not hide a separate violation.
            valid_matches=[]
            for match in matches:
                start=max(0,match.start()-60); end=min(len(text),match.end()+60)
                context=text[start:end]
                if not any(pattern.search(context) for pattern in exclusions):
                    valid_matches.append(match)
            if not valid_matches: continue
            match=valid_matches[0]
            findings.append({"rule_id":rule["id"],"category":rule["category"],"severity":rule["severity"].upper(),"description":rule["description"],"evidence":text[max(0,match.start()-35):min(len(text),match.end()+35)]})
        return findings
