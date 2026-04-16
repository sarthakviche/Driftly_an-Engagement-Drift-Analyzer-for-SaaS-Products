from datetime import datetime
from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    """Body for POST /users — no fields required; server assigns id + created_at."""
    pass


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
