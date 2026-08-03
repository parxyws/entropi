"""Research model - central research entity linking all other models."""

from __future__ import annotations

import uuid
from typing import List, Optional, TYPE_CHECKING
from datetime import date, datetime

from sqlalchemy import String, Integer, Text, Date, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base
from .associations import research_authors, research_institutions

if TYPE_CHECKING:
    from .field import Field
    from .category import Category
    from .institution import Institution
    from .author import Author
    from .validation_flag import ValidationFlag


class Research(Base):
    __tablename__ = "researches"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    abstract: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)

    field_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("fields.id"), nullable=True)
    category_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("categories.id"), nullable=True)

    unit: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cluster: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    start_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    finish_at: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    __table_args__ = (
        Index("idx_researches_year", "year"),
        Index("idx_researches_field_id", "field_id"),
        Index("idx_researches_cat_id", "category_id"),
    )

    field: Mapped[Optional["Field"]] = relationship(back_populates="researches")
    category: Mapped[Optional["Category"]] = relationship(back_populates="researches")
    institutions: Mapped[List["Institution"]] = relationship(secondary=research_institutions, back_populates="researches")
    authors: Mapped[List["Author"]] = relationship(secondary=research_authors, back_populates="researches")
    validation_flags: Mapped[List["ValidationFlag"]] = relationship(back_populates="research", cascade="all, delete-orphan")
