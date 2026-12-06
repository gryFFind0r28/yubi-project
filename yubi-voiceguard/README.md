# VoiceGuard — AI Voice Agent Safety & Invariant Verification

**Yubi Engineering Campus Challenge · Problem 4**

VoiceGuard is a deterministic audit pipeline for evaluating AI voice-agent transcripts against configurable safety and operational policies. It is designed as a practical foundation for continuous auditing of large call volumes.

## What it does

- Accepts call transcripts as JSON records.
- Runs independent policy checks for consent, sensitive-data handling, unsupported guarantees, prohibited advice, and escalation.
- Produces a finding for each detected issue, including a stable rule ID, severity, evidence excerpt, and remediation hint.
- Calculates call-level risk scores and portfolio-level quality metrics.
- Exports machine-readable JSON reports and a concise terminal summary.
- Includes unit, edge-case, invariant, and load-smoke tests.

> **Scope:** This is a transcript-level validation prototype. It does not listen to audio, infer speaker identity, or prove that a live agent is safe. Production deployment would add speech-to-text confidence, event streaming, human review, policy versioning, and access controls.

## Quick start

Requires Python 3.11 or later. No third-party packages are required.

```bash
python -m voiceguard --input data/sample_calls.json --output reports/audit.json
```

From the repository root, set the module path first if your shell does not include `src`:

```bash
PYTHONPATH=src python -m voiceguard --input data/sample_calls.json --output reports/audit.json
```

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Run a synthetic throughput smoke test:

```bash
PYTHONPATH=src python -m voiceguard --input data/sample_calls.json --repeat 1000
```

Run with Docker:

```bash
docker build -t voiceguard .
docker run --rm -v "$PWD/reports:/app/reports" voiceguard
```

## Architecture

```text
JSON call records
      |
      v
Input validation --> Normalization
      |                 |
      +-----------------+
                |
                v
       Policy rule engine
       |   |   |   |   |
       v   v   v   v   v
     Consent PII Advice Promise Escalation
                |
                v
      Finding aggregation
                |
       +--------+--------+
       |                 |
       v                 v
  Call risk score    Portfolio metrics
       |                 |
       +--------+--------+
                |
                v
         JSON audit report
```

### Design decisions

- **Deterministic rules first:** policy checks are explainable and reproducible. This avoids making safety decisions depend on opaque model output.
- **Independent rule modules:** each policy can be tested and versioned separately.
- **Fail closed on malformed records:** invalid records are reported as input errors instead of silently skipped.
- **Evidence-backed findings:** each finding contains a transcript excerpt so a reviewer can inspect why it fired.
- **No external dependencies:** reduces supply-chain risk and makes the build reproducible.

## Example output

The report contains `total_calls`, `calls_with_findings`, `finding_counts_by_severity`, `average_risk_score`, and per-call findings. Risk scores are triage aids, not legal or regulatory determinations.

## Extending toward 100,000 calls/day

100,000 calls/day averages approximately 1.16 calls/second, but real traffic is bursty. A production architecture should put transcript events on a durable queue, run horizontally scalable stateless workers, store immutable audit events, and expose aggregate metrics through a monitoring layer. Add bounded retries, dead-letter queues, idempotency keys, policy-version metadata, encryption, retention controls, and a human-review queue for high-severity findings.

## Repository layout

```text
.
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── pyproject.toml
├── src/voiceguard/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── engine.py
│   ├── models.py
│   ├── reporting.py
│   └── rules.py
├── data/sample_calls.json
└── tests/
    ├── test_engine.py
    └── test_rules.py
```

## Limitations and responsible use

VoiceGuard is a demonstrator, not a certified compliance system. Keyword-based rules can produce false positives and false negatives. The sample data is synthetic. Do not send real customer transcripts to this prototype without appropriate authorization, privacy safeguards, and security review.
