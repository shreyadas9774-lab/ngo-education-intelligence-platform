"""Infrastructure Gap Intelligence page — scale vs. coverage deficits & profiles."""

from __future__ import annotations

import streamlit as st

from components.charts import make_quadrant_scatter_chart, render_chart
from components.kpis import KpiItem, render_kpi_row
from components.layout import (
    coverage_tone,
    render_callout,
    render_page_header,
    render_section_header,
)
from components.tables import (
    build_lowest_coverage_column_config,
    build_profiles_column_config,
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_quadrant_data,
    compute_total_facility_deficits,
    filter_indicators,
    filter_national_summary,
)
from src.data_loader import DatasetBundle
from src.indicators import INDICATORS_BY_KEY, format_indicator_name


def render(bundle: DatasetBundle) -> None:
    """Render the Infrastructure Gap Intelligence page."""
    render_page_header(
        eyebrow="Deficit & Scale Analysis",
        title="Infrastructure Gap Intelligence",
        subtitle=(
            "Pair coverage percentages with absolute school counts to locate both "
            "low-coverage states and large-scale facility deficits."
        ),
    )

    c1, c2 = st.columns([1.0, 1.6])
    with c1:
        scope_choice = st.radio(
            "Indicator Scope",
            options=["All 22 Official", "Core 11 Baseline"],
            horizontal=True,
            key="gi_scope",
        )
    scope = "all_22" if scope_choice == "All 22 Official" else "core_11"
    specs = filter_indicators(scope=scope)
    ind_keys = [s.key for s in specs]

    with c2:
        focus_key = st.selectbox(
            "Focus Indicator for Quadrant Analysis",
            options=ind_keys,
            index=ind_keys.index("internet") if "internet" in ind_keys else 0,
            format_func=lambda k: INDICATORS_BY_KEY[k].label,
            key="gi_indicator",
        )

    focus_spec = INDICATORS_BY_KEY[focus_key]
    quad_df = build_quadrant_data(bundle, focus_key)
    top_deficit_state = quad_df.iloc[0]
    nat_subset = filter_national_summary(bundle, scope=scope)
    nat_focus = nat_subset[nat_subset["key"] == focus_key].iloc[0]
    total_deficits = compute_total_facility_deficits(nat_subset)

    render_kpi_row([
        KpiItem(
            label=f"{focus_spec.label} Missing",
            value=f"{int(nat_focus['schools_without_facility']):,}",
            subtitle="Schools without reported facility nationwide",
            accent="red",
            value_tone="red",
        ),
        KpiItem(
            label="Weighted National Coverage",
            value=f"{float(nat_focus['coverage_percentage']):.2f}%",
            subtitle=f"{int(nat_focus['schools_with_facility']):,} schools covered",
            accent=coverage_tone(float(nat_focus["coverage_percentage"])),
        ),
        KpiItem(
            label="Highest-Deficit State",
            value=f"{int(top_deficit_state['schools_without_facility']):,}",
            subtitle=f"{top_deficit_state['state']} ({float(top_deficit_state['coverage_percentage']):.1f}% coverage)",
            accent="amber",
        ),
        KpiItem(
            label="Total Facility Deficits Across Indicators",
            value=f"{total_deficits:,}",
            subtitle=f"Summed across {len(nat_subset)} indicators; not unique schools",
            accent="slate",
        ),
    ])

    render_section_header(
        title=f"Coverage (%) vs. Absolute School Deficit — {focus_spec.label}",
        description=(
            "Bubble area reflects total schools in each state/UT. Upper-left states combine "
            "below-baseline coverage with above-median absolute school deficits."
        ),
    )
    fig_quad = make_quadrant_scatter_chart(quad_df, indicator_label=focus_spec.label)
    render_chart(fig_quad, key=f"gi_quad_{focus_key}")

    render_callout(
        title="Why Both Axes Matter",
        body=(
            "Percentages alone mask scale differences across states ranging from "
            f"{int(bundle.primary['total_schools'].min()):,} to "
            f"{int(bundle.primary['total_schools'].max()):,} schools. "
            "A smaller state may show lower coverage %, while a large state above it "
            "accounts for far more schools without the facility."
        ),
        tone="teal",
    )

    st.divider()

    # Bottom-N lowest coverage explorer (uses lowest_coverage_22.csv)
    render_section_header(
        title="Lowest-Coverage States Explorer",
        description="Inspect the five lowest-coverage states/UTs per indicator alongside absolute deficit counts.",
    )
    low_df = bundle.lowest_coverage_22.copy()
    if scope == "core_11":
        allowed = {s.key for s in specs}
        low_df = low_df[low_df["indicator"].isin(allowed)]

    view_mode = st.radio(
        "Filter Lowest-Coverage Table",
        options=["Focus Indicator Only", "All Indicators in Scope"],
        horizontal=True,
        key="gi_low_mode",
    )
    if view_mode == "Focus Indicator Only":
        low_display = low_df[low_df["indicator"] == focus_key].copy()
    else:
        low_display = low_df.copy()

    low_cols = [
        "label",
        "category",
        "state",
        "total_schools",
        "coverage_percentage",
        "schools_without_facility",
    ]
    render_styled_table(
        low_display[low_cols].sort_values(["label", "coverage_percentage"]),
        column_config=build_lowest_coverage_column_config(),
        height=min(460, 44 + len(low_display) * 35),
        key="gi_low_table",
    )

    st.divider()

    # All 36 state infrastructure profiles table
    render_section_header(
        title="State Infrastructure Profiles (All 36 States & UTs)",
        description=(
            "Descriptive summary averages sorted lowest to highest. "
            "Equal-weight state averages are not official education-quality scores."
        ),
    )

    if scope == "all_22":
        prof_df = bundle.state_profiles_22.copy()
        prof_df["weakest_indicator"] = prof_df["weakest_indicator"].apply(format_indicator_name)
        prof_cols = [
            "state",
            "total_schools",
            "average_coverage_all_22",
            "average_coverage_core_11",
            "average_coverage_availability_14",
            "average_coverage_functionality_6",
            "indicators_below_50",
            "indicators_below_75",
            "weakest_indicator",
            "weakest_coverage",
        ]
        dl_name = "state_profiles_22.csv"
    else:
        prof_df = bundle.legacy_state_profiles_11.merge(
            bundle.primary[["state", "total_schools"]], on="state", how="left"
        )
        prof_df["weakest_indicator"] = prof_df["weakest_indicator"].apply(format_indicator_name)
        prof_cols = [
            "state",
            "total_schools",
            "average_coverage",
            "indicators_below_50",
            "indicators_below_75",
            "weakest_indicator",
            "weakest_coverage",
        ]
        dl_name = "state_infrastructure_profiles_core_11.csv"

    render_styled_table(
        prof_df[prof_cols],
        column_config=build_profiles_column_config(),
        height=520,
        key="gi_profiles_table",
    )

    render_csv_download(
        prof_df[prof_cols],
        filename=dl_name,
        label="Download State Profiles CSV",
        key="gi_download",
    )
