"""Author model - research authors (many-to-many with researches)."""

from __future__ import annotations

import uuid
from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..base import Base
from .associations import research_authors

if TYPE_CHECKING:
    from .research import Research


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    nidn: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    researches: Mapped[List["Research"]] = relationship(secondary=research_authors, back_populates="authors")
