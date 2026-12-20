import json

import pytest

from dispute_agent.config import DISPUTES_FILE
from dispute_agent.schemas import DisputeInput
from dispute_agent.tools.transaction import load_transaction_store

from dispute_agent.tools.policy import (
    load_policy,
    extract_policy_sections,
    extract_policy_subclauses,
    build_policy_index
)


@pytest.fixture(scope="session")
def transaction_store():
    """Load transaction repository once per test session."""

    return load_transaction_store()


@pytest.fixture(scope="session")
def disputes():
    """Load and validate disputes indexed by dispute ID."""

    with DISPUTES_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return {item["dispute_id"]: DisputeInput.model_validate(item) for item in data}


@pytest.fixture(scope="session")
def policy_index():
    """Build the policy index once per test session."""

    policy_text = load_policy()

    sections = extract_policy_sections(policy_text)

    subclauses = extract_policy_subclauses(sections)

    return build_policy_index(subclauses)