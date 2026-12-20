from dispute_agent.schemas.enums import DisputeIntent

import re



INTENT_POLICY_MAP = {

    DisputeIntent.UNAUTHORISED_TRANSACTION: (
        "1.3", "3.1", "3.2", "3.3"
    ),

    DisputeIntent.NON_DELIVERY: (
        "4.1", "4.2", "4.3"
    ),

    DisputeIntent.DUPLICATE_CHARGE: (
        "5.1",
    ),

    DisputeIntent.INCORRECT_AMOUNT: (
        "5.2",
    ),

    DisputeIntent.SUBSCRIPTION: (
        "6.1", "6.2"
    ),

    DisputeIntent.PRODUCT_DISSATISFACTION: (
        "7.1",
    ),

    DisputeIntent.FEE_WAIVER: (
        "7.2",
    ),

    DisputeIntent.UNCLEAR: (
        "1.4",
    )
}

COMMON_POLICY_CLAUSES = (
    "1.2",
    "8.1",
    "8.3",
    "8.6"
)


def get_required_clauses(
    intent: DisputeIntent,
    additional_clauses: list[str] | None = None
) -> list[str]:
    """Determine mandatory clauses for an investigation."""

    intent_clauses = INTENT_POLICY_MAP[intent]

    clauses = [
        *COMMON_POLICY_CLAUSES,
        *intent_clauses,
        *(additional_clauses or [])
    ]

    return list(dict.fromkeys(clauses))

def parse_policy_clauses(
    clause_texts: list[str]
) -> dict[str, str]:
    """Extract clause identifiers from MCP policy results."""

    parsed_clauses = {}

    pattern = r"^Clause\s+(\d+\.\d+)\s+—"

    for text in clause_texts:

        text = text.strip()

        match = re.match(pattern, text)

        if match is None:
            raise ValueError(
                "Invalid policy clause format."
            )

        clause_id = match.group(1)

        if clause_id in parsed_clauses:
            raise ValueError(
                f"Duplicate policy clause: {clause_id}"
            )

        parsed_clauses[clause_id] = text

    return parsed_clauses

def identify_missing_clauses(
    required_clauses: list[str],
    retrieved_clauses: dict[str, str]
) -> list[str]:
    """Identify required policy clauses missing from retrieval."""

    return [
        clause_id
        for clause_id in required_clauses
        if clause_id not in retrieved_clauses
    ]

