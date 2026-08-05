import pandas as pd
import streamlit as st
from pandas import DataFrame
from typing import cast

from entropi.databases.session import engine
from entropi.app.core.logger import get_logger

logger = get_logger("app.ui")


@st.cache_data(ttl=300)
def load_data(category_name: str = "research") -> DataFrame:
    """
    Args:
        category_name: Category name to filter by.
    """
    q = """
        SELECT r.title,
               r.year,
               c.name  AS category,
               v.status,
               v.is_entropy,
               v.confidence_score,
               v.gap,
               pf.name AS predicted_field,
               v.entropy_score,
               af.name AS alt_field,
               v.alt_score,
               v.reason,
               v.batch_id
        FROM researches r
                 INNER JOIN categories c ON r.category_id = c.id
                 LEFT JOIN validation_flags v ON r.id = v.research_id
                 INNER JOIN validation_batches v1 ON v.batch_id = v1.id
                 LEFT JOIN fields pf ON pf.id = v.predicted_field_id
                 LEFT JOIN fields af ON af.id = v.alt_field_id
        WHERE c.name = :category_name
          AND v1.is_active = TRUE
        ORDER BY r.year, r.title;
        """
    try:
        df = cast(DataFrame, pd.read_sql(q, engine, params={"category_name": category_name}))
        if df.empty:
            return DataFrame()
        df["year"] = df["year"].astype(str)
        return df
    except Exception as e:
        logger.error(f"Database error in load_data('{category_name}'): {e}", exc_info=True)
        return DataFrame()


@st.cache_data(ttl=300)
def load_categories() -> list[str]:
    q = """
        SELECT c.name
        FROM categories c
        """
    try:
        df = pd.read_sql(q, engine)
        return df["name"].unique().tolist()
    except Exception as e:
        logger.error(f"Database error in load_categories(): {e}", exc_info=True)
        return []


@st.cache_data(ttl=300)
def load_entropy_keywords() -> dict[str, list[str]]:
    q = """
        SELECT fi.keyword,
               f.name AS field
        FROM field_keywords fi
                 INNER JOIN fields f ON fi.field_id = f.id
        WHERE fi.language = 'EN'
        """
    try:
        df = cast(DataFrame, pd.read_sql(q, engine))
        if df.empty:
            return {}

        keyword_map = {}
        for field in df["field"].unique().tolist():
            field_df = df[df["field"] == field]
            keyword_map[field] = field_df["keyword"].tolist()

        return keyword_map
    except Exception as e:
        logger.error(f"Database error in load_entropy_keywords(): {e}", exc_info=True)
        return {}

