"""ValidationBatch model - ML classification batch configuration and statistics."""

from __future__ import annotations

import uuid
from typing import List, Optional, TYPE_CHECKING
from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, Boolean, Column, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .validation_flag import ValidationFlag


class ValidationBatch(Base):
    __tablename__ = "validation_batches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)
    input_type: Mapped[str] = mapped_column(String(16), nullable=False)

    confidence_threshold: Mapped[float] = mapped_column(Float, nullable=False)
    gap_threshold: Mapped[float] = mapped_column(Float, nullable=False)
    entropy_threshold: Mapped[float] = mapped_column(Float, nullable=False)

    config_snapshot: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    total_records: Mapped[int] = mapped_column(Integer, default=0)
    clear_count: Mapped[int] = mapped_column(Integer, default=0)
    ambiguous_count: Mapped[int] = mapped_column(Integer, default=0)
    uncategorized_count: Mapped[int] = mapped_column(Integer, default=0)
    entropy_count: Mapped[int] = mapped_column(Integer, default=0)

    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    __table_args__ = (
        Index("idx_batches_active", "is_active"),
        Index(
            "idx_one_active_batch",
            "is_active",
            unique=True,
            postgresql_where=(Column("is_active") == True),
            sqlite_where=(Column("is_active") == True),
        ),
    )

    validation_flags: Mapped[List["ValidationFlag"]] = relationship(back_populates="batch", cascade="all, delete-orphan")
