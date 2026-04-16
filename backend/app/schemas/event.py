from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EventCreate(BaseModel):
    user_id: int
    event_type: str
    timestamp: datetime


class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_type: str
    timestamp: datetime
