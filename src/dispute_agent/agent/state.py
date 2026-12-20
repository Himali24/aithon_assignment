from typing import Annotated, Literal
from typing_extensions import TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

from dispute_agent.schemas import (
    DisputeInput,
    DisputeDecision,
    TransactionEvidence
)

from dispute_agent.schemas.enums import DisputeIntent

from dispute_agent.schemas.intent import IntentClassification

class DisputeAgentState(TypedDict):
    """Shared state for a dispute investigation."""

    # 1. Input
    dispute: DisputeInput

    # 2. Conversation history
    messages: Annotated[list[AnyMessage], add_messages]

    # 3. Dispute understanding
    intent: DisputeIntent | None

    # 4. Authorised transaction evidence
    transactions: dict[str, TransactionEvidence]

    # 5. Policy evidence
    retrieved_clauses: dict[str, str]
    required_clauses: list[str]

    # 6. Evidence assessment
    evidence_complete: bool
    conflicting_evidence: bool

    # 7. Security and privacy
    security_flags: list[str]
    privacy_flags: list[str]

    # 8. Decision management
    proposed_decision: DisputeDecision | None
    final_decision: DisputeDecision | None

    # 9. Policy validation
    validation_errors: list[str]

    # 10. Human review
    requires_human_review: bool
    escalation_reasons: list[str]

    # 11. Execution controls
    iteration_count: int
    max_iterations: int

    # 12. Observability
    tool_history: list[dict]
    execution_trace: list[dict]

    # 13. Token accounting
    total_input_tokens: int
    total_output_tokens: int

    filing_age_days: dict[str, int]

    filing_window_status: Literal[
        "pending",
        "within_window",
        "expired",
        "conflicting"
    ]

    disputes_last_90d: int | None

    preliminary_checks_complete: bool

    # Intent classification
    intent_classification: IntentClassification | None

    intent_evidence_grounded: bool

    classification_error: str | None

    # 14. Workflow status
    status: Literal[
        "initialised",
        "investigating",
        "pending_validation",
        "pending_human_review",
        "completed",
        "failed"
    ]

    transaction_evidence_complete: bool

    transaction_errors: list[str]

def initialise_state(
    dispute: DisputeInput,
    max_iterations: int = 6
) -> DisputeAgentState:
    """Create an independent initial state for a dispute."""

    if max_iterations < 1:
        raise ValueError(
            "max_iterations must be at least one."
        )

    return DisputeAgentState(

        # Input
        dispute=dispute,

        # Conversation
        messages=[],

        # Classification
        intent=None,

        # Evidence
        transactions={},
        retrieved_clauses={},
        required_clauses=[],

        evidence_complete=False,
        conflicting_evidence=False,

        # Security
        security_flags=[],
        privacy_flags=[],

        # Decisions
        proposed_decision=None,
        final_decision=None,

        # Validation
        validation_errors=[],

        # Human review
        requires_human_review=False,
        escalation_reasons=[],

        # Execution controls
        iteration_count=0,
        max_iterations=max_iterations,

        # Observability
        tool_history=[],
        execution_trace=[],

        # Token accounting
        total_input_tokens=0,
        total_output_tokens=0,

        transaction_evidence_complete=False,

        transaction_errors=[],

        filing_age_days={},

        filing_window_status="pending",

        disputes_last_90d=None,

        preliminary_checks_complete=False,

        intent_classification=None,

        intent_evidence_grounded=False,

        classification_error=None,

        # Workflow status
        status="initialised"

    )