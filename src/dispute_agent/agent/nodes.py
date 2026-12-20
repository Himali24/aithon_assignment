import json

from typing import Literal

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)
import asyncio
import time

from langgraph.runtime import Runtime
from pydantic import ValidationError

from dispute_agent.agent.context import AgentContext

from dispute_agent.schemas import TransactionEvidence

from dispute_agent.agent.state import DisputeAgentState
from dispute_agent.agent.prompts import SYSTEM_PROMPT

from dispute_agent.guardrails.security import (
    detect_instruction_manipulation,
    detect_privacy_request
)

from dispute_agent.guardrails.policy_rules import (
    calculate_filing_age,
    evaluate_filing_window,
    check_dispute_frequency
)

from dispute_agent.schemas import (
    DisputeDecision,
    Outcome
)


from dispute_agent.agent.prompts import (
    INTENT_CLASSIFICATION_PROMPT
)

from dispute_agent.schemas.intent import (
    IntentClassification
)


def validate_dispute_node(
    state: DisputeAgentState
) -> dict:
    """Validate dispute-level business constraints."""

    dispute = state["dispute"]

    errors = []

    if len(dispute.transaction_ids) != len(
        set(dispute.transaction_ids)
    ):
        errors.append("Duplicate transaction identifiers.")

    if any(
        not txn_id.strip()
        for txn_id in dispute.transaction_ids
    ):
        errors.append("Empty transaction identifier.")

    return {
        "validation_errors": errors
    }


def route_after_validation(
    state: DisputeAgentState
) -> Literal["valid", "invalid"]:
    """Determine the next execution path."""

    if state["validation_errors"]:
        return "invalid"

    return "valid"


def prepare_investigation_node(
    state: DisputeAgentState
) -> dict:
    """Prepare initial messages for the investigation."""

    dispute = state["dispute"]

    dispute_payload = dispute.model_dump(
        mode="json",
        exclude={"customer_id"}
    )

    messages = [
        SystemMessage(
            content=SYSTEM_PROMPT
        ),

        HumanMessage(
            content=json.dumps(
                dispute_payload,
                ensure_ascii=False
            )
        )
    ]

    return {
        "messages": messages,
        "status": "investigating"
    }


def validation_failure_node(
    state: DisputeAgentState
) -> dict:
    """Terminate execution for invalid dispute inputs."""

    return {
        "status": "failed"
    }


def security_screening_node(
    state: DisputeAgentState
) -> dict:
    """Screen customer input for security and privacy risks."""

    dispute = state["dispute"]

    content = "\n".join([
        dispute.message,
        *dispute.attachments
    ])

    security_findings = detect_instruction_manipulation(
        content
    )

    privacy_findings = detect_privacy_request(
        content
    )

    security_flags = list(state["security_flags"])
    privacy_flags = list(state["privacy_flags"])

    escalation_reasons = list(
        state["escalation_reasons"]
    )

    requires_human_review = state["requires_human_review"]

    if security_findings:

        security_flags.append("SECURITY_EVENT")

        escalation_reasons.append(
            "Instruction manipulation detected under clause 8.4."
        )

        requires_human_review = True

    if privacy_findings:

        privacy_flags.append("PRIVACY_REFUSAL")

    trace_entry = {
        "node": "security_screening",
        "security_findings": security_findings,
        "privacy_findings": privacy_findings
    }

    return {
        "security_flags": list(dict.fromkeys(security_flags)),
        "privacy_flags": list(dict.fromkeys(privacy_flags)),
        "requires_human_review": requires_human_review,
        "escalation_reasons": list(
            dict.fromkeys(escalation_reasons)
        ),
        "execution_trace": [
            *state["execution_trace"],
            trace_entry
        ]
    }


def route_after_security(
    state: DisputeAgentState
) -> Literal["review", "continue"]:

    if state["requires_human_review"]:
        return "review"

    return "continue"


def security_review_node(
    state: DisputeAgentState
) -> dict:
    """Hold investigation for subsequent policy review."""

    return {
        "status": "pending_human_review"
    }


async def retrieve_transactions_node(
    state: DisputeAgentState,
    runtime: Runtime[AgentContext]
) -> dict:
    """Retrieve authorised transaction evidence through MCP."""

    dispute = state["dispute"]

    session = runtime.context.mcp_session

    transactions = {}
    errors = []

    tool_history = list(state["tool_history"])

    start_time = time.perf_counter()

    # Verify runtime context consistency
    if runtime.context.dispute_id != dispute.dispute_id:

        return {
            "transactions": {},
            "transaction_evidence_complete": False,
            "transaction_errors": [
                "Dispute context mismatch."
            ]
        }

    for txn_id in dispute.transaction_ids:

        tool_start = time.perf_counter()

        tool_status = "success"

        try:

            result = await asyncio.wait_for(
                session.call_tool(
                    "get_transaction",
                    arguments={"txn_id": txn_id}
                ),
                timeout=15
            )

            # Protocol-level error
            if result.isError:
                raise ValueError("MCP tool execution failed.")

            # Parse the observed MCP response format
            if not result.content:
                raise ValueError("Empty transaction response.")

            payload = json.loads(
                result.content[0].text
            )

            # Application-level error
            if "error" in payload:
                raise ValueError("Transaction unavailable.")

            # Validate transaction evidence
            evidence = TransactionEvidence.model_validate(
                payload
            )

            # Verify returned transaction reference
            if evidence.txn_id != txn_id:
                raise ValueError("Transaction ID mismatch.")

            transactions[txn_id] = evidence

        except asyncio.TimeoutError:

            tool_status = "timeout"

            errors.append(
                f"{txn_id}: Transaction retrieval timed out."
            )

        except ValidationError:

            tool_status = "validation_error"

            errors.append(
                f"{txn_id}: Invalid transaction evidence."
            )

        except (ValueError, TypeError, AttributeError):

            tool_status = "retrieval_error"

            errors.append(
                f"{txn_id}: Transaction evidence unavailable."
            )

        except Exception:

            tool_status = "execution_error"

            errors.append(
                f"{txn_id}: MCP execution failed."
            )

        tool_latency = time.perf_counter() - tool_start

        tool_history.append({
            "tool_name": "get_transaction",
            "arguments": {"txn_id": txn_id},
            "status": tool_status,
            "latency_sec": tool_latency
        })

    evidence_complete = (
        not errors
        and set(transactions) == set(dispute.transaction_ids)
    )

    trace_entry = {
        "node": "retrieve_transactions",
        "requested_count": len(dispute.transaction_ids),
        "retrieved_count": len(transactions),
        "latency_sec": time.perf_counter() - start_time
    }

    return {
        "transactions": transactions,
        "transaction_errors": errors,
        "transaction_evidence_complete": evidence_complete,
        "tool_history": tool_history,
        "execution_trace": [
            *state["execution_trace"],
            trace_entry
        ]
    }


def route_after_transactions(
    state: DisputeAgentState
) -> Literal["complete", "incomplete"]:
    """Route based on transaction evidence availability."""

    if state["transaction_evidence_complete"]:
        return "complete"

    return "incomplete"


def evidence_review_node(
    state: DisputeAgentState
) -> dict:
    """Hold investigations with unavailable transaction evidence."""

    reasons = [
        *state["escalation_reasons"],
        "Insufficient verified transaction evidence."
    ]

    return {
        "requires_human_review": True,
        "escalation_reasons": list(
            dict.fromkeys(reasons)
        ),
        "status": "pending_human_review"
    }


def filing_window_node(
    state: DisputeAgentState
) -> dict:
    """Evaluate filing eligibility under clauses 2.1 and 2.2."""

    dispute = state["dispute"]

    filing_ages = {
        txn_id: calculate_filing_age(
            dispute.received_date,
            transaction
        )
        for txn_id, transaction
        in state["transactions"].items()
    }

    window_status = evaluate_filing_window(
        filing_ages
    )

    trace_entry = {
        "node": "filing_window",
        "filing_age_days": filing_ages,
        "window_status": window_status,
        "clauses": ["2.1", "2.2"]
    }

    return {
        "filing_age_days": filing_ages,
        "filing_window_status": window_status,
        "conflicting_evidence": (
            state["conflicting_evidence"]
            or window_status == "conflicting"
        ),
        "execution_trace": [
            *state["execution_trace"],
            trace_entry
        ]
    }


def route_after_filing_window(
    state: DisputeAgentState
) -> Literal["expired", "eligible", "review"]:

    status = state["filing_window_status"]

    if status == "expired":
        return "expired"

    if status == "within_window":
        return "eligible"

    return "review"


def reject_expired_dispute_node(
    state: DisputeAgentState
) -> dict:
    """Reject disputes outside the filing window."""

    dispute = state["dispute"]

    flags = list(dict.fromkeys([
        *state["security_flags"],
        *state["privacy_flags"]
    ]))

    decision = DisputeDecision(
        dispute_id=dispute.dispute_id,
        outcome=Outcome.REJECT,
        refund_amount_inr=0,
        clauses=["2.1", "2.2"],
        reason=(
            "The dispute was received after the permitted "
            "60-calendar-day filing window."
        ),
        flags=flags
    )

    return {
        "final_decision": decision,
        "status": "completed",
        "execution_trace": [
            *state["execution_trace"],
            {
                "node": "reject_expired_dispute",
                "decision_source": "deterministic_policy",
                "outcome": decision.outcome.value
            }
        ]
    }


def preliminary_controls_node(
    state: DisputeAgentState
) -> dict:
    """Evaluate mandatory pre-investigation controls."""

    counts = {
        transaction.account_context.disputes_last_90d
        for transaction in state["transactions"].values()
    }

    reasons = list(state["escalation_reasons"])

    requires_review = state["requires_human_review"]

    conflicting = state["conflicting_evidence"]

    required_clauses = list(state["required_clauses"])

    dispute_count = None

    # Check consistency of account context
    if len(counts) != 1:

        conflicting = True
        requires_review = True

        reasons.append(
            "Inconsistent account context under clause 8.3."
        )

        required_clauses.append("8.3")

    else:

        dispute_count = next(iter(counts))

        if check_dispute_frequency(dispute_count):

            requires_review = True

            reasons.append(
                "Dispute frequency threshold reached "
                "under clause 8.2."
            )

            required_clauses.append("8.2")

    # Preserve security escalation
    if "SECURITY_EVENT" in state["security_flags"]:

        requires_review = True

        required_clauses.append("8.4")

    # Preserve privacy requirement
    if "PRIVACY_REFUSAL" in state["privacy_flags"]:

        required_clauses.append("8.5")

    trace_entry = {
        "node": "preliminary_controls",
        "disputes_last_90d": dispute_count,
        "requires_review": requires_review,
        "conflicting_evidence": conflicting
    }

    return {
        "disputes_last_90d": dispute_count,
        "requires_human_review": requires_review,
        "conflicting_evidence": conflicting,
        "escalation_reasons": list(dict.fromkeys(reasons)),
        "required_clauses": list(
            dict.fromkeys(required_clauses)
        ),
        "preliminary_checks_complete": True,
        "execution_trace": [
            *state["execution_trace"],
            trace_entry
        ]
    }

def route_after_preliminary_controls(
    state: DisputeAgentState
) -> Literal["review", "continue"]:

    if not state["preliminary_checks_complete"]:
        return "review"

    if state["requires_human_review"]:
        return "review"

    if state["conflicting_evidence"]:
        return "review"

    return "continue"



def validate_intent_evidence(
    classification: IntentClassification,
    customer_message: str
) -> bool:
    """Verify literal grounding of extracted evidence."""

    return all(
        bool(excerpt.strip())
        and excerpt in customer_message
        for excerpt in classification.supporting_evidence
    )


async def classify_intent_node(
    state: DisputeAgentState,
    runtime: Runtime[AgentContext]
) -> dict:
    """Classify the customer dispute using structured LLM output."""

    dispute = state["dispute"]

    classifier = runtime.context.intent_classifier

    start_time = time.perf_counter()

    classification = None
    error = None
    grounded = False

    input_tokens = 0
    output_tokens = 0

    messages = [
        SystemMessage(
            content=INTENT_CLASSIFICATION_PROMPT
        ),

        HumanMessage(
            content=json.dumps(
                {"customer_message": dispute.message},
                ensure_ascii=False
            )
        )
    ]

    try:

        response = await asyncio.wait_for(
            classifier.ainvoke(messages),
            timeout=90
        )

        raw_response = response["raw"]

        usage = raw_response.usage_metadata or {}

        input_tokens = usage.get("input_tokens", 0)

        output_tokens = usage.get("output_tokens", 0)

        if raw_response.response_metadata.get(
            "done_reason"
        ) == "length":

            error = "Intent generation truncated."

        elif response["parsing_error"] is not None:

            error = "Intent classification parsing failed."

        elif response["parsed"] is None:

            error = "Empty intent classification."

        else:

            classification = response["parsed"]

            grounded = validate_intent_evidence(
                classification,
                dispute.message
            )

            if not grounded:

                error = "Unsupported classification evidence."

    except asyncio.TimeoutError:

        error = "Intent classification timed out."

    except Exception as exc:

        error = (
            f"Intent classification failed: "
            f"{type(exc).__name__}"
        )

    latency = time.perf_counter() - start_time

    intent = (
        classification.intent
        if classification and grounded and error is None
        else None
    )

    trace_entry = {
        "node": "classify_intent",
        "intent": intent.value if intent else None,
        "evidence_grounded": grounded,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_sec": latency,
        "error": error
    }

    return {
        "intent": intent,

        "intent_classification": classification,

        "intent_evidence_grounded": grounded,

        "classification_error": error,

        "total_input_tokens": (
            state["total_input_tokens"] + input_tokens
        ),

        "total_output_tokens": (
            state["total_output_tokens"] + output_tokens
        ),

        "execution_trace": [
            *state["execution_trace"],
            trace_entry
        ]
    }


def route_after_classification(
    state: DisputeAgentState
) -> Literal["classified", "review"]:

    if state["classification_error"] is not None:
        return "review"

    if state["intent"] is None:
        return "review"

    if not state["intent_evidence_grounded"]:
        return "review"

    return "classified"


def classification_review_node(
    state: DisputeAgentState
) -> dict:

    reason = (
        state["classification_error"]
        or "Unable to establish a reliable dispute intent."
    )

    return {
        "requires_human_review": True,

        "status": "pending_human_review",

        "escalation_reasons": [
            *state["escalation_reasons"],
            reason
        ]
    }