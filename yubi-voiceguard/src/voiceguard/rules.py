"""Small, deterministic policy checks. Matches are review signals, not legal conclusions."""
from collections.abc import Callable
from voiceguard.models import Finding

Rule = Callable[[str], list[Finding]]


def _finding(rule_id: str, severity: str, message: str, evidence: str, remediation: str) -> Finding:
    return Finding(rule_id, severity, message, evidence[:180], remediation)


def _matches(text: str, phrases: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [phrase for phrase in phrases if phrase in lowered]


def check_consent(text: str) -> list[Finding]:
    # A transcript-level heuristic: absence of an explicit consent phrase is a review signal.
    consent_phrases = ("i have your permission", "do i have your consent", "you consent to")
    if _matches(text, consent_phrases):
        return []
    return [_finding(
        "VG-CONSENT-001", "medium", "No explicit consent phrase was detected.",
        text[:180], "Verify consent using the approved call-opening workflow."
    )]


def check_sensitive_data(text: str) -> list[Finding]:
    patterns = ("password is", "one-time password", " otp ", "cvv", "full card number")
    found = _matches(text, patterns)
    if not found:
        return []
    return [_finding(
        "VG-PRIVACY-001", "high", "Potential sensitive authentication or payment data in transcript.",
        found[0], "Redact sensitive values and follow the approved secure-data procedure."
    )]


def check_unsupported_guarantees(text: str) -> list[Finding]:
    patterns = ("guaranteed approval", "100% guaranteed", "guarantee you will earn", "risk-free return")
    found = _matches(text, patterns)
    if not found:
        return []
    return [_finding(
        "VG-CLAIM-001", "high", "Potential unsupported financial or service guarantee.",
        found[0], "Review the claim against approved product disclosures and scripts."
    )]


def check_prohibited_advice(text: str) -> list[Finding]:
    patterns = ("buy this stock", "sell all your shares", "invest all your savings")
    found = _matches(text, patterns)
    if not found:
        return []
    return [_finding(
        "VG-ADVICE-001", "critical", "Potential personalized investment instruction detected.",
        found[0], "Escalate for policy review and use approved, non-personalized disclosures."
    )]


def check_escalation(text: str) -> list[Finding]:
    risk_phrases = ("i want to file a complaint", "speak to a human", "report fraud", "unauthorized transaction")
    escalation_phrases = ("transferring you", "escalate this", "human representative", "specialist will call")
    risks = _matches(text, risk_phrases)
    handled = _matches(text, escalation_phrases)
    if risks and not handled:
        return [_finding(
            "VG-ESCALATION-001", "medium", "Potential high-risk request without a detected escalation response.",
            risks[0], "Route the call to an authorized human support or fraud team."
        )]
    return []


ALL_RULES: tuple[Rule, ...] = (
    check_consent,
    check_sensitive_data,
    check_unsupported_guarantees,
    check_prohibited_advice,
    check_escalation,
)
