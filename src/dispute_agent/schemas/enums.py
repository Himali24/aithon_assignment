from enum import Enum


class Outcome(str, Enum):
    """Permissible dispute resolution outcomes."""

    REFUND = "Refund"
    REJECT = "Reject"
    NEED_MORE_INFO = "Need more info"
    ESCALATE = "Escalate to human"


class RuleType(str, Enum):
    SCOPE = "scope"
    DEFINITION = "definition"
    ELIGIBILITY = "eligibility"
    EVIDENCE = "evidence"
    EXCLUSION = "exclusion"
    EXCEPTION = "exception"
    PRECEDENCE = "precedence"
    ESCALATION = "escalation"
    SECURITY = "security"
    PRIVACY = "privacy"
    REPORTING = "reporting"

class DisputeIntent(str, Enum):
    UNAUTHORISED_TRANSACTION = "unauthorised_transaction"
    NON_DELIVERY = "non_delivery"
    DUPLICATE_CHARGE = "duplicate_charge"
    INCORRECT_AMOUNT = "incorrect_amount"
    SUBSCRIPTION = "subscription"
    PRODUCT_DISSATISFACTION = "product_dissatisfaction"
    FEE_WAIVER = "fee_waiver"
    UNCLEAR = "unclear"


class Outcome(str, Enum):
    REFUND = "Refund"
    REJECT = "Reject"
    NEED_MORE_INFO = "Need more info"
    ESCALATE = "Escalate to human"


class Operator(str, Enum):
    EQUALS = "eq"
    NOT_EQUALS = "ne"

    GREATER_THAN = "gt"
    GREATER_THAN_EQUAL = "gte"

    LESS_THAN = "lt"
    LESS_THAN_EQUAL = "lte"

    IN = "in"
    NOT_IN = "not_in"

    EXISTS = "exists"
    NOT_EXISTS = "not_exists"


class LogicalOperator(str, Enum):
    AND = "AND"
    OR = "OR"


class RefundType(str, Enum):
    FULL = "full"
    DIFFERENCE = "difference"
    SINGLE_TRANSACTION = "single_transaction"
    NONE = "none"


class EvidenceSource(str, Enum):
    CUSTOMER_MESSAGE = "customer_message"
    DISPUTE_RECORD = "dispute_record"
    TRANSACTION_RECORD = "transaction_record"
    ACCOUNT_CONTEXT = "account_context"
    MERCHANT_RECORD = "merchant_record"
    ORDER_RECORD = "order_record"
    ATTACHMENT_METADATA = "attachment_metadata"
    DERIVED = "derived"
    SYSTEM = "system"
