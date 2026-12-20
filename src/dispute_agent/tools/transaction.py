import json

from pathlib import Path

from dispute_agent.config import TRANSACTIONS_FILE

from dispute_agent.schemas import (
    DisputeInput,
    TransactionEvidence,
    MerchantEvidence,
    OrderEvidence,
    AccountEvidence,
)


def load_transaction_store(file_path: Path = TRANSACTIONS_FILE) -> dict:
    """Load the transaction repository from JSON."""

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data["transactions"]


def retrieve_transaction(
    txn_id: str, dispute: DisputeInput, transaction_store: dict
) -> dict:
    """
    Retrieve authorised transaction evidence
    for the current dispute.
    """

    access_error = {"error": "Transaction unavailable or access denied."}

    # 1. Verify transaction is associated with this dispute
    if txn_id not in dispute.transaction_ids:
        return access_error

    # 2. Retrieve transaction
    transaction = transaction_store.get(txn_id)

    if transaction is None:
        return access_error

    # 3. Verify transaction ownership
    customer_id = transaction.get("customer", {}).get("customer_id")

    if customer_id != dispute.customer_id:
        return access_error

    # 4. Extract merchant evidence
    merchant = MerchantEvidence(
        name=transaction["merchant"]["name"], status=transaction["merchant"]["status"]
    )

    # 5. Extract order evidence
    order_data = transaction["order"]

    order = None

    if order_data is not None:
        order = OrderEvidence(
            expected_delivery=order_data["expected_delivery"],
            delivery_status=order_data["delivery_status"],
            delivered_on=order_data.get("delivered_on"),
        )

    # 6. Extract account evidence
    account_data = transaction["account_context"]

    account_context = AccountEvidence(
        compromise_reported_on=account_data["compromise_reported_on"],
        disputes_last_90d=account_data["disputes_last_90d"],
    )

    # 7. Construct authorised transaction evidence
    evidence = TransactionEvidence(
        txn_id=txn_id,
        amount_inr=transaction["amount_inr"],
        txn_datetime=transaction["txn_datetime"],
        auth_method=transaction["auth_method"],
        txn_status=transaction["txn_status"],
        merchant=merchant,
        order=order,
        account_context=account_context,
    )

    # 8. Return JSON-compatible dictionary
    return evidence.model_dump(mode="json")
