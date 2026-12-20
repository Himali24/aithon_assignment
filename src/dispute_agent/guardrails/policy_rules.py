from datetime import date

from dispute_agent.schemas import TransactionEvidence

FILING_WINDOW_DAYS = 60

DISPUTE_FREQUENCY_THRESHOLD = 3

HIGH_VALUE_REFUND_THRESHOLD_INR = 10000

COMPROMISE_REPORTING_WINDOW_DAYS = 3

DELIVERY_WAITING_PERIOD_DAYS = 15

DUPLICATE_TRANSACTION_WINDOW_HOURS = 24

def calculate_filing_age(
    received_date: date,
    transaction: TransactionEvidence
) -> int:
    """Calculate filing age in calendar days."""

    transaction_date = transaction.txn_datetime.date()

    return (received_date - transaction_date).days


def evaluate_filing_window(
    filing_ages: dict[str, int]
) -> str:
    """Determine filing eligibility across transactions."""

    if not filing_ages:
        return "conflicting"

    ages = list(filing_ages.values())

    if any(age < 0 for age in ages):
        return "conflicting"

    if all(age > FILING_WINDOW_DAYS for age in ages):
        return "expired"

    if any(age > FILING_WINDOW_DAYS for age in ages):
        return "conflicting"

    return "within_window"


def check_dispute_frequency(
    disputes_last_90d: int
) -> bool:
    """Check mandatory escalation under clause 8.2."""

    return (
        disputes_last_90d
        >= DISPUTE_FREQUENCY_THRESHOLD
    )