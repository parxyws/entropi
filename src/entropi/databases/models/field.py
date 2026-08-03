"""Field model - academic fields with multilingual keywords."""

from __future__ import annotations

import uuid
from typing import List, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base

if TYPE_CHECKING:
    from .research import Research
    from .field_keyword import FieldKeyword
    from .entropy_keyword import EntropyKeyword


class Field(Base):
    __tablename__ = "fields"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    researches: Mapped[List["Research"]] = relationship(back_populates="field")
    field_keywords: Mapped[List["FieldKeyword"]] = relationship(back_populates="field", cascade="all, delete-orphan")
    entropy_keywords: Mapped[List["EntropyKeyword"]] = relationship(back_populates="field", cascade="all, delete-orphan")
