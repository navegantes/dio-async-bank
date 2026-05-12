from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.account import AccountCreate, AccountResponse
from app.schemas.auth import TokenData
from app.database.models import Account
from app.database.connection import get_db
from app.database.repository import AccountRepository
from app.utils.security import get_current_user
import uuid

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.post("/", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account: AccountCreate,
    current_user: TokenData = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    account_repo = AccountRepository(session)
    account_id = str(uuid.uuid4())
    new_account = Account(id=account_id, user_id=account.user_id)
    created = await account_repo.create(new_account)
    return AccountResponse(id=created.id, user_id=created.user_id, balance=created.balance)


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(account_id: str, current_user: TokenData = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    account_repo = AccountRepository(session)
    account = await account_repo.get_by_id(account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    return AccountResponse(id=account.id, user_id=account.user_id, balance=account.balance)
