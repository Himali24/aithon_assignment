from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class MerchantEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    status: str


class OrderEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_delivery: date | None
    delivery_status: str
    delivered_on: date | None = None


class AccountEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    compromise_reported_on: datetime | None

    disputes_last_90d: int = Field(ge=0, strict=True)


class TransactionEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    txn_id: str = Field(min_length=1)

    amount_inr: int = Field(ge=0, strict=True)

    txn_datetime: datetime

    auth_method: str

    txn_status: str

    merchant: MerchantEvidence

    order: OrderEvidence | None

    account_context: AccountEvidence
