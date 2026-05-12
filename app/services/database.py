from sqlalchemy.ext.asyncio import AsyncSession
from app.database.repository import UserRepository, AccountRepository, TransactionRepository
from app.database.models import Account, Transaction
from typing import Optional


class Database:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)
        self.accounts = AccountRepository(session)
        self.transactions = TransactionRepository(session)

    async def create_user(self, user_id: str, username: str, hashed_password: str) -> dict:
        user = await self.users.create(user_id, username, hashed_password)
        return {"id": user.id, "username": user.username, "hashed_password": user.hashed_password}

    async def get_user_by_username(self, username: str) -> Optional[dict]:
        user = await self.users.get_by_username(username)
        if user:
            return {"id": user.id, "username": user.username, "hashed_password": user.hashed_password}
        return None

    async def create_account(self, account: Account) -> Account:
        return await self.accounts.create(account)

    async def get_account(self, account_id: str) -> Optional[Account]:
        return await self.accounts.get_by_id(account_id)

    async def update_account_balance(self, account_id: str, new_balance: float) -> Optional[Account]:
        return await self.accounts.update_balance(account_id, new_balance)

    async def create_transaction(self, transaction: Transaction) -> Transaction:
        return await self.transactions.create(transaction)

    async def get_transactions_by_account(self, account_id: str) -> list[Transaction]:
        return await self.transactions.get_by_account_id(account_id)


async def get_database() -> Database:
    from app.database.connection import AsyncSessionLocal
    async with AsyncSessionLocal() as session:
        yield Database(session)
