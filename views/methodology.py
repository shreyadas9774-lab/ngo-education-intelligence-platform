"""Methodology & Data page — indicator dictionary, weighting audit, provenance & exports."""

from __future__ import annotations

import streamlit as st

from components.kpis import KpiItem, render_kpi_row
from components.layout import (
    render_callout,
    render_page_header,
    render_section_header,
)
from components.tables import (
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_weighted_vs_unweighted_table,
    format_metric_type,
)
from src.data_loader import DatasetBundle
from src.indicators import CATEGORIES


def render(bundle: DatasetBundle) -> None:
    """Render the Methodology & Data page."""
    render_page_header(
        eyebrow="Documentation & Provenance",
        title="Methodology & Data",
        subtitle=(
            "Complete UDISE+ 2024–25 indicator dictionary, weighting methodology, "
            "data integrity notes, and downloadable datasets."
        ),
    )

    render_kpi_row([
        KpiItem(
            label="Primary Dataset",
            value="UDISE+ 2024–25",
            subtitle="Read-only official source CSV",
            accent="teal",
        ),
        KpiItem(
            label="Records & Coverage",
            value=f"{bundle.state_count} × {bundle.primary.shape[1]}",
            subtitle=f"{bundle.total_schools:,} total schools · 0 missing values",
            accent="slate",
        ),
        KpiItem(
            label="Official Indicators",
            value=f"{len(bundle.catalog)}",
            subtitle="14 availability · 6 functionality · 1 enhanced spec · 1 health service",
            accent="slate",
        ),
        KpiItem(
            label="Legacy Kaggle Data",
            value="Excluded",
            subtitle="Retained for reference only; never merged",
            accent="amber",
        ),
    ])

    # 1. Filterable 22-indicator Data Dictionary
    render_section_header(
        title="Official 22-Indicator Data Dictionary",
        description=(
            "Search and filter every UDISE+ 2024–25 column. Medical Checkup is grouped under "
            "Water, Sanitation and Hygiene with explicit subcategory 'School Health'."
        ),
    )

    c1, c2, c3 = st.columns([1.3, 1.1, 1.2])
    with c1:
        cat_filter = st.multiselect(
            "Category",
            options=list(CATEGORIES),
            default=list(CATEGORIES),
            key="md_cat_filter",
        )
    with c2:
        type_options = sorted(bundle.catalog["metric_type"].unique().tolist())
        type_filter = st.multiselect(
            "Metric Type",
            options=type_options,
            default=type_options,
            format_func=format_metric_type,
            key="md_type_filter",
        )
    with c3:
        search_q = st.text_input(
            "Search label, column, or description",
            placeholder="e.g. CWSN, School Health, solar...",
            key="md_search",
        ).strip().lower()

    cat_df = bundle.catalog.copy()
    cat_df["metric_type_label"] = cat_df["metric_type"].map(format_metric_type)
    if cat_filter:
        cat_df = cat_df[cat_df["category"].isin(cat_filter)]
    if type_filter:
        cat_df = cat_df[cat_df["metric_type"].isin(type_filter)]
    if search_q:
        mask = (
            cat_df["label"].str.lower().str.contains(search_q, na=False)
            | cat_df["key"].str.lower().str.contains(search_q, na=False)
            | cat_df["subcategory"].str.lower().str.contains(search_q, na=False)
            | cat_df["description"].str.lower().str.contains(search_q, na=False)
        )
        cat_df = cat_df[mask]

    dict_cols = [
        "label",
        "key",
        "pct_column",
        "category",
        "subcategory",
        "metric_type_label",
        "is_core_11",
        "paired_availability",
        "description",
    ]
    render_styled_table(
        cat_df[dict_cols],
        column_config={
            "label": st.column_config.TextColumn("Indicator", width="large"),
            "key": st.column_config.TextColumn("Count Column", width="large"),
            "pct_column": st.column_config.TextColumn("Pct Column", width="large"),
            "category": st.column_config.TextColumn("Category", width="medium"),
            "subcategory": st.column_config.TextColumn("Subcategory", width="medium"),
            "metric_type_label": st.column_config.TextColumn("Type", width="medium"),
            "is_core_11": st.column_config.CheckboxColumn("Core 11"),
            "paired_availability": st.column_config.TextColumn("Paired Base", width="medium"),
            "description": st.column_config.TextColumn("Definition", width="large"),
        },
        height=430,
        key="md_dict_table",
    )

    st.divider()

    # 2. Weighted vs. Unweighted Coverage Explanation
    render_section_header(
        title="Weighted National Coverage vs. Unweighted State Averages",
        description=(
            "State sizes span 36 schools (Lakshadweep) to 262,358 schools (Uttar Pradesh). "
            "National benchmarks in this platform always use school-weighted totals."
        ),
    )

    wvu_scope_choice = st.radio(
        "Scope for Divergence Table",
        options=["All 22 Official", "Core 11 Baseline"],
        horizontal=True,
        key="md_wvu_scope",
    )
    wvu_scope = "all_22" if wvu_scope_choice == "All 22 Official" else "core_11"
    wvu_df = build_weighted_vs_unweighted_table(bundle, scope=wvu_scope)

    render_styled_table(
        wvu_df,
        column_config={
            "Weighted National (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Unweighted State Avg (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Difference (Unwt - Wt, pp)": st.column_config.NumberColumn(format="%+.2f"),
        },
        height=min(460, 44 + len(wvu_df) * 35),
        key="md_wvu_table",
    )

    render_callout(
        title="Key Analytical Rules & Limitations",
        body=(
            "1. Total Facility Deficits Across Indicators sums missing-facility counts across "
            "multiple indicators and must not be read as unique underserved schools. "
            "2. ramp_with_handrails is classified as an Enhanced Accessibility Specification "
            "paired with ramp availability (not a non-functional ramp count). "
            "3. functional_rainwater_harvesting has no separate raw availability column in the "
            "source dataset. "
            "4. Descriptive state averages are not official education-quality scores or causal "
            "measures of NGO impact."
        ),
        tone="amber",
    )

    st.divider()

    # 3. Download Centre
    render_section_header(
        title="Download Centre",
        description="Reproducible CSVs generated strictly from official UDISE+ 2024–25 data.",
    )
    d1, d2, d3 = st.columns(3)
    with d1:
        render_csv_download(
            bundle.primary,
            "udise_2024_25.csv",
            "Primary Dataset (36×46)",
            key="dl_primary",
        )
        render_csv_download(
            bundle.national_22,
            "national_summary_22.csv",
            "National Summary (22)",
            key="dl_nat_22",
        )
        render_csv_download(
            bundle.legacy_national_11,
            "national_infrastructure_summary.csv",
            "National Summary (Core 11)",
            key="dl_nat_11",
        )
    with d2:
        render_csv_download(
            bundle.state_coverage_22,
            "state_coverage_22.csv",
            "State Coverage (22)",
            key="dl_cov_22",
        )
        render_csv_download(
            bundle.state_gaps_22,
            "state_gaps_22.csv",
            "State Gaps (22)",
            key="dl_gaps_22",
        )
        render_csv_download(
            bundle.state_profiles_22,
            "state_profiles_22.csv",
            "State Profiles (22)",
            key="dl_prof_22",
        )
    with d3:
        render_csv_download(
            bundle.functionality_gaps_22,
            "functionality_gaps_22.csv",
            "Paired Gap Audit (216 rows)",
            key="dl_func_22",
        )
        render_csv_download(
            bundle.lowest_coverage_22,
            "lowest_coverage_22.csv",
            "Lowest Coverage Bottom-5 (22)",
            key="dl_low_22",
        )
        render_csv_download(
            bundle.catalog,
            "indicator_catalog.csv",
            "Indicator Catalog (22)",
            key="dl_cat",
        )
