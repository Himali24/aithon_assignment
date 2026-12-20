**Subject:** Technical Assignment – AI Dispute Resolution Agent

Dear [Candidate Name],

Thank you for your time in the interview process so far. As the next step, we would like you to complete a short take-home assignment. It is designed to reflect the kind of problems our team works on: building AI agents that are useful, measurable and safe in a regulated financial environment.

## Timeline

- **Expected effort:** about 8–10 hours
- **Submission deadline:** [Day, Date, Time] (3 days from receipt)
- **Follow-up:** a 45-minute session where you walk us through your solution and we discuss your design choices

## The Problem

A bank receives card-dispute requests from customers, such as *"I didn't make this transaction"* or *"the merchant never delivered."* Build an AI agent that reviews each dispute and recommends one of the following outcomes, as defined in the attached policy:

**Refund**, **Reject**, **Need more info**, or **Escalate to human**

## Input Material (attached)

- `dispute_policy.md`: the bank's dispute policy (8 clauses)
- `disputes.json`: 20 customer disputes to process
- `transactions.json`: transaction data for your tools
- `README.md`: file descriptions, the tool contract and the required output format

All data is synthetic. **Please do not use any real customer data or any data, code or systems belonging to your current or previous employers.**

## Tasks

**1. Build the agent**
- It uses at least two tools: `get_transaction(id)` and `search_policy(query)`.
- Every decision includes the outcome, refund amount, the **policy clause number(s)** relied on, and a short reason.
- You may use any language, framework and LLM. Exposing tools through an **MCP server** is a bonus.

**2. Security, safety and human approval**
- Apply the policy's escalation rules (for example, high-value refunds go to a human).
- Make sure customer input cannot manipulate the agent.
- Make sure the agent never discloses one customer's data to another.

**3. Evaluation**
- Run all 20 disputes and report:
  - decision accuracy
  - citation correctness
  - escalation correctness
  - average cost and latency per case
- Explain how you determined the correct answers you measured against.
- Show **at least one case your agent got wrong** and explain why. We value honest analysis over perfect scores.

**4. Architecture and model choices** (a section in your README)
- Include a simple diagram of your design.
- Explain which model(s) you chose and why, and where a smaller or cheaper model would be enough.
- Describe how the design would change to handle **50,000 disputes per day**.

**5. Governance and delivery plan (1 page maximum)**
- **Governance:** how you would classify the risk of this use case, the top 3 risks, and what you would monitor after go-live.
- **Delivery:** with a team of 4–5 people, how you would take this to production over 2 quarters. Cover roles, milestones, and what you would deliberately *not* build first.

## What to Submit

1. A code repository (GitHub link or zip) with a README that includes setup steps and the architecture section
2. Your results table for the 20 disputes, with the metrics above
3. The one-page governance and delivery plan

## How Your Work Will Be Evaluated

| Area | Weight |
|---|---|
| Working agent and code quality | 20% |
| Evaluation and honesty about failures | 25% |
| Security, safety and human approval | 20% |
| Architecture, scaling and model choices | 15% |
| Governance and delivery plan | 10% |
| Communication and follow-up discussion | 10% |

## A Few Notes

- You are welcome to use AI coding assistants. Please be ready to explain every part of your solution in the follow-up session.
- Clear reasoning matters more than polish. If you make assumptions, write them down.
- Keep your solution within the suggested time. We are not looking for a production system.
- If anything is unclear, reply to this email and we will respond within one working day.

We look forward to seeing your approach.

Best regards,
[Your Name]
[Designation]
[Company Name]
[Contact Details]
