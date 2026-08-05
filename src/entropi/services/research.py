import uuid
from dataclasses import dataclass
from typing import Any

import pandas as pd
from sqlalchemy import insert, select
from sqlalchemy.orm import Session

from entropi.app.core.logger import get_logger
from entropi.databases.models import (
    Author,
    Field,
    Institution,
    Research,
    research_authors,
    research_institutions,
)
from entropi.util.loader import load_research_data
from entropi.util.prepocessor import (
    formatting_author,
    formatting_institution,
    parse_date,
    parse_year,
    sanitize_casing,
)

logger = get_logger("app.services.research")


@dataclass
class ResearchResult:
    total: int
    skipped: int = 0


def create_research_data(tmp_path: str, session: Session) -> ResearchResult:
    logger.info(f"Starting research data processing from file: {tmp_path}")
    df = load_research_data(tmp_path)
    if df.empty:
        logger.warning(f"Research file is empty: {tmp_path}")
        return ResearchResult(total=0, skipped=0)

    # 1. Pre-fetch field lookup map (name.lower() -> id)
    fields = session.scalars(select(Field)).all()
    field_lookup: dict[str, str] = {f.name.strip().lower(): f.id for f in fields}

    # 2. Pre-fetch existing records to avoid duplicates & reuse entities
    existing_researches = {
        (r.title.strip(), (r.abstract or "").strip(), r.year, r.field_id)
        for r in session.scalars(select(Research)).all()
    }


    existing_authors: dict[tuple[str, str | None], Author] = {}
    for author in session.scalars(select(Author)).all():
        key = (author.name.strip().lower(), author.nidn.strip() if author.nidn else None)
        existing_authors[key] = author

    existing_institutions: dict[str, Institution] = {}
    for inst in session.scalars(select(Institution)).all():
        existing_institutions[inst.name.strip().lower()] = inst

    new_researches: list[Research] = []
    new_authors: list[Author] = []
    new_institutions: list[Institution] = []
    new_research_authors: list[dict[str, Any]] = []
    new_research_institutions: list[dict[str, Any]] = []
    skipped_count = 0

    for _, row in df.iterrows():
        title_val = str(row["title"]) if pd.notna(row["title"]) else ""
        title = sanitize_casing(title_val).strip()
        if not title:
            skipped_count += 1
            continue

        abstract_val = str(row["abstract"]) if pd.notna(row["abstract"]) else None
        abstract = sanitize_casing(abstract_val).strip() if abstract_val else None

        year = parse_year(row["year"])
        start_at = parse_date(row["started at"])
        finish_at = parse_date(row["finished at"])

        field_name = str(row["field"]).strip().lower() if pd.notna(row["field"]) else ""
        field_id = field_lookup.get(field_name)

        # Research duplicate check
        research_key = (title, abstract or "", year, field_id)
        if research_key in existing_researches:
            skipped_count += 1
            continue

        existing_researches.add(research_key)
        research_id = str(uuid.uuid4())

        research = Research(
            id=research_id,
            title=title,
            abstract=abstract,
            year=year,
            field_id=field_id,
            start_at=start_at,
            finish_at=finish_at,
        )
        new_researches.append(research)

        # Process Institutions
        inst_raw = row.get("institution")
        if pd.notna(inst_raw):
            formatted_insts = formatting_institution(str(inst_raw))
            seen_inst_in_row: set[str] = set()
            for inst_name in formatted_insts:
                inst_name_clean = inst_name.strip()
                if not inst_name_clean:
                    continue
                norm_inst_key = inst_name_clean.lower()

                if norm_inst_key in existing_institutions:
                    inst_obj = existing_institutions[norm_inst_key]
                else:
                    inst_obj = Institution(
                        id=str(uuid.uuid4()),
                        name=inst_name_clean,
                    )
                    existing_institutions[norm_inst_key] = inst_obj
                    new_institutions.append(inst_obj)

                if inst_obj.id not in seen_inst_in_row:
                    seen_inst_in_row.add(inst_obj.id)
                    new_research_institutions.append({
                        "research_id": research_id,
                        "institution_id": inst_obj.id,
                    })

        # Process Authors
        author_raw = row.get("author")
        if pd.notna(author_raw):
            formatted_authors = formatting_author(str(author_raw))
            seen_author_in_row: set[str] = set()
            for author_dict in formatted_authors:
                author_name = author_dict.get("name")
                if not author_name or not str(author_name).strip():
                    continue
                author_name_clean = str(author_name).strip()
                nidn = author_dict.get("nidn")
                nidn_clean = str(nidn).strip() if nidn else None
                role = author_dict.get("role")
                role_clean = str(role).strip() if role else None

                norm_author_key = (author_name_clean.lower(), nidn_clean)
                if norm_author_key in existing_authors:
                    author_obj = existing_authors[norm_author_key]
                else:
                    author_obj = Author(
                        id=str(uuid.uuid4()),
                        name=author_name_clean,
                        nidn=nidn_clean,
                    )
                    existing_authors[norm_author_key] = author_obj
                    new_authors.append(author_obj)

                if author_obj.id not in seen_author_in_row:
                    seen_author_in_row.add(author_obj.id)
                    new_research_authors.append({
                        "research_id": research_id,
                        "author_id": author_obj.id,
                        "role": role_clean,
                    })

    if new_institutions:
        session.add_all(new_institutions)
    if new_authors:
        session.add_all(new_authors)
    if new_researches:
        session.add_all(new_researches)

    session.flush()

    if new_research_institutions:
        session.execute(insert(research_institutions), new_research_institutions)
    if new_research_authors:
        session.execute(insert(research_authors), new_research_authors)

    session.commit()

    logger.info(
        f"Research data upload complete. Inserted: {len(new_researches)}, Skipped: {skipped_count}"
    )
    return ResearchResult(total=len(new_researches), skipped=skipped_count)



