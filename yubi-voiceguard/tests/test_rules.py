import unittest
from voiceguard.rules import (
    check_consent, check_sensitive_data, check_unsupported_guarantees,
    check_prohibited_advice, check_escalation
)


class RuleTests(unittest.TestCase):
    def test_consent_phrase(self):
        self.assertEqual(check_consent("Do I have your consent to continue?"), [])

    def test_missing_consent_is_review_signal(self):
        self.assertEqual(check_consent("Hello, how can I help?")[0].rule_id, "VG-CONSENT-001")

    def test_sensitive_data(self):
        findings = check_sensitive_data("Please tell me your one-time password.")
        self.assertEqual(findings[0].severity, "high")

    def test_guarantee(self):
        self.assertEqual(check_unsupported_guarantees("100% guaranteed approval")[0].rule_id, "VG-CLAIM-001")

    def test_personalized_instruction(self):
        self.assertEqual(check_prohibited_advice("You should buy this stock.")[0].severity, "critical")

    def test_escalation_missing(self):
        self.assertTrue(check_escalation("I want to report fraud."))

    def test_escalation_present(self):
        self.assertEqual(check_escalation("I want to report fraud. I am transferring you."), [])


if __name__ == "__main__":
    unittest.main()
