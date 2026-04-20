from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    user_id: int
    event_type: str
    timestamp: datetime
    session_id: Optional[int] = None
    feature_name: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    user_id: int
    event_type: str
    timestamp: datetime
    session_id: Optional[int] = None
    feature_name: Optional[str] = None
    event_metadata: Optional[dict[str, Any]] = Field(None, alias="metadata")
