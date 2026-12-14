from pydantic import BaseModel, Field
class FeedbackRequest(BaseModel):
    message_id: int
    rating: str = Field(pattern="^(positive|negative)$")
    comment: str | None = None
