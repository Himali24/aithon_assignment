from pydantic import BaseModel, ConfigDict, Field

from .enums import DisputeIntent


class IntentClassification(BaseModel):
    """Structured interpretation of a customer dispute."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    intent: DisputeIntent = Field(
        description=(
            "Primary dispute category expressed by the customer."
        )
    )

    supporting_evidence: list[str] = Field(
        min_length=1,
        max_length=3,
        description=(
            "Short, verbatim excerpts from the customer message "
            "supporting the selected intent."
        )
    )

    ambiguous: bool = Field(
        description=(
            "True when the available message does not establish "
            "a sufficiently clear dispute category."
        )
    )