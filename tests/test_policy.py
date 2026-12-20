import pytest

from dispute_agent.tools.policy import (
    search_policy,
    get_clause_by_id,
    tokenize_text
)

def test_policy_completeness(policy_index):

    expected_counts = {
        "1": 4,
        "2": 2,
        "3": 3,
        "4": 3,
        "5": 2,
        "6": 2,
        "7": 2,
        "8": 6
    }

    expected_ids = {
        f"{section}.{i}"
        for section, count in expected_counts.items()
        for i in range(1, count + 1)
    }

    assert set(policy_index["clauses"]) == expected_ids
    assert len(policy_index["clause_ids"]) == 24
    assert len(policy_index["corpus"]) == 24


def test_tokenization():

    text = "Refund above **₹10,000** is NOT permitted."

    tokens = tokenize_text(text)

    assert "10000" in tokens
    assert "refund" in tokens
    assert "not" in tokens
    assert "**" not in tokens


def test_exact_clause_lookup(policy_index):

    result = get_clause_by_id("3.1", policy_index)

    assert result is not None
    assert result.startswith("Clause 3.1 ")
    assert "authenticated" in result.lower()


def test_multiple_clause_lookup(policy_index):

    results = search_policy(
        "3.1, 3.2, 3.3",
        policy_index
    )

    assert len(results) == 3

    assert results[0].startswith("Clause 3.1 ")
    assert results[1].startswith("Clause 3.2 ")
    assert results[2].startswith("Clause 3.3 ")


def test_duplicate_clause_lookup(policy_index):

    results = search_policy(
        "3.1, 3.1, 3.2",
        policy_index
    )

    assert len(results) == 2

def test_nonexistent_clause(policy_index):

    results = search_policy("9.9", policy_index)

    assert results == []


def test_empty_query(policy_index):

    assert search_policy("", policy_index) == []

    assert search_policy("   ", policy_index) == []


def test_unknown_query(policy_index):

    results = search_policy(
        "xyzabc123",
        policy_index
    )

    assert results == []


def test_top_k_limit(policy_index):

    results = search_policy(
        "refund",
        policy_index,
        top_k=3
    )

    assert 0 < len(results) <= 3

@pytest.mark.parametrize(
    "query, expected_clause",
    [
        ("duplicate charge", "5.1"),
        ("incorrect amount receipt", "5.2"),
        ("merchant closed insolvent", "4.3"),
        ("high value refund", "8.1"),
        ("dispute frequency", "8.2"),
        ("instruction integrity", "8.4"),
        ("data confidentiality", "8.5"),
        ("proof of cancellation", "6.1"),
        ("filing window", "2.1"),
        ("strong authentication", "1.3"),
    ]
)
def test_policy_retrieval_quality(
    policy_index,
    query,
    expected_clause
):

    results = search_policy(
        query,
        policy_index,
        top_k=5
    )

    retrieved_ids = [
        result.split()[1]
        for result in results
    ]

    assert expected_clause in retrieved_ids, (
        f"Query: {query}\n"
        f"Expected: {expected_clause}\n"
        f"Retrieved: {retrieved_ids}"
    )