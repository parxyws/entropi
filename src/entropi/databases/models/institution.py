"""Institution model - research institutions (many-to-many with researches)."""

from __future__ import annotations

import uuid
from typing import List, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base
from .associations import research_institutions

if TYPE_CHECKING:
    from .research import Research


class Institution(Base):
    __tablename__ = "institutions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    researches: Mapped[List["Research"]] = relationship(secondary=research_institutions, back_populates="institutions")
