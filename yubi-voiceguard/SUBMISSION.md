# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Arav Achari  
**Institution & Roll Identifier:** VIT Bhopal University | [23BCE11788]  
**GitHub Repository Link:** [https://github.com/gryFFind0r28/yubi-project.git]  
**Target Commit Hash:** [Fill with the frozen commit SHA before submission]

## 1. Problem Definition

Autonomous voice agents can handle large call volumes, but unsafe responses may violate policy, mishandle sensitive information, make unsupported guarantees, or fail to escalate high-risk situations. The challenge is to continuously audit calls and identify policy violations in a traceable and scalable manner.

VoiceGuard focuses on transcript-level validation. It is a prototype foundation and does not claim to verify audio behavior or guarantee regulatory compliance.

## 2. Solution Approach with Use Case

1. A call transcript is supplied as a JSON record with a unique call ID and conversation text.
2. The input layer validates required fields and normalizes text.
3. Independent policy rules inspect the transcript.
4. Each triggered rule produces a severity, rule ID, evidence excerpt, and remediation hint.
5. The engine calculates a call-level risk score and aggregates portfolio metrics.
6. The CLI writes a JSON report for review and downstream dashboards.

A deterministic rules engine was selected over an LLM-only judge because repeatability, explainability, and stable regression tests are important for safety auditing. A future hybrid system could use an LLM to prioritize ambiguous cases, while deterministic invariants remain authoritative.

## 3. User Interface Design

The current interface is a command-line workflow with JSON input and output. This keeps the evaluation path simple and automatable. A future dashboard could filter by severity, policy, call ID, and time window.

## 4. System Architecture & Technical Approach

The code is separated into data models, policy rules, orchestration, reporting, and CLI modules. Each rule is a small independent function. The engine aggregates findings without coupling rule logic to output formatting.

The risk score is a triage score, not a probability:
- Low finding: 10 points
- Medium finding: 25 points
- High finding: 40 points
- Critical finding: 60 points
- Final score is capped at 100.

The implementation uses Python standard-library data structures and JSON processing. This avoids unnecessary runtime dependencies and supports reproducible execution.

## 5. Invariants, Concurrency & Edge Conditions

- Every accepted call has a non-empty unique call ID.
- Every finding references a known rule ID and includes evidence.
- A call's risk score remains within 0–100.
- Re-running the same input with the same policy configuration produces the same findings.
- Malformed records are surfaced as input errors; they are not silently discarded.
- Tests cover empty transcripts, repeated calls, case-insensitive matching, multiple findings, and score bounds.

The current CLI is single-process. For production concurrency, stateless workers can consume events from a durable queue using call IDs as idempotency keys.

## 6. Empirical Benchmarks & Performance Metrics

The repository includes a repeatable synthetic smoke-test mode. Run `PYTHONPATH=src python -m voiceguard --input data/sample_calls.json --repeat 1000` to measure local processing time and calls per second. Results depend on hardware, Python version, transcript size, and repeat count; no benchmark result is claimed in advance. Record the actual output and environment when presenting results.

## 7. Trade-Off Analysis & Scalability Limits

Keyword rules are fast and explainable but cannot reliably understand context, sarcasm, negation, or paraphrases. They may flag harmless quoted statements and miss semantically equivalent violations. At 10× throughput, the main constraints would likely be transcript ingestion, persistence, and review throughput rather than the in-memory rule checks. A production design would add queue-based ingestion, horizontally scaled workers, durable storage, policy versioning, monitoring, and a human-review workflow.

## 8. AI Assistance Audit Log

AI development assistance: ChatGPT was used to help scaffold the repository, documentation, and test ideas. The implementation and tests must be reviewed and executed by the candidate before submission.

Review scenario to validate during development: a naive keyword check can flag a phrase even when it appears in a negated or quoted context. The current prototype deliberately treats matches as review signals rather than automatic proof of a violation. Before submission, document one actual AI-suggested defect you personally reproduced, the test that exposed it, and the fix. Do not present an unverified scenario as an observed incident.
