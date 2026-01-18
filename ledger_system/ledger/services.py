from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from ledger_system.ledger.models import Reward, LedgerEntry
from typing import Optional

class LedgerService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def credit_reward(self, referral_id: str, referrer_id: str, amount: int) -> Reward:
        """
        Creates a reward and a corresponding ledger entry idempotently.
        """
        # 1. Idempotency Check
        stmt = select(Reward).filter(Reward.referral_id == referral_id)
        result = await self.db.execute(stmt)
        existing_reward = result.scalar_one_or_none()

        if existing_reward:
            return existing_reward

        # 2. Create Reward (Intent)
        new_reward = Reward(
            referral_id=referral_id,
            referrer_id=referrer_id,
            amount=amount,
            status="PENDING" # Can start as PENDING, then confirmed, or directly CONFIRMED based on business logic. 
                             # For simplicity of this basic flow, let's assume valid referrals are CONFIRMED immediately via this call.
                             # But sticking to PENDING -> CONFIRMED is better for lifecycle. Let's say this action implies CONFIRMED.
        )
        new_reward.status = "CONFIRMED" 
        self.db.add(new_reward)
        await self.db.flush() # Flush to get new_reward.id

        # 3. Create Ledger Entry (Financial Truth)
        ledger_entry = LedgerEntry(
            user_id=referrer_id,
            amount=amount,
            entry_type="CREDIT",
            reference_id=new_reward.id,
            metadata_info={"source": "referral_bonus"}
        )
        self.db.add(ledger_entry)

        # 4. Commit (Atomic)
        await self.db.commit()
        await self.db.refresh(new_reward)
        return new_reward

    async def reverse_reward(self, reward_id: str, reason: str = "Fraud detected") -> Optional[Reward]:
        """
        Reverses a reward by creating a compensating ledger entry.
        Never modifies existing ledger entries.
        """
        stmt = select(Reward).filter(Reward.id == reward_id)
        result = await self.db.execute(stmt)
        reward = result.scalar_one_or_none()

        if not reward:
            return None
        
        if reward.status == "REVERSED":
            return reward # Already reversed

        # Create Reversal Ledger Entry (Negative Amount)
        reversal_entry = LedgerEntry(
            user_id=reward.referrer_id,
            amount=-reward.amount, # Negative of the original
            entry_type="REVERSAL",
            reference_id=reward.id,
            metadata_info={"reason": reason}
        )
        self.db.add(reversal_entry)

        # Update Reward Status (Business State)
        reward.status = "REVERSED"
        self.db.add(reward)

        await self.db.commit()
        await self.db.refresh(reward)
        return reward

    async def get_user_balance(self, user_id: str) -> int:
        """
        Calculates balance by summing up all ledger entries.
        """
        stmt = select(func.sum(LedgerEntry.amount)).filter(LedgerEntry.user_id == user_id)
        result = await self.db.execute(stmt)
        balance = result.scalar()
        return balance if balance else 0
