# Problem 4 — AI Voice Agent Safety & Invariant Verification
**Candidate Name:** Tiragabathina Sandeep  
**Institution & Roll Identifier:** VIT-AP University | [Enter college roll number]  
**GitHub Repository Link:** https://github.com/TiragabathinaSandeep5/yubi-voiceguard-2-  
**Target Commit Hash:** 3a2823d66094401b5e4d93cb5bccd2a5b08437bf

## 1. Problem Definition
This prototype audits synthetic voice-agent transcripts for potentially unsafe behavior: credential solicitation, misleading guaranteed-return statements, sensitive account actions before verification, and abusive communication. The rules are illustrative, not Yubi's internal policies.

## 2. Solution Approach with Use Case
A reviewer supplies JSON or CSV calls. Ingestion validates mandatory fields and ISO-8601 timestamps, normalizes text and verification status, and keeps the first occurrence of each call ID. Each call is evaluated by deterministic policy rules and a TF-IDF + Logistic Regression classifier. A risk scorer combines the highest policy severity with a capped model review signal. Results are exported. Deterministic checks provide explainability and critical-rule precedence; ML prioritizes uncertain calls.

## 3. User Interface Design
The primary interface is a command-line batch workflow. An optional Streamlit dashboard displays call counts, decisions, risk scores, transcripts, findings and evidence excerpts.

## 4. System Architecture & Technical Approach
Modules separate ingestion, policy engine, classifier, scoring, orchestration and reporting. Configurable regular expressions implement deterministic checks. TF-IDF word/bi-gram features feed Logistic Regression. Batch prediction avoids fitting a model for each call. JSON and CSV support downstream inspection.

## 5. Invariants, Concurrency & Edge Conditions
Accepted records have all required non-empty fields and a valid timestamp. Duplicate call IDs are processed once. Deterministic CRITICAL/HIGH findings cannot be downgraded by ML. Model-only suspicion leads to REVIEW, not an automatic violation. Tests cover missing fields, malformed timestamps, duplicates, credential requests, protective OTP warnings, a separate violation later in the same transcript, verification gating, guaranteed-return statements, abusive language, output ranges and empty inputs. The implementation is single-process and makes no distributed concurrency claim.

## 6. Empirical Benchmarks & Performance Metrics
The local automated suite passed **19 tests**. A 100,000-call synthetic batch ran in **2.8106 seconds** at **35,579.28 calls/second** on Python 3.13.5, Linux x86_64 (execution-container environment). The result is recorded in `reports/benchmark.json`. Re-run on the evaluation machine because throughput depends on hardware, software and environment. Synthetic results are not a production capacity guarantee.

## 7. Trade-Off Analysis & Scalability Limits
Regular expressions are fast and inspectable but may miss paraphrases or misread context. TF-IDF + Logistic Regression is lightweight but limited by the small synthetic training set. At 10× scale, Python rule iteration, batch memory and vectorizer transformation may become bottlenecks. A production evolution would use streaming ingestion, bounded batches, horizontally scaled workers, versioned rules/models, durable audit storage, access control and human-review queues.

## 8. AI Assistance Audit Log
AI assistance helped draft the code layout, tests and documentation. A known design risk is a keyword detector flagging a protective statement such as “do not share your OTP”; an exclusion pattern and regression tests cover both the protective sentence and a separate violation later in the same transcript. AI tool used: ChatGPT (GPT-6). During AI-assisted drafting, the CSV test fixture was generated with escaped newline characters that became literal backslash-n text, so the CSV parser saw a malformed header. GitHub Actions exposed the failing `test_load_csv` case. I inspected the test log, corrected the fixture to write actual newline characters, and reran CI; all 19 tests and the sample `make run` then passed.
