from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from ledger_system.core.database import get_db
from ledger_system.ledger.services import LedgerService

router = APIRouter()

class CreditRequest(BaseModel):
    referral_id: str
    referrer_id: str
    amount: int

class ReversalRequest(BaseModel):
    reward_id: str
    reason: str

@router.post("/credit")
async def credit_reward_endpoint(request: CreditRequest, db: AsyncSession = Depends(get_db)):
    service = LedgerService(db)
    reward = await service.credit_reward(request.referral_id, request.referrer_id, request.amount)
    return {"status": "success", "reward_id": reward.id, "current_status": reward.status}

@router.post("/reverse")
async def reverse_reward_endpoint(request: ReversalRequest, db: AsyncSession = Depends(get_db)):
    service = LedgerService(db)
    reward = await service.reverse_reward(request.reward_id, request.reason)
    if not reward:
        raise HTTPException(status_code=404, detail="Reward not found")
    return {"status": "success", "reward_id": reward.id, "current_status": reward.status}

@router.get("/balance/{user_id}")
async def get_balance_endpoint(user_id: str, db: AsyncSession = Depends(get_db)):
    service = LedgerService(db)
    balance = await service.get_user_balance(user_id)
    return {"user_id": user_id, "balance": balance, "currency": "USD"}
