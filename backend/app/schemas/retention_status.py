from datetime import datetime
from pydantic import BaseModel, ConfigDict


class RetentionStatusRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    risk_level: str
    drift_score: float
    last_updated: datetime
