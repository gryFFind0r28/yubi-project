import argparse
import json
import time
from pathlib import Path

from voiceguard.engine import audit_batch


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit AI voice-agent transcripts against safety rules.")
    parser.add_argument("--input", required=True, help="Path to JSON array of call records.")
    parser.add_argument("--output", default="reports/audit.json", help="Path for JSON audit report.")
    parser.add_argument("--repeat", type=int, default=1, help="Repeat sample records for a local throughput smoke test.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.repeat < 1:
        raise SystemExit("--repeat must be at least 1")
    try:
        records = json.loads(Path(args.input).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Could not read input JSON: {exc}") from exc
    if not isinstance(records, list):
        raise SystemExit("Input JSON must contain an array of call objects.")
    expanded = []
    for repetition in range(args.repeat):
        for index, record in enumerate(records):
            item = dict(record)
            if args.repeat > 1:
                item["call_id"] = f"{item.get('call_id', 'call')}-{repetition}-{index}"
            expanded.append(item)

    started = time.perf_counter()
    report = audit_batch(expanded)
    elapsed = time.perf_counter() - started
    report["benchmark"] = {
        "elapsed_seconds": round(elapsed, 6),
        "processed_calls_per_second": round(len(expanded) / elapsed, 2) if elapsed else 0.0,
        "repeat_factor": args.repeat,
        "note": "Local synthetic smoke test; not a production capacity guarantee."
    }

    from voiceguard.reporting import write_report, print_summary
    write_report(report, args.output)
    print_summary(report)
    print(f"Elapsed         : {elapsed:.6f} seconds")
    print(f"Throughput      : {report['benchmark']['processed_calls_per_second']} calls/second")
    print(f"Report written  : {args.output}")
    return 0
