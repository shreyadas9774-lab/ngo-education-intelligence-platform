"""State Comparison page — multi-state benchmark charts and heatmap matrix."""

from __future__ import annotations

import streamlit as st

from components.charts import (
    make_comparison_bar_chart,
    make_heatmap_chart,
    render_chart,
)
from components.layout import (
    render_callout,
    render_page_header,
    render_section_header,
)
from components.tables import (
    apply_coverage_styler,
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_comparison_matrix,
    filter_indicators,
    get_state_presets,
)
from src.data_loader import DatasetBundle
from src.indicators import CATEGORIES, INDICATORS_BY_KEY


def render(bundle: DatasetBundle) -> None:
    """Render the State Comparison page."""
    render_page_header(
        eyebrow="Cross-State Benchmarking",
        title="State Comparison",
        subtitle=(
            "Compare reported infrastructure coverage across states and union territories "
            "against the school-weighted national benchmark."
        ),
    )

    all_states = sorted(bundle.primary["state"].unique().tolist())
    presets = get_state_presets(bundle)
    preset_options = list(presets.keys()) + ["Custom"]

    c1, c2 = st.columns([1.2, 1.0])
    with c1:
        preset_choice = st.selectbox(
            "Quick State Preset",
            options=preset_options,
            index=preset_options.index("Benchmark Trio"),
            key="sc_preset",
        )
    with c2:
        scope_choice = st.radio(
            "Indicator Scope",
            options=["All 22 Official", "Core 11 Baseline"],
            horizontal=True,
            key="sc_scope",
        )

    default_states = presets.get(preset_choice, presets["Benchmark Trio"])
    if preset_choice == "Custom":
        selected_states = st.multiselect(
            "Select States / UTs to Compare",
            options=all_states,
            default=default_states,
            key="sc_custom_states",
        )
    else:
        selected_states = st.multiselect(
            "Selected States / UTs (switch preset to Custom to build your own)",
            options=all_states,
            default=default_states,
            key=f"sc_states_{preset_choice}",
        )

    if not selected_states:
        render_callout(
            "Select at least one state or union territory to display comparison charts and tables.",
            tone="amber",
        )
        return

    scope = "all_22" if scope_choice == "All 22 Official" else "core_11"
    f1, f2 = st.columns([1.2, 1.4])
    with f1:
        selected_cats = st.multiselect(
            "Category Filter",
            options=list(CATEGORIES),
            default=list(CATEGORIES),
            key="sc_categories",
        )
    active_cats = selected_cats if selected_cats else list(CATEGORIES)
    avail_specs = filter_indicators(scope=scope, categories=active_cats)
    if not avail_specs:
        render_callout("No indicators match the active filters.", tone="amber")
        return

    with f2:
        indicator_keys = [spec.key for spec in avail_specs]
        focus_key = st.selectbox(
            "Focus Indicator for Ranked Chart",
            options=indicator_keys,
            format_func=lambda k: INDICATORS_BY_KEY[k].label,
            key="sc_focus_indicator",
        )

    focus_spec = INDICATORS_BY_KEY[focus_key]
    nat_row = bundle.national_22[bundle.national_22["key"] == focus_key].iloc[0]
    nat_weighted = float(nat_row["coverage_percentage"])

    # Ranked bar chart with weighted national baseline
    comp_df = bundle.primary[bundle.primary["state"].isin(selected_states)][
        ["state", "total_schools", focus_spec.key, focus_spec.pct_column]
    ].copy()
    comp_df["schools_without_facility"] = comp_df["total_schools"] - comp_df[focus_spec.key]
    comp_df = comp_df.rename(
        columns={
            focus_spec.key: "schools_with_facility",
            focus_spec.pct_column: "coverage_percentage",
        }
    )

    render_section_header(
        title=f"{focus_spec.label} — Ranked Coverage Comparison",
        description=(
            f"Dashed line marks the school-weighted national benchmark ({nat_weighted:.2f}%). "
            "Hover bars for total schools and absolute deficit counts."
        ),
    )
    fig_bar = make_comparison_bar_chart(
        comp_df,
        x_col="state",
        y_col="coverage_percentage",
        baseline_value=nat_weighted,
        baseline_label=f"Weighted National: {nat_weighted:.2f}%",
        height=400,
        hover_extra_cols=["total_schools", "schools_with_facility", "schools_without_facility"],
    )
    render_chart(fig_bar, key=f"sc_bar_{focus_key}")

    # State × Indicator Heatmap Matrix
    matrix_df = build_comparison_matrix(
        bundle,
        states=selected_states,
        scope=scope,
        categories=active_cats,
    )
    render_section_header(
        title="State × Indicator Coverage Heatmap (%)",
        description="Dark muted red indicates <50% coverage; warm amber 50–74.9%; steel slate 75–84.9%; muted teal ≥85%.",
    )
    fig_heat = make_heatmap_chart(matrix_df)
    render_chart(fig_heat, key=f"sc_heatmap_{scope}")

    # Formatted comparison table with conditional styling
    render_section_header(
        title="Comparison Data Table (%)",
        description="Values show reported facility coverage (%). Weighted national benchmark appended for reference.",
    )
    table_df = matrix_df.copy()
    nat_ref = {
        spec.label: float(
            bundle.national_22.loc[bundle.national_22["key"] == spec.key, "coverage_percentage"].iloc[0]
        )
        for spec in avail_specs
    }
    table_df.loc["India (Weighted National)"] = [nat_ref[col] for col in table_df.columns]
    table_df = table_df.reset_index()

    cov_cols = list(matrix_df.columns)
    styler = apply_coverage_styler(table_df, coverage_cols=cov_cols)
    styler = styler.format({col: "{:.2f}%" for col in cov_cols})
    render_styled_table(
        styler,
        height=min(480, 44 + len(table_df) * 35),
        key="sc_table",
    )

    render_csv_download(
        table_df,
        filename=f"state_comparison_{scope}.csv",
        label="Download Comparison Table CSV",
        key="sc_download",
    )
