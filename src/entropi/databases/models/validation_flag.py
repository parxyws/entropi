"""ValidationFlag model - per-research ML classification results.

Stores output from BaseSentenceModel.classify() including:
  - predicted field (with confidence/gap)
  - entropy scoring against entropy keywords
  - manual verification flags
"""

from __future__ import annotations

import uuid
from typing import Optional, TYPE_CHECKING
from datetime import datetime

from sqlalchemy import String, Float, Text, DateTime, Boolean, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .research import Research
    from .validation_batch import ValidationBatch
    from .field import Field
    from .entropy_keyword import EntropyKeyword


class ValidationFlag(Base):
    __tablename__ = "validation_flags"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    research_id: Mapped[str] = mapped_column(String(36), ForeignKey("researches.id", ondelete="CASCADE"),
                                             nullable=False)
    batch_id: Mapped[str] = mapped_column(String(36), ForeignKey("validation_batches.id", ondelete="CASCADE"),
                                          nullable=False)

    field_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("fields.id"), nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    alt_field_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("fields.id"), nullable=True)
    alt_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    gap: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[Optional[str]] = mapped_column(String(32), default="Uncategorized", nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    is_entropy: Mapped[bool] = mapped_column(Boolean, default=False)
    entropy_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    top_entropy_keyword_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("entropy_keywords.id"),
                                                                  nullable=True)

    classification_source: Mapped[str] = mapped_column(String(32), default="ml_embedding", nullable=False)
    is_manually_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    input_type_used: Mapped[str] = mapped_column(String(16), default="title", nullable=False)
    detected_language: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    __table_args__ = (
        UniqueConstraint("research_id", "batch_id", name="uq_research_batch"),
        Index("idx_validation_batch_status", "batch_id", "status"),
        Index("idx_validation_batch_lookup", "batch_id", "field_id", "status"),
        Index("idx_validation_entropy", "batch_id", "is_entropy"),
    )

    research: Mapped["Research"] = relationship(back_populates="validation_flags")
    batch: Mapped["ValidationBatch"] = relationship(back_populates="validation_flags")
    predicted_field: Mapped[Optional["Field"]] = relationship(foreign_keys=[field_id])
    alt_field: Mapped[Optional["Field"]] = relationship(foreign_keys=[alt_field_id])
    top_entropy_keyword: Mapped[Optional["EntropyKeyword"]] = relationship(foreign_keys=[top_entropy_keyword_id])
