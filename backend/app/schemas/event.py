from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict


class EventCreate(BaseModel):
    user_id: int
    event_type: str
    timestamp: datetime
    session_id: Optional[int] = None
    feature_name: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_type: str
    timestamp: datetime
    session_id: Optional[int] = None
    feature_name: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None
