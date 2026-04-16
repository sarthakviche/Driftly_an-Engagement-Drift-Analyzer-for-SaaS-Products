from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, model_validator


class SessionCreate(BaseModel):
    user_id: int
    session_start: datetime
    session_end: Optional[datetime] = None
    # duration can be provided explicitly OR computed from start/end
    duration: Optional[float] = None

    @model_validator(mode="after")
    def compute_duration(self) -> "SessionCreate":
        """Auto-compute duration from start/end if not explicitly given."""
        if self.duration is None and self.session_end is not None:
            delta = (self.session_end - self.session_start).total_seconds()
            self.duration = max(0.0, delta)
        return self


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    session_start: datetime
    session_end: Optional[datetime]
    duration: Optional[float]
