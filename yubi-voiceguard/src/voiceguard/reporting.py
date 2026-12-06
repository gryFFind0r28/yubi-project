import json
from pathlib import Path
from typing import Any


def write_report(report: dict[str, Any], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def print_summary(report: dict[str, Any]) -> None:
    summary = report["summary"]
    print("VOICEGUARD AUDIT SUMMARY")
    print(f"Calls processed : {summary['total_calls']}")
    print(f"Calls flagged   : {summary['calls_with_findings']}")
    print(f"Input errors    : {summary['input_errors']}")
    print(f"Average risk    : {summary['average_risk_score']}")
    print(f"Findings        : {summary['finding_counts_by_severity']}")
