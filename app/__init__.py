from fastapi import APIRouter
from app.routes.auth import router as auth_router
from app.routes.accounts import router as accounts_router
from app.routes.transactions import router as transactions_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(accounts_router)
api_router.include_router(transactions_router)