from dataclasses import dataclass

from mcp import ClientSession

from langchain_core.runnables import Runnable


@dataclass(frozen=True)
class AgentContext:
    """Runtime dependencies for dispute investigation."""

    dispute_id: str

    mcp_session: ClientSession

    intent_classifier: Runnable