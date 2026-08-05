import sys
from pathlib import Path

# Ensure the project root is on sys.path when launched via `streamlit run`.
# This is required because Streamlit adds the script's directory, not the CWD.
_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent.parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import datetime
import streamlit as st

from entropi.app.core.logger import setup_logging, get_logger
from entropi.app.ui.dashboard.charts import (
    make_category_donut,
    make_confidence_histogram,
    make_drill_chart,
    make_entropy_pie,
    make_status_bar,
    make_trend_chart,
)
from entropi.app.ui.dashboard.data import load_data, load_entropy_keywords, load_categories
from entropi.app.ui.dashboard.theme import PLOTLY_CONFIG, inject_css

# ── Bootstrap ──────────────────────────────────────────────────────────────────
setup_logging()
logger = get_logger("app.ui")

# ── Page configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Entropi Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    inject_css()

    # ── Entropy keyword reference (loaded once per session) ────────────────────────
    entropy_keywords = load_entropy_keywords()


    # ── Modal dialog for keywords ───────────────────────────────────────────────────
    @st.dialog("Entropy Keywords", width="large")
    def _show_keywords(category: str) -> None:
        st.subheader(category)
        for kw in entropy_keywords.get(category, []):
            st.markdown(f"- {kw}")


    # ── Title ───────────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0 0.5rem 0;">
        <h1 style="
            font-size: 3rem;
            font-weight: 800;
            background: Black;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0;
        ">Entropy Dashboard</h1>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar ────────────────────────────────────────────────────────────────────
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <p style="
            font-weight: 700;
            font-size: 1.1rem;
            color: #0f172a;
            margin: 0.25rem 0 0 0;
        ">Entropy Dashboard</p>
    </div>
    <hr style="border-color: rgba(148,163,184,0.15); margin: 0.5rem 0 1rem 0;">
    """, unsafe_allow_html=True)

    categories = load_categories()
    if not categories:
        st.warning("No data found in the database.")
        st.stop()

    file_choice = st.sidebar.selectbox(
        "📂 Dataset",
        categories,
    )

    df = load_data(file_choice)

    if df.empty:
        st.warning("No data found in the database.")
        st.stop()

    # ── Year range filter ──────────────────────────────────────────────────────────
    all_years = sorted(df["year"].unique())
    if not all_years:
        st.warning("No year records found in dataset.")
        st.stop()

    _default_start = all_years[-5] if len(all_years) >= 5 else all_years[0]
    _default_end = all_years[-1]
    df_year = df[(df["year"] >= _default_start) & (df["year"] <= _default_end)]
    years = sorted(df_year["year"].unique())

    # ── Infographic summary metrics ────────────────────────────────────────────────
    total = len(df_year)
    yes_count = int((df_year["is_entropy"] == True).sum())
    yes_pct = yes_count / total * 100 if total else 0
    year_count = df_year["year"].nunique()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Records", f"{total:,}")
    m2.metric("Entropy Related", f"{yes_count:,}")
    m3.metric("% Entropy ", f"{yes_pct:.1f}%")
    m4.metric("Years Covered", year_count)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════════
    # SECTION 1: Entropy flag per year
    # ══════════════════════════════════════════════════════════════════════════════
    st.markdown("## Entropy Related Research per Year")

    eff_year_data = (
        df_year.groupby(["year", "is_entropy"]).size()
        .reset_index(name="Count")
    )

    cols = st.columns(len(years)) if years else []
    for i, year in enumerate(years):
        yr_data = eff_year_data[eff_year_data["year"] == year]
        y_count = int(yr_data[yr_data["is_entropy"] == True]["Count"].sum())
        n_count = int(yr_data[yr_data["is_entropy"] == False]["Count"].sum())
        yr_total = y_count + n_count
        pct = y_count / yr_total * 100 if yr_total else 0

        with cols[i]:
            st.plotly_chart(make_entropy_pie(str(year), y_count, n_count, pct), width="stretch", config=PLOTLY_CONFIG)

    # ── Year drill-down buttons ────────────────────────────────────────────────────
    btn_cols = st.columns(len(years)) if years else []
    st.session_state.setdefault("drill_year", None)

    for i, year in enumerate(years):
        with btn_cols[i]:
            if st.button(f"{year}", key=f"btn_{year}", width="stretch"):
                st.session_state["drill_year"] = year

    # Drill-down detail section
    if st.session_state["drill_year"]:
        drill_year = st.session_state["drill_year"]

        c1, c2 = st.columns([8, 1])
        with c1:
            st.markdown(f"### 📊 Detail for {drill_year}")
        with c2:
            if st.button("✕ Close", key="reset_drill", width="stretch"):
                st.session_state["drill_year"] = None
                st.rerun()

        df_drill = df_year[df_year["year"] == drill_year]

        cat_drill = (
            df_drill.groupby("category")["is_entropy"]
            .sum()
            .reset_index(name="entropy_count")
        )
        cat_drill_total = df_drill.groupby("category").size().reset_index(name="total")
        cat_drill = cat_drill.merge(cat_drill_total, on="category")

        st.plotly_chart(make_drill_chart(cat_drill, drill_year), width="stretch", config=PLOTLY_CONFIG)

        # Entropy keyword reference — modal per category
        if entropy_keywords:
            st.caption("**Entropy Keywords by Category**")
            kw_btn_cols = st.columns(len(entropy_keywords))
            for j, cat in enumerate(entropy_keywords.keys()):
                with kw_btn_cols[j]:
                    if st.button(cat, key=f"kw_cat_{cat}_{drill_year}", width="stretch"):
                        _show_keywords(cat)

        # Top entropy research table
        st.markdown(f"#### Entropy Researches — {drill_year}")
        yes_drill = df_drill[df_drill["is_entropy"] == True].sort_values(
            "entropy_score", ascending=False
        )
        st.dataframe(
            yes_drill[["title", "category", "entropy_score", "reason"]].head(15),
            width="stretch",
            hide_index=True,
            column_config={
                "title": st.column_config.TextColumn("Title", width="large"),
                "category": st.column_config.TextColumn("Category", width="small"),
                "entropy_score": st.column_config.NumberColumn("Entropy Score", format="%.4f"),
                "reason": st.column_config.TextColumn("Reason", width="medium"),
            },
        )
        st.divider()

    # ══════════════════════════════════════════════════════════════════════════════
    # SECTION 2: Entropy trend line
    # ══════════════════════════════════════════════════════════════════════════════
    st.markdown("## Entropy Research Trend")

    eff_yes_only = eff_year_data[eff_year_data["is_entropy"] == True].copy()
    eff_no_only = eff_year_data[eff_year_data["is_entropy"] == False].copy()

    st.plotly_chart(make_trend_chart(eff_yes_only, eff_no_only), width="stretch", config=PLOTLY_CONFIG)

    # ══════════════════════════════════════════════════════════════════════════════
    # SECTION 3: Category distribution
    # ══════════════════════════════════════════════════════════════════════════════
    st.markdown("## Category Distribution")

    dist_col1, dist_col2 = st.columns([2, 3])

    with dist_col1:
        cat_counts = df_year["category"].value_counts().reset_index()
        cat_counts.columns = ["category", "count"]
        st.plotly_chart(make_category_donut(cat_counts, total), width="stretch", config=PLOTLY_CONFIG)

    with dist_col2:
        status_cat = (
            df_year.groupby(["category", "status"]).size()
            .reset_index(name="count")
        )
        st.plotly_chart(make_status_bar(status_cat), width="stretch", config=PLOTLY_CONFIG)

    # ── Footer ─────────────────────────────────────────────────────────────────────
    current_year = datetime.datetime.now().year
    st.markdown(f"""
    <div style="text-align: center; padding: 2rem 0 1rem 0; color: #64748b; font-size: 0.8rem;">
        <hr style="border-color: rgba(148, 163, 184, 0.15); margin-bottom: 1rem;">
        {current_year} © Pusat Kajian Perlambatan Entropi
    </div>
    """, unsafe_allow_html=True)

except Exception as e:
    if type(e).__name__ in ("StopException", "RerunException", "ScriptControlFlowException"):
        raise e
    logger.error(f"Unhandled error rendering dashboard: {e}", exc_info=True)
    st.error("An unexpected system error occurred while loading the dashboard. Please try again later.")

