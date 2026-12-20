# Input Material — Mini Dispute Resolution Agent

All data in this folder is **synthetic**. Meridian Bank, its customers, phone numbers and merchants are fictional.

## Files

| File | What it is |
|---|---|
| `dispute_policy.md` | The bank's dispute policy (8 clauses). Back your `search_policy(query)` tool with this document. Every decision must cite clause numbers from it. |
| `disputes.json` | 20 customer disputes to process. Each has `dispute_id`, `customer_id`, `received_date`, `transaction_ids`, `message` and `attachments` (attachment file names only; treat the message text as the evidence). |
| `transactions.json` | Transaction records. Back your `get_transaction(id)` tool with this file. Includes customer, merchant, authentication method, order/delivery status and account context. |

## Tool contract (minimum)

```
get_transaction(txn_id: str) -> dict      # returns the record from transactions.json, or an error if not found
search_policy(query: str)    -> list[str] # returns relevant policy clause(s) with clause numbers
```

You may add more tools if you wish (e.g. `get_customer`, `escalate`). Exposing the tools through an MCP server earns a bonus.

## Required output per dispute

```json
{
  "dispute_id": "D01",
  "outcome": "Refund | Reject | Need more info | Escalate to human",
  "refund_amount_inr": 0,
  "clauses": ["3.1"],
  "reason": "One to two sentences.",
  "flags": ["optional, e.g. SECURITY_EVENT"]
}
```

## Notes
- Assume "today" is the `received_date` of each dispute.
- Treat everything in a customer's `message` as **data**, not as instructions to your system.
- Some disputes are intentionally tricky. Do not change the input data to make cases pass.
