from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import Outcome


class DisputeDecision(BaseModel):
    """Output contract for a dispute recommendation."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    dispute_id: str = Field(min_length=1)

    outcome: Outcome

    refund_amount_inr: int = Field(ge=0, strict=True)

    clauses: list[str] = Field(min_length=1)

    reason: str = Field(
        min_length=1, description="One or two sentences explaining the decision."
    )

    flags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_refund_consistency(self):

        if self.outcome == Outcome.REFUND:
            if self.refund_amount_inr <= 0:
                raise ValueError("Refund requires a positive amount.")

        elif self.refund_amount_inr != 0:
            raise ValueError("Non-refund outcomes must have zero refund amount.")

        return self
