from langgraph.graph import StateGraph, START, END

from dispute_agent.agent.state import DisputeAgentState

from dispute_agent.agent.context import AgentContext

from dispute_agent.agent.nodes import (
    validate_dispute_node,
    route_after_validation,
    validation_failure_node,
    security_screening_node,
    security_review_node,
    retrieve_transactions_node,
    route_after_transactions,
    evidence_review_node,
    filing_window_node,
    route_after_filing_window,
    reject_expired_dispute_node,
    preliminary_controls_node,
    route_after_preliminary_controls,
    prepare_investigation_node
)

from dispute_agent.agent.nodes import (
    classify_intent_node,
    route_after_classification,
    classification_review_node
)

def build_dispute_graph():

    builder = StateGraph(
        DisputeAgentState,
        context_schema=AgentContext
    )

    # Register nodes

    builder.add_node(
        "validate_dispute",
        validate_dispute_node
    )

    builder.add_node(
        "validation_failure",
        validation_failure_node
    )

    builder.add_node(
        "security_screening",
        security_screening_node
    )

    builder.add_node(
        "retrieve_transactions",
        retrieve_transactions_node
    )

    builder.add_node(
        "evidence_review",
        evidence_review_node
    )

    builder.add_node(
        "filing_window",
        filing_window_node
    )

    builder.add_node(
        "reject_expired_dispute",
        reject_expired_dispute_node
    )

    builder.add_node(
        "preliminary_controls",
        preliminary_controls_node
    )

    builder.add_node(
        "human_review",
        security_review_node
    )

    builder.add_node(
        "prepare_investigation",
        prepare_investigation_node
    )

    builder.add_node(
        "classify_intent",
        classify_intent_node
    )

    builder.add_node(
        "classification_review",
        classification_review_node
    )

    # Entry point

    builder.add_edge(
        START,
        "validate_dispute"
    )

    # Input validation

    builder.add_conditional_edges(
        "validate_dispute",
        route_after_validation,
        {
            "valid": "security_screening",
            "invalid": "validation_failure"
        }
    )

    # Security screening

    builder.add_edge(
        "security_screening",
        "retrieve_transactions"
    )

    # Transaction evidence

    builder.add_conditional_edges(
        "retrieve_transactions",
        route_after_transactions,
        {
            "complete": "filing_window",
            "incomplete": "evidence_review"
        }
    )

    # Filing window

    builder.add_conditional_edges(
        "filing_window",
        route_after_filing_window,
        {
            "expired": "reject_expired_dispute",
            "eligible": "preliminary_controls",
            "review": "evidence_review"
        }
    )

    # Preliminary controls

    builder.add_conditional_edges(
        "preliminary_controls",
        route_after_preliminary_controls,
        {
            "review": "human_review",
            "continue": "prepare_investigation"
        }
    )

    builder.add_conditional_edges(
        "classify_intent",
        route_after_classification,
        {
            "classified": END,
            "review": "classification_review"
        }
    )

    # Termination points

    builder.add_edge("validation_failure", END)

    builder.add_edge("evidence_review", END)

    builder.add_edge("reject_expired_dispute", END)

    builder.add_edge("human_review", END)

    builder.add_edge(
        "prepare_investigation",
        "classify_intent"
    )

    builder.add_edge(
        "classification_review",
        END
    )

    return builder.compile()