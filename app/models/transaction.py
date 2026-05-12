from pydantic import BaseModel, Field
from datetime import datetime, timezone


class TransactionType(str):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"


class Transaction(BaseModel):
    id: str
    account_id: str
    transaction_type: str
    amount: float = Field(gt=0)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))

    class Config:
        from_attributes = True
