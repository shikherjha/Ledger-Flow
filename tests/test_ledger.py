import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from ledger_system.core.database import Base
from ledger_system.ledger.services import LedgerService
from ledger_system.ledger.models import LedgerEntry, Reward

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False}, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    SessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with SessionLocal() as session:
        yield session
    
    await engine.dispose()

@pytest.mark.asyncio
async def test_credit_reward_flow(db_session):
    service = LedgerService(db_session)
    
    # 1. Credit a reward
    reward = await service.credit_reward("ref_001", "user_abc", 500)
    assert reward.status == "CONFIRMED"
    assert reward.amount == 500
    
    # 2. Check Balance
    balance = await service.get_user_balance("user_abc")
    assert balance == 500

@pytest.mark.asyncio
async def test_idempotency(db_session):
    service = LedgerService(db_session)
    
    # Call twice with same referral_id
    r1 = await service.credit_reward("ref_same", "user_x", 100)
    r2 = await service.credit_reward("ref_same", "user_x", 100)
    
    assert r1.id == r2.id # Should return same object
    
    # Balance should still be 100, not 200
    balance = await service.get_user_balance("user_x")
    assert balance == 100

@pytest.mark.asyncio
async def test_reversal_flow(db_session):
    service = LedgerService(db_session)
    
    # Credit first
    reward = await service.credit_reward("ref_rev", "user_rev", 1000)
    
    # Reverse it
    reversed_reward = await service.reverse_reward(reward.id, "Fraud")
    assert reversed_reward.status == "REVERSED"
    
    # Check Balance (1000 - 1000 = 0)
    balance = await service.get_user_balance("user_rev")
    assert balance == 0
