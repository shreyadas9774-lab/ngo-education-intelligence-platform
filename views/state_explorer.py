"""State Explorer page — individual state/UT profile vs. weighted national baseline."""

from __future__ import annotations

import streamlit as st

from components.charts import (
    make_diverging_delta_chart,
    make_horizontal_bar_chart,
    render_chart,
)
from components.kpis import KpiItem, render_kpi_row
from components.layout import (
    coverage_tone,
    render_callout,
    render_page_header,
    render_section_header,
)
from components.tables import (
    build_state_detail_column_config,
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_state_detail_table,
    build_state_paired_audit,
)
from src.data_loader import DatasetBundle
from src.indicators import CATEGORIES


def render(bundle: DatasetBundle) -> None:
    """Render the State Explorer page."""
    render_page_header(
        eyebrow="State & UT Intelligence",
        title="State Explorer",
        subtitle=(
            "Examine indicator coverage, percentage-point variance versus the "
            "school-weighted national baseline, and absolute school deficits for any state or UT."
        ),
    )

    states = sorted(bundle.primary["state"].unique().tolist())
    c1, c2, c3 = st.columns([1.4, 1.0, 1.4])
    with c1:
        selected_state = st.selectbox(
            "State / Union Territory",
            options=states,
            index=states.index("Meghalaya") if "Meghalaya" in states else 0,
            key="se_state",
        )
    with c2:
        scope_choice = st.radio(
            "Indicator Scope",
            options=["All 22 Official", "Core 11 Baseline"],
            horizontal=True,
            key="se_scope",
        )
    with c3:
        selected_cats = st.multiselect(
            "Category Filter",
            options=list(CATEGORIES),
            default=list(CATEGORIES),
            key="se_categories",
        )

    scope = "all_22" if scope_choice == "All 22 Official" else "core_11"
    active_cats = selected_cats if selected_cats else list(CATEGORIES)

    state_primary = bundle.primary[bundle.primary["state"] == selected_state].iloc[0]
    total_schools = int(state_primary["total_schools"])
    detail_df = build_state_detail_table(
        bundle,
        state=selected_state,
        scope=scope,
        categories=active_cats,
    )

    if detail_df.empty:
        render_callout(
            "No indicators match the selected scope and category filter. Select additional categories.",
            tone="amber",
        )
        return

    avg_cov = float(detail_df["state_coverage"].mean())
    below_50 = int((detail_df["state_coverage"] < 50.0).sum())
    largest_gap_row = detail_df.sort_values("schools_missing", ascending=False).iloc[0]

    # Paired gap highlight for this state (distinguishing functionality vs. enhanced spec)
    state_pairs = build_state_paired_audit(bundle)
    state_pairs = state_pairs[state_pairs["state"] == selected_state]
    func_only = state_pairs[state_pairs["pair_kind"] == "Functionality Gap"]
    top_func = func_only.sort_values("gap_pct_points", ascending=False).iloc[0]

    render_kpi_row([
        KpiItem(
            label="Total Schools",
            value=f"{total_schools:,}",
            subtitle=selected_state,
            accent="teal",
        ),
        KpiItem(
            label="Average Coverage (In View)",
            value=f"{avg_cov:.2f}%",
            subtitle=f"Descriptive mean across {len(detail_df)} indicators",
            accent=coverage_tone(avg_cov),
        ),
        KpiItem(
            label="Indicators Below 50%",
            value=f"{below_50}",
            subtitle=f"Out of {len(detail_df)} selected indicators",
            accent="red" if below_50 >= 5 else ("amber" if below_50 >= 2 else "teal"),
            value_tone="red" if below_50 >= 5 else ("amber" if below_50 >= 2 else "default"),
        ),
        KpiItem(
            label="Largest School Deficit",
            value=f"{int(largest_gap_row['schools_missing']):,}",
            subtitle=f"{largest_gap_row['label']} ({float(largest_gap_row['state_coverage']):.1f}%)",
            accent="amber",
        ),
        KpiItem(
            label="Largest Functionality Gap",
            value=f"{float(top_func['gap_pct_points']):.2f} pp",
            subtitle=f"{top_func['label'].replace('Functional ', '')} ({int(top_func['non_functional_schools']):,} schools)",
            accent="red" if float(top_func["gap_pct_points"]) >= 10 else "slate",
        ),
    ])

    tab_cov, tab_delta = st.tabs([
        "Coverage vs. National Baseline",
        "Percentage-Point Variance (Δ pp)",
    ])

    with tab_cov:
        render_section_header(
            title=f"{selected_state} — Indicator Coverage (%)",
            description="Bars show reported state coverage; use hover tooltips to compare against the school-weighted national benchmark.",
        )
        hover_df = detail_df.rename(
            columns={
                "schools_missing": "schools_without_facility",
            }
        )
        fig_cov = make_horizontal_bar_chart(
            hover_df,
            y_col="label",
            x_col="state_coverage",
            mode="coverage",
            hover_extra_cols=[
                "schools_with_facility",
                "schools_without_facility",
                "metric_type_label",
            ],
            height=max(360, len(detail_df) * 28 + 80),
        )
        render_chart(fig_cov, key=f"se_cov_{selected_state}_{scope}")

    with tab_delta:
        render_section_header(
            title=f"{selected_state} vs. School-Weighted National Baseline",
            description="Positive values (teal) exceed the weighted national rate; negative values trail the baseline.",
        )
        fig_delta = make_diverging_delta_chart(
            detail_df,
            y_col="label",
            delta_col="delta_vs_national_pp",
            height=max(360, len(detail_df) * 27 + 80),
        )
        render_chart(fig_delta, key=f"se_delta_{selected_state}_{scope}")

    render_section_header(
        title="State Indicator Detail Table",
        description=(
            "Includes coverage %, school-weighted national benchmark %, percentage-point "
            "difference, and absolute school counts."
        ),
    )

    display_cols = [
        "label",
        "category",
        "subcategory",
        "metric_type_label",
        "state_coverage",
        "national_weighted_coverage",
        "delta_vs_national_pp",
        "schools_with_facility",
        "schools_missing",
    ]
    render_styled_table(
        detail_df[display_cols],
        column_config=build_state_detail_column_config(),
        height=min(620, 44 + len(detail_df) * 35),
        key="se_table",
    )

    render_callout(
        title="Interpretation Note",
        body=(
            "Descriptive averages summarize selected indicators equally and are not official "
            "education-quality scores. Lower reported coverage highlights areas for further "
            "investigation and does not independently establish programme priority."
        ),
        tone="neutral",
    )

    slug = selected_state.lower().replace(" ", "_")
    render_csv_download(
        detail_df[display_cols],
        filename=f"{slug}_infrastructure_{scope}.csv",
        label=f"Download {selected_state} CSV",
        key="se_download",
    )
