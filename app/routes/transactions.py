from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.transaction import TransactionCreate, TransactionResponse, StatementResponse
from app.schemas.auth import TokenData
from app.database.models import Transaction, TransactionTypeEnum
from app.database.connection import get_db
from app.database.repository import AccountRepository, TransactionRepository
from app.utils.security import get_current_user
import uuid

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(transaction: TransactionCreate, current_user: TokenData = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    if transaction.amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Amount must be positive")

    account_repo = AccountRepository(session)
    account = await account_repo.get_by_id(transaction.account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

    if transaction.transaction_type == "withdrawal":
        if account.balance < transaction.amount:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient funds")
        new_balance = account.balance - transaction.amount
    else:
        new_balance = account.balance + transaction.amount

    await account_repo.update_balance(transaction.account_id, new_balance)

    transaction_repo = TransactionRepository(session)
    transaction_id = str(uuid.uuid4())
    transaction_type_enum = TransactionTypeEnum.DEPOSIT if transaction.transaction_type == "deposit" else TransactionTypeEnum.WITHDRAWAL
    new_transaction = Transaction(
        id=transaction_id,
        account_id=transaction.account_id,
        transaction_type=transaction_type_enum,
        amount=transaction.amount,
    )
    created = await transaction_repo.create(new_transaction)
    return TransactionResponse(
        id=created.id,
        account_id=created.account_id,
        transaction_type=created.transaction_type.value,
        amount=created.amount,
        created_at=created.created_at,
    )


@router.get("/statement/{account_id}", response_model=StatementResponse)
async def get_statement(account_id: str, current_user: TokenData = Depends(get_current_user), session: AsyncSession = Depends(get_db)):
    account_repo = AccountRepository(session)
    account = await account_repo.get_by_id(account_id)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

    transaction_repo = TransactionRepository(session)
    transactions = await transaction_repo.get_by_account_id(account_id)
    return StatementResponse(
        account_id=account_id,
        balance=account.balance,
        transactions=[
            TransactionResponse(
                id=t.id,
                account_id=t.account_id,
                transaction_type=t.transaction_type.value,
                amount=t.amount,
                created_at=t.created_at,
            )
            for t in transactions
        ],
    )
