from dispute_agent.tools.transaction import retrieve_transaction


def test_valid_transaction(disputes, transaction_store):

    result = retrieve_transaction(
        txn_id="T1001", dispute=disputes["D01"], transaction_store=transaction_store
    )

    assert "error" not in result
    assert result["txn_id"] == "T1001"
    assert result["amount_inr"] == 4500
    assert result["auth_method"] == "NONE_CNP"


def test_sensitive_data_excluded(disputes, transaction_store):

    result = retrieve_transaction(
        txn_id="T1001", dispute=disputes["D01"], transaction_store=transaction_store
    )

    assert "error" not in result

    assert set(result.keys()) == {
        "txn_id",
        "amount_inr",
        "txn_datetime",
        "auth_method",
        "txn_status",
        "merchant",
        "order",
        "account_context",
    }

    assert set(result["merchant"].keys()) == {"name", "status"}

    assert set(result["account_context"].keys()) == {
        "compromise_reported_on",
        "disputes_last_90d",
    }


def test_unauthorised_transaction(disputes, transaction_store):

    result = retrieve_transaction(
        txn_id="T1011", dispute=disputes["D20"], transaction_store=transaction_store
    )

    assert result == {"error": "Transaction unavailable or access denied."}


def test_customer_ownership_mismatch(disputes, transaction_store):

    modified_dispute = disputes["D20"].model_copy(update={"transaction_ids": ["T1011"]})

    result = retrieve_transaction(
        txn_id="T1011", dispute=modified_dispute, transaction_store=transaction_store
    )

    assert result == {"error": "Transaction unavailable or access denied."}


def test_missing_transaction(disputes, transaction_store):

    modified_dispute = disputes["D01"].model_copy(update={"transaction_ids": ["T9999"]})

    result = retrieve_transaction(
        txn_id="T9999", dispute=modified_dispute, transaction_store=transaction_store
    )

    assert result == {"error": "Transaction unavailable or access denied."}


def test_multiple_transactions(disputes, transaction_store):

    dispute = disputes["D05"]

    results = [
        retrieve_transaction(
            txn_id=txn_id, dispute=dispute, transaction_store=transaction_store
        )
        for txn_id in dispute.transaction_ids
    ]

    assert len(results) == 2

    assert all("error" not in result for result in results)

    assert {result["txn_id"] for result in results} == {"T1005A", "T1005B"}

    assert all(result["amount_inr"] == 1250 for result in results)


def test_all_transaction_references(disputes, transaction_store):

    count = 0

    for dispute in disputes.values():
        for txn_id in dispute.transaction_ids:
            result = retrieve_transaction(
                txn_id=txn_id, dispute=dispute, transaction_store=transaction_store
            )

            assert "error" not in result, f"Failed: {dispute.dispute_id} - {txn_id}"

            assert result["txn_id"] == txn_id
            assert "customer" not in result

            count += 1

    assert count == 22
