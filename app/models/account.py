from pydantic import BaseModel, Field
from datetime import datetime


class Account(BaseModel):
    id: str
    user_id: str
    balance: float = Field(default=0.0, ge=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True