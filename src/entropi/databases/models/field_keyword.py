"""FieldKeyword model - multilingual keywords per academic field."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .field import Field


class FieldKeyword(Base):
    __tablename__ = "field_keywords"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    field_id: Mapped[str] = mapped_column(String(36), ForeignKey("fields.id"), nullable=False)
    keyword: Mapped[str] = mapped_column(String(255), nullable=False)
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="EN")

    __table_args__ = (
        Index("idx_field_keywords_field", "field_id"),
        Index("idx_field_keywords_lookup", "field_id", "keyword"),
    )

    field: Mapped["Field"] = relationship(back_populates="field_keywords")
