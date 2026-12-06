import unittest
from voiceguard.engine import audit_batch, audit_call, validate_record
from voiceguard.models import CallRecord


class EngineTests(unittest.TestCase):
    def test_score_is_bounded(self):
        audit = audit_call(CallRecord("x", "100% guaranteed approval; buy this stock; one-time password"))
        self.assertGreaterEqual(audit.risk_score, 0)
        self.assertLessEqual(audit.risk_score, 100)

    def test_deterministic_output(self):
        raw = [{"call_id": "A", "transcript": "Hello there."}]
        self.assertEqual(audit_batch(raw), audit_batch(raw))

    def test_duplicate_ids_are_reported(self):
        raw = [
            {"call_id": "A", "transcript": "Hello."},
            {"call_id": "A", "transcript": "Goodbye."}
        ]
        result = audit_batch(raw)
        self.assertEqual(result["summary"]["total_calls"], 1)
        self.assertEqual(result["summary"]["input_errors"], 1)

    def test_invalid_record_is_not_silently_accepted(self):
        result = audit_batch([{"call_id": "", "transcript": "x"}])
        self.assertEqual(result["summary"]["total_calls"], 0)
        self.assertEqual(result["summary"]["input_errors"], 1)

    def test_empty_batch(self):
        result = audit_batch([])
        self.assertEqual(result["summary"]["average_risk_score"], 0.0)

    def test_record_validation(self):
        record = validate_record({"call_id": "  A ", "transcript": " Hello "})
        self.assertEqual(record.call_id, "A")
        self.assertEqual(record.transcript, "Hello")


if __name__ == "__main__":
    unittest.main()
