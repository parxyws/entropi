"""Shared association tables for many-to-many relationships."""

from sqlalchemy import Column, String, ForeignKey, Table

from ..base import Base


research_authors = Table(
    "research_authors",
    Base.metadata,
    Column("research_id", String(36), ForeignKey("researches.id", ondelete="CASCADE"), primary_key=True),
    Column("author_id", String(36), ForeignKey("authors.id", ondelete="CASCADE"), primary_key=True),
    Column("role", String(128), nullable=True),
)

research_institutions = Table(
    "research_institutions",
    Base.metadata,
    Column("research_id", String(36), ForeignKey("researches.id", ondelete="CASCADE"), primary_key=True),
    Column("institution_id", String(36), ForeignKey("institutions.id", ondelete="CASCADE"), primary_key=True),
)
