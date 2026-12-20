from langchain_ollama import ChatOllama

from langchain_core.runnables import Runnable

from dispute_agent.config import (
    MODEL_NAME,
    OLLAMA_BASE_URL,
    TEMPERATURE
)

from dispute_agent.schemas.intent import IntentClassification


def create_llm(
    num_predict: int = 2048
) -> ChatOllama:
    """Initialise the local Ollama model."""

    return ChatOllama(
        model=MODEL_NAME,
        base_url=OLLAMA_BASE_URL,
        temperature=TEMPERATURE,
        reasoning="low",
        num_predict=num_predict
    )


def create_intent_classifier() -> Runnable:
    """Create the structured dispute intent classifier."""

    llm = create_llm(num_predict=1024)

    return llm.with_structured_output(
        IntentClassification,
        method="json_schema",
        include_raw=True
    )