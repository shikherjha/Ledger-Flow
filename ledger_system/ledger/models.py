import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from ledger_system.core.database import Base

class Reward(Base):
    __tablename__ = "rewards"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    referral_id = Column(String, unique=True, index=True, nullable=False)  # Idempotency key
    referrer_id = Column(String, index=True, nullable=False)
    status = Column(String, default="PENDING", index=True)  # PENDING, CONFIRMED, PAID, REVERSED
    amount = Column(Integer, nullable=False)  # In smallest unit (e.g., cents/paise)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to ledger entries for audit
    ledger_entries = relationship("LedgerEntry", back_populates="reward")

class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, index=True, nullable=False)
    amount = Column(Integer, nullable=False)  # Positive for credit, negative for debit/reversal
    currency = Column(String, default="USD")
    entry_type = Column(String, nullable=False)  # CREDIT, DEBIT, REVERSAL
    reference_id = Column(String, ForeignKey("rewards.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata_info = Column(JSON, default={})  # 'metadata' is reserved in some SQL contexts, using metadata_info

    reward = relationship("Reward", back_populates="ledger_entries")
