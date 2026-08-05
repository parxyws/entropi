"""initialize entropy table

Revision ID: 7542d6663125
Revises:
Create Date: 2026-08-05 14:22:11.415819

Creates all tables, indexes, and constraints that match the ORM models
defined in ``entropi.databases.models``.

For an **existing** database already set up from the raw SQL script, run::

    alembic stamp head

instead of ``alembic upgrade head`` to mark the schema as current
without re-executing DDL.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7542d6663125"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── categories ────────────────────────────────────────────────────────────
    op.create_table(
        "categories",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("name", sa.String(128), nullable=False, unique=True),
        sa.Column("description", sa.String(255), nullable=True),
    )

    # ── fields ────────────────────────────────────────────────────────────────
    op.create_table(
        "fields",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False, unique=True),
    )

    # ── institutions ──────────────────────────────────────────────────────────
    op.create_table(
        "institutions",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
    )

    # ── authors ───────────────────────────────────────────────────────────────
    op.create_table(
        "authors",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("nidn", sa.String(255), nullable=True),
    )

    # ── field_keywords ────────────────────────────────────────────────────────
    op.create_table(
        "field_keywords",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("field_id", sa.String(36), sa.ForeignKey("fields.id"), nullable=False),
        sa.Column("keyword", sa.String(255), nullable=False),
        sa.Column("language", sa.String(8), nullable=False, server_default="EN"),
    )
    op.create_index("idx_field_keywords_field", "field_keywords", ["field_id"])
    op.create_index("idx_field_keywords_lookup", "field_keywords", ["field_id", "keyword"])

    # ── entropy_keywords ──────────────────────────────────────────────────────
    op.create_table(
        "entropy_keywords",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("field_id", sa.String(36), sa.ForeignKey("fields.id"), nullable=False),
        sa.Column("keyword", sa.String(255), nullable=False),
        sa.Column("language", sa.String(8), nullable=False, server_default="EN"),
    )
    op.create_index("idx_entropy_keywords_field", "entropy_keywords", ["field_id"])

    # ── researches ────────────────────────────────────────────────────────────
    op.create_table(
        "researches",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("abstract", sa.Text, nullable=True),
        sa.Column("year", sa.Integer, nullable=False),
        sa.Column("field_id", sa.String(36), sa.ForeignKey("fields.id"), nullable=True),
        sa.Column("category_id", sa.String(36), sa.ForeignKey("categories.id"), nullable=True),
        sa.Column("unit", sa.String(255), nullable=True),
        sa.Column("cluster", sa.String(255), nullable=True),
        sa.Column("start_at", sa.Date, nullable=True),
        sa.Column("finish_at", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.current_timestamp()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.current_timestamp()),
    )
    op.create_index("idx_researches_year", "researches", ["year"])
    op.create_index("idx_researches_field_id", "researches", ["field_id"])
    op.create_index("idx_researches_cat_id", "researches", ["category_id"])

    # ── research_authors (association) ────────────────────────────────────────
    op.create_table(
        "research_authors",
        sa.Column(
            "research_id", sa.String(36),
            sa.ForeignKey("researches.id", ondelete="CASCADE"),
            primary_key=True, nullable=False,
        ),
        sa.Column(
            "author_id", sa.String(36),
            sa.ForeignKey("authors.id", ondelete="CASCADE"),
            primary_key=True, nullable=False,
        ),
        sa.Column("role", sa.String(128), nullable=True),
    )
    op.create_index("idx_research_authors_author", "research_authors", ["author_id"])

    # ── research_institutions (association) ───────────────────────────────────
    op.create_table(
        "research_institutions",
        sa.Column(
            "research_id", sa.String(36),
            sa.ForeignKey("researches.id", ondelete="CASCADE"),
            primary_key=True, nullable=False,
        ),
        sa.Column(
            "institution_id", sa.String(36),
            sa.ForeignKey("institutions.id", ondelete="CASCADE"),
            primary_key=True, nullable=False,
        ),
    )
    op.create_index("idx_research_inst_institution", "research_institutions", ["institution_id"])

    # ── validation_batches ────────────────────────────────────────────────────
    op.create_table(
        "validation_batches",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("name", sa.String(128), nullable=False),
        sa.Column("model_version", sa.String(64), nullable=False),
        sa.Column("input_type", sa.String(16), nullable=False),
        sa.Column("confidence_threshold", sa.Float, nullable=False),
        sa.Column("gap_threshold", sa.Float, nullable=False),
        sa.Column("entropy_threshold", sa.Float, nullable=False),
        sa.Column("config_snapshot", sa.Text, nullable=True),
        sa.Column("total_records", sa.Integer, server_default="0"),
        sa.Column("clear_count", sa.Integer, server_default="0"),
        sa.Column("ambiguous_count", sa.Integer, server_default="0"),
        sa.Column("uncategorized_count", sa.Integer, server_default="0"),
        sa.Column("entropy_count", sa.Integer, server_default="0"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.current_timestamp()),
    )
    op.create_index("idx_batches_active", "validation_batches", ["is_active"])
    op.create_index(
        "idx_one_active_batch",
        "validation_batches",
        ["is_active"],
        unique=True,
        sqlite_where=sa.text("is_active = 1"),
        postgresql_where=sa.text("is_active = true"),
    )

    # ── validation_flags ──────────────────────────────────────────────────────
    op.create_table(
        "validation_flags",
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column(
            "research_id", sa.String(36),
            sa.ForeignKey("researches.id", ondelete="CASCADE"), nullable=False,
        ),
        sa.Column(
            "batch_id", sa.String(36),
            sa.ForeignKey("validation_batches.id", ondelete="CASCADE"), nullable=False,
        ),
        sa.Column("field_id", sa.String(36), sa.ForeignKey("fields.id"), nullable=True),
        sa.Column("confidence_score", sa.Float, nullable=True),
        sa.Column("alt_field_id", sa.String(36), sa.ForeignKey("fields.id"), nullable=True),
        sa.Column("alt_score", sa.Float, nullable=True),
        sa.Column("gap", sa.Float, nullable=True),
        sa.Column("status", sa.String(32), server_default="Uncategorized", nullable=True),
        sa.Column("reason", sa.Text, nullable=True),
        sa.Column("is_entropy", sa.Boolean, server_default="0"),
        sa.Column("entropy_score", sa.Float, nullable=True),
        sa.Column(
            "top_entropy_keyword_id", sa.String(36),
            sa.ForeignKey("entropy_keywords.id"), nullable=True,
        ),
        sa.Column("classification_source", sa.String(32), server_default="ml_embedding", nullable=False),
        sa.Column("is_manually_verified", sa.Boolean, server_default="0", nullable=False),
        sa.Column("input_type_used", sa.String(16), server_default="title", nullable=False),
        sa.Column("detected_language", sa.String(8), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint("research_id", "batch_id", name="uq_research_batch"),
    )
    op.create_index("idx_validation_batch_status", "validation_flags", ["batch_id", "status"])
    op.create_index("idx_validation_batch_lookup", "validation_flags", ["batch_id", "field_id", "status"])
    op.create_index("idx_validation_entropy", "validation_flags", ["batch_id", "is_entropy"])

    # ── ml_config ─────────────────────────────────────────────────────────────
    op.create_table(
        "ml_config",
        sa.Column("key", sa.String(64), primary_key=True, nullable=False),
        sa.Column("value", sa.Float, nullable=False),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.current_timestamp()),
    )


def downgrade() -> None:
    op.drop_table("ml_config")
    op.drop_index("idx_validation_entropy", table_name="validation_flags")
    op.drop_index("idx_validation_batch_lookup", table_name="validation_flags")
    op.drop_index("idx_validation_batch_status", table_name="validation_flags")
    op.drop_table("validation_flags")
    op.drop_index("idx_one_active_batch", table_name="validation_batches")
    op.drop_index("idx_batches_active", table_name="validation_batches")
    op.drop_table("validation_batches")
    op.drop_index("idx_research_inst_institution", table_name="research_institutions")
    op.drop_table("research_institutions")
    op.drop_index("idx_research_authors_author", table_name="research_authors")
    op.drop_table("research_authors")
    op.drop_index("idx_researches_cat_id", table_name="researches")
    op.drop_index("idx_researches_field_id", table_name="researches")
    op.drop_index("idx_researches_year", table_name="researches")
    op.drop_table("researches")
    op.drop_index("idx_entropy_keywords_field", table_name="entropy_keywords")
    op.drop_table("entropy_keywords")
    op.drop_index("idx_field_keywords_lookup", table_name="field_keywords")
    op.drop_index("idx_field_keywords_field", table_name="field_keywords")
    op.drop_table("field_keywords")
    op.drop_table("authors")
    op.drop_table("institutions")
    op.drop_table("fields")
    op.drop_table("categories")
