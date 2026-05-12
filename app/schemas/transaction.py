from pydantic import BaseModel, Field
from datetime import datetime


class TransactionCreate(BaseModel):
    account_id: str
    transaction_type: str = Field(pattern="^(deposit|withdrawal)$")
    amount: float = Field(gt=0)


class TransactionResponse(BaseModel):
    id: str
    account_id: str
    transaction_type: str
    amount: float
    created_at: datetime

    class Config:
        from_attributes = True


class StatementResponse(BaseModel):
    account_id: str
    balance: float
    transactions: list[TransactionResponse]
