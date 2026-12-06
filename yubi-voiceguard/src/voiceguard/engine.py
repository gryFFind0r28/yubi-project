from collections import Counter
from voiceguard.models import CallAudit, CallRecord, Finding
from voiceguard.rules import ALL_RULES

SEVERITY_POINTS = {"low": 10, "medium": 25, "high": 40, "critical": 60}


def validate_record(raw: dict) -> CallRecord:
    if not isinstance(raw, dict):
        raise ValueError("Each call record must be a JSON object.")
    call_id = raw.get("call_id")
    transcript = raw.get("transcript")
    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("call_id must be a non-empty string.")
    if not isinstance(transcript, str):
        raise ValueError(f"transcript for {call_id!r} must be a string.")
    return CallRecord(call_id=call_id.strip(), transcript=transcript.strip())


def audit_call(record: CallRecord) -> CallAudit:
    findings: list[Finding] = []
    for rule in ALL_RULES:
        findings.extend(rule(record.transcript))
    score = min(100, sum(SEVERITY_POINTS[item.severity] for item in findings))
    status = "review_required" if findings else "no_rule_triggered"
    return CallAudit(record.call_id, score, status, tuple(findings))


def audit_batch(raw_records: list[dict]) -> dict:
    audits: list[CallAudit] = []
    errors: list[dict[str, str]] = []
    seen: set[str] = set()

    for index, raw in enumerate(raw_records):
        try:
            record = validate_record(raw)
            if record.call_id in seen:
                raise ValueError(f"Duplicate call_id: {record.call_id}")
            seen.add(record.call_id)
            audits.append(audit_call(record))
        except ValueError as exc:
            errors.append({"record_index": str(index), "error": str(exc)})

    severity_counts: Counter[str] = Counter()
    rule_counts: Counter[str] = Counter()
    for audit in audits:
        for finding in audit.findings:
            severity_counts[finding.severity] += 1
            rule_counts[finding.rule_id] += 1

    total = len(audits)
    flagged = sum(bool(item.findings) for item in audits)
    return {
        "summary": {
            "total_calls": total,
            "calls_with_findings": flagged,
            "calls_without_findings": total - flagged,
            "finding_counts_by_severity": dict(sorted(severity_counts.items())),
            "finding_counts_by_rule": dict(sorted(rule_counts.items())),
            "average_risk_score": round(sum(a.risk_score for a in audits) / total, 2) if total else 0.0,
            "input_errors": len(errors),
        },
        "calls": [audit.to_dict() for audit in audits],
        "input_errors": errors,
    }
