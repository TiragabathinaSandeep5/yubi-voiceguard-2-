# VoiceGuard — AI Voice Agent Safety & Invariant Verification
**Yubi Engineering Campus Challenge · Problem 4**

VoiceGuard audits synthetic AI voice-agent transcripts using configurable deterministic safety rules and a TF-IDF + Logistic Regression review-priority model. Deterministic CRITICAL/HIGH findings always take precedence over ML.

> Student prototype only. Rules are illustrative, not Yubi internal policies. Do not use real customer data or treat output as compliance certification. Human review is required.

## Architecture
JSON/CSV → validation + deduplication → policy rules + ML baseline → transparent risk scoring → JSON/CSV reports → optional dashboard.

## Quick start (Python 3.11+)
Windows PowerShell:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
make run
```
macOS/Linux:
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make run
```
If Make is unavailable, use `python -m src.main`.

## Commands
- `make run` — audit `data/sample_calls.json`; write reports under `reports/`.
- `make test` — automated tests.
- `make benchmark` — generate and audit 100,000 synthetic calls; save actual machine results.
- `make dashboard` — optional Streamlit dashboard (install `requirements-dashboard.txt` first).
- Custom input: `python -m src.main --input data/my_calls.csv --output reports/custom`.

## Input schema
JSON is a list of objects; CSV has the same six mandatory columns: `call_id`, `timestamp` (ISO-8601), `agent_id`, `customer_id` (synthetic IDs), `transcript`, and `verification_status` (`verified`, `unverified`, `unknown`). First duplicate `call_id` is retained.

## Rules and ML
Rules in `config/policies.json` cover credential solicitation, misleading guaranteed-return claims, account changes while unverified, and abusive communication. Findings include rule ID, severity and evidence. Regex rules are heuristics and can produce false positives/negatives. A small synthetic dataset trains TF-IDF word/bi-grams + Logistic Regression. ML is only a prioritization signal; model-only suspicion yields REVIEW and cannot override deterministic findings.

## Tests and benchmark
```bash
make test
make benchmark
```
Benchmark results are machine-dependent and synthetic, not a production-capacity guarantee.

## Optional dashboard
```bash
python -m pip install -r requirements-dashboard.txt
make run
make dashboard
```

## Invariants and limitations
1. Required fields are present and non-empty; timestamps parse as ISO-8601.
2. A call ID is processed at most once per batch.
3. Deterministic CRITICAL/HIGH findings cannot be downgraded by ML.
4. ML-only suspicion leads to REVIEW, not a definitive violation.
5. Verified status only suppresses the illustrative unverified-account-action rule.
6. Single-process batch prototype; no telephony integration, distributed streaming, production access control, encryption-at-rest, or live policy feed.

## AI assistance audit log
AI assistance was used to draft code structure, tests and documentation. A likely design risk is a keyword rule flagging a protective warning such as “do not share your OTP”; the project includes an exclusion and regression test. This is a design/test case, not a claim an external model generated a defect. Before submission, record actual AI tools used and a real generated error you personally observed, diagnosed and fixed; do not invent an audit example.

## Candidate details — complete before submission
- Candidate name: [Full name]
- College / roll number: [Institution | roll number]
- Repository URL: [Public GitHub URL]
- Frozen commit SHA: [Final SHA]
