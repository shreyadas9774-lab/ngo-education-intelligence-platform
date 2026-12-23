"""National Overview page — executive-first summary of UDISE+ 2024-25 data."""

from __future__ import annotations

import streamlit as st

from components.charts import make_horizontal_bar_chart, render_chart
from components.kpis import KpiItem, render_kpi_row
from components.layout import (
    coverage_tone,
    render_callout,
    render_category_strip,
    render_page_header,
    render_section_header,
)
from components.tables import (
    build_national_column_config,
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_category_summary,
    compute_total_facility_deficits,
    filter_national_summary,
)
from src.data_loader import DatasetBundle
from src.indicators import CATEGORIES


def render(bundle: DatasetBundle) -> None:
    """Render the National Overview page."""
    render_page_header(
        eyebrow="India · UDISE+ 2024–25",
        title="National Infrastructure Overview",
        subtitle=(
            "School-weighted national coverage and facility deficits across "
            "India's states and union territories."
        ),
    )

    # Compact primary controls directly above the executive view
    ctrl_col1, ctrl_col2 = st.columns([1.2, 1.4])
    with ctrl_col1:
        scope_choice = st.radio(
            "Indicator Scope",
            options=["All 22 Official", "Core 11 Baseline"],
            horizontal=True,
            key="ov_scope",
        )
    with ctrl_col2:
        metric_choice = st.radio(
            "Chart Metric",
            options=["Coverage (%)", "Schools Without Facility"],
            horizontal=True,
            key="ov_metric",
        )

    scope = "all_22" if scope_choice == "All 22 Official" else "core_11"
    scope_df = filter_national_summary(bundle, scope=scope)
    lowest_row = scope_df.sort_values("coverage_percentage").iloc[0]
    lowest_pct = float(lowest_row["coverage_percentage"])
    total_deficits = compute_total_facility_deficits(scope_df)

    # 1. Four executive KPI cards
    render_kpi_row([
        KpiItem(
            label="Total Schools",
            value=f"{bundle.total_schools:,}",
            subtitle=f"Official UDISE+ 2024–25 count",
            accent="teal",
        ),
        KpiItem(
            label="States & Union Territories",
            value=f"{bundle.state_count}",
            subtitle=f"{len(scope_df)} indicators in selected scope",
            accent="slate",
        ),
        KpiItem(
            label="Lowest National Coverage",
            value=f"{lowest_pct:.2f}%",
            subtitle=f"{lowest_row['label']} ({int(lowest_row['schools_without_facility']):,} missing)",
            accent=coverage_tone(lowest_pct),
            value_tone=coverage_tone(lowest_pct) if coverage_tone(lowest_pct) in ("amber", "red") else "default",
        ),
        KpiItem(
            label="Total Facility Deficits Across Indicators",
            value=f"{total_deficits:,}",
            subtitle=f"Summed across {len(scope_df)} indicators; not unique schools",
            accent="amber",
        ),
    ])

    # 2. Primary executive visualization
    mode = "coverage" if metric_choice == "Coverage (%)" else "deficit"
    render_section_header(
        title=(
            "School-Weighted National Coverage by Indicator"
            if mode == "coverage"
            else "Schools Without Reported Facility by Indicator"
        ),
        description=(
            "Calculated as total schools with each facility divided by total schools nationwide "
            "(not an unweighted average of state percentages)."
            if mode == "coverage"
            else "Absolute national count of schools without each reported facility or specification."
        ),
    )

    hover_cols = (
        ["schools_with_facility", "schools_without_facility", "metric_type_label"]
        if mode == "coverage"
        else ["schools_with_facility", "coverage_percentage", "metric_type_label"]
    )
    fig = make_horizontal_bar_chart(
        scope_df,
        y_col="label",
        x_col="coverage_percentage" if mode == "coverage" else "schools_without_facility",
        mode=mode,
        hover_extra_cols=hover_cols,
        height=max(380, len(scope_df) * 28 + 80),
    )
    render_chart(fig, key=f"ov_main_chart_{scope}_{mode}")

    # 3. Category summary strip
    render_section_header(
        title="Coverage by Thematic Category",
        description="Equal-weight average of school-weighted indicator percentages within each category.",
    )
    cat_df = build_category_summary(bundle, scope=scope)
    render_category_strip(cat_df)

    # 4. Secondary filters, detailed table & export placed cleanly below main content
    st.divider()
    render_section_header(
        title="Detailed National Indicator Table",
        description="Filter the underlying summary by thematic category and export to CSV.",
    )

    available_cats = [c for c in CATEGORIES if c in set(scope_df["category"].tolist())]
    selected_cats = st.multiselect(
        "Filter by category",
        options=available_cats,
        default=available_cats,
        key="ov_categories",
    )

    table_df = filter_national_summary(
        bundle,
        scope=scope,
        categories=selected_cats if selected_cats else available_cats,
    ).sort_values("coverage_percentage", ascending=True)

    display_cols = [
        "label",
        "category",
        "subcategory",
        "metric_type_label",
        "schools_with_facility",
        "schools_without_facility",
        "coverage_percentage",
    ]
    render_styled_table(
        table_df[display_cols],
        column_config=build_national_column_config(),
        height=min(560, 42 + len(table_df) * 35),
        key="ov_table",
    )

    render_callout(
        title="Terminology Note",
        body=(
            "Total Facility Deficits Across Indicators sums missing-facility counts across "
            "all selected indicators and therefore double-counts schools lacking multiple "
            "facilities. It does not represent the number of unique underserved schools."
        ),
        tone="neutral",
    )

    dl_col, _ = st.columns([1, 3])
    with dl_col:
        render_csv_download(
            table_df[display_cols],
            filename=f"national_infrastructure_{scope}.csv",
            label="Download National Summary CSV",
            key="ov_download",
        )
