"""MLConfig model - key-value ML parameter store.

Stores threshold values used by BaseSentenceModel.classify()
(e.g. confidence_threshold, gap_threshold, entropy_threshold).
"""

from __future__ import annotations

from typing import Optional
from datetime import datetime

from sqlalchemy import String, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class MLConfig(Base):
    __tablename__ = "ml_config"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
