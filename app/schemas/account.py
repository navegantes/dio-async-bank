from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    user_id: str


class AccountResponse(BaseModel):
    id: str
    user_id: str
    balance: float = Field(ge=0)

    class Config:
        from_attributes = True