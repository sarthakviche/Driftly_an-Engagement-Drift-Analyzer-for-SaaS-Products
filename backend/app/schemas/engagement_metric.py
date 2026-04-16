from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EngagementMetricRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    time_window: str
    window_start: datetime
    session_count: int
    avg_session_duration: float
    event_count: int
    computed_at: datetime
