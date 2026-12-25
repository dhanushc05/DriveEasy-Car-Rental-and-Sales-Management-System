
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationCreate(BaseModel):
    user_id: int | None = None
    recipient_email: str
    subject: str = Field(max_length=255)
    message: str
    notification_type: str = Field(max_length=50)


class NotificationUpdate(BaseModel):
    status: str | None = None


class NotificationResponse(BaseModel):
    id: int
    user_id: int | None = None
    recipient_email: str
    subject: str
    message: str
    notification_type: str
    status: str
    sent_at: datetime | None = None
    error_message: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
