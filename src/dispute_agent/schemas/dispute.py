from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class DisputeInput(BaseModel):
    """Input contract for a customer dispute."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    dispute_id: str = Field(min_length=1)

    customer_id: str = Field(min_length=1)

    received_date: date

    transaction_ids: list[str] = Field(min_length=1)

    message: str = Field(min_length=1)

    attachments: list[str] = Field(default_factory=list)


# class DisputeInput(BaseModel):

#     model_config = ConfigDict(
#         extra="forbid",
#         str_strip_whitespace=True
#     )

#     dispute_id: str = Field(
#         min_length=1,
#         description="Unique identifier of the dispute."
#     )

#     customer_id: str = Field(
#         min_length=1,
#         description="Identifier of the disputing customer."
#     )

#     received_date: date = Field(
#         description="Date on which the dispute was received."
#     )

#     transaction_ids: list[str] = Field(
#         min_length=1,
#         description="Transaction identifiers associated with the dispute."
#     )

#     message: str = Field(
#         min_length=1,
#         description="Untrusted customer message describing the dispute."
#     )

#     attachments: list[str] = Field(
#         default_factory=list,
#         description="Attachment filenames supplied by the customer."
#     )
