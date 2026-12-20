from mcp.server.fastmcp import FastMCP

import os
import json

from dispute_agent.config import DISPUTES_FILE

from dispute_agent.schemas import DisputeInput

import logging
import sys
import time

logging.basicConfig(level=logging.INFO)

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "Dispute Resolution Server"
)


from dispute_agent.tools.transaction import (
    load_transaction_store,
    retrieve_transaction
)

from dispute_agent.tools.policy import (
    load_policy,
    extract_policy_sections,
    extract_policy_subclauses,
    build_policy_index,
    search_policy as search_policy_impl
)

def load_dispute_context() -> DisputeInput | None:
    """Resolve the application-provided dispute context."""

    dispute_id = os.getenv("DISPUTE_ID")

    if not dispute_id:
        return None

    with DISPUTES_FILE.open("r", encoding="utf-8") as file:
        disputes = json.load(file)

    for dispute in disputes:

        if dispute["dispute_id"] == dispute_id:
            return DisputeInput.model_validate(dispute)

    return None

transaction_store = load_transaction_store()

dispute_context = load_dispute_context()

logger.info(
    "Dispute environment variable present: %s",
    bool(os.getenv("DISPUTE_ID"))
)

logger.info(
    "Dispute context successfully resolved: %s",
    dispute_context is not None
)

@mcp.tool()
def get_transaction(txn_id: str) -> dict:
    """
    Retrieve authorised transaction evidence for the
    current customer dispute.

    Use this tool to obtain transaction amount,
    authentication method, merchant information,
    delivery status and relevant account context.

    Only transaction identifiers associated with the
    current dispute are permitted.
    """

    if dispute_context is None:
        return {
            "error": "Transaction unavailable or access denied."
        }

    return retrieve_transaction(
        txn_id=txn_id,
        dispute=dispute_context,
        transaction_store=transaction_store
    )

def initialise_policy_index() -> dict:
    """Load and index the dispute policy."""

    policy_text = load_policy()

    sections = extract_policy_sections(policy_text)

    subclauses = extract_policy_subclauses(sections)

    return build_policy_index(subclauses)


policy_index = initialise_policy_index()
logger.info("Policy index initialised successfully.")

@mcp.tool()
def search_policy(query: str) -> list[str]:
    """
    Search the bank's card dispute resolution policy.

    Use this tool to retrieve relevant policy clauses,
    eligibility conditions, exceptions, filing windows,
    escalation requirements and security controls.

    Accepts natural language queries or explicit clause
    identifiers such as '3.1' or '3.1, 3.2, 3.3'.

    Returns numbered policy clauses with their original
    policy text. Returns an empty list if no match is found.
    """

    return search_policy_impl(
        query=query,
        policy_index=policy_index,
        top_k=5
    )


# @mcp.tool()
# def search_policy(query: str) -> list[str]:
#     """Search the bank's dispute resolution policy."""

#     logger.info("Policy search invoked")

#     start = time.perf_counter()

#     try:
#         results = search_policy_impl(
#             query=query,
#             policy_index=policy_index,
#             top_k=5
#         )

#         logger.info(
#             "Retrieved %d clauses in %.4f seconds",
#             len(results),
#             time.perf_counter() - start
#         )

#         return results

#     except Exception:
#         logger.exception("Policy search failed")
#         raise

# @mcp.tool()
# def ping() -> str:
#     """Check whether the MCP server is responsive."""

#     logger.info("Ping invoked")

#     return "pong"

# @mcp.tool()
# def ping_list() -> list[str]:
#     """Test list response serialization."""

#     logger.info("Ping list invoked")

#     return ["Clause 3.1", "Clause 3.2", "Clause 3.3"]

if __name__ == "__main__":
    mcp.run(transport="stdio")
    # logger.info("Policy index initialised successfully.")