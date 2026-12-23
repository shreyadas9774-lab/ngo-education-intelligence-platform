"""Functionality Audit page — separates functionality gaps from enhanced accessibility specs."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import (
    make_gap_count_bar_chart,
    make_horizontal_bar_chart,
    make_paired_gap_chart,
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
    build_paired_audit_column_config,
    render_csv_download,
    render_styled_table,
)
from src.analytics import (
    build_national_paired_audit,
    build_state_paired_audit,
)
from src.data_loader import DatasetBundle


def render(bundle: DatasetBundle) -> None:
    """Render the Functionality Audit page."""
    render_page_header(
        eyebrow="Availability vs. Quality & Specification",
        title="Functionality Audit",
        subtitle=(
            "Audit hidden gaps between reported facility availability and usable functionality "
            "across India's schools, keeping enhanced accessibility specifications strictly separate."
        ),
    )

    paired_nat = build_national_paired_audit(bundle)
    true_func_nat = paired_nat[paired_nat["pair_kind"] == "Functionality Gap"].copy()
    ramp_spec_nat = paired_nat[paired_nat["pair_kind"] == "Enhanced Accessibility Gap"].iloc[0]

    rwh_row = bundle.national_22[
        bundle.national_22["key"] == "functional_rainwater_harvesting"
    ].iloc[0]

    total_true_non_func = int(true_func_nat["gap_schools"].sum())
    largest_func_row = true_func_nat.sort_values("gap_schools", ascending=False).iloc[0]

    render_kpi_row([
        KpiItem(
            label="True Functionality Pairs",
            value=f"{len(true_func_nat)}",
            subtitle="Availability vs. functional facility pairs",
            accent="teal",
        ),
        KpiItem(
            label="Total Facility Deficits (Func. Gaps)",
            value=f"{total_true_non_func:,}",
            subtitle="Summed across 5 functionality pairs; not unique schools",
            accent="red",
            value_tone="red",
        ),
        KpiItem(
            label="Largest Functionality Gap",
            value=f"{int(largest_func_row['gap_schools']):,}",
            subtitle=f"{largest_func_row['availability_label']} ({float(largest_func_row['gap_pct_points']):.2f} pp)",
            accent="red",
        ),
        KpiItem(
            label="Enhanced Accessibility Gap",
            value=f"{int(ramp_spec_nat['gap_schools']):,}",
            subtitle=f"Ramps without handrails ({float(ramp_spec_nat['gap_pct_points']):.2f} pp)",
            accent="amber",
            value_tone="amber",
        ),
    ])

    render_callout(
        title="Classification Distinction",
        body=(
            "UDISE+ 2024–25 supports three distinct reporting patterns here: "
            "(1) five true availability-versus-functionality pairs; "
            "(2) ramp_with_handrails, which is an enhanced accessibility specification paired "
            "with ramp availability (NOT a non-functional ramp count); and "
            "(3) functional_rainwater_harvesting, reported only in functional form with no "
            "paired raw availability column."
        ),
        tone="teal",
    )

    # 1. Five true availability / functionality pairs
    render_section_header(
        title="Five True Availability vs. Functionality Pairs (National)",
        description=(
            "Compares schools reporting facility availability against schools reporting "
            "functional status (pedagogical functionality for computers)."
        ),
    )
    col_left, col_right = st.columns([1.25, 1.0])
    with col_left:
        render_chart(
            make_paired_gap_chart(
                true_func_nat,
                title="Availability vs. Functional Coverage (%)",
                height=360,
            ),
            key="fa_true_paired_pct",
        )
    with col_right:
        render_chart(
            make_gap_count_bar_chart(
                true_func_nat,
                title="Non-Functional / Non-Pedagogical Counts",
                height=360,
            ),
            key="fa_true_gap_counts",
        )

    st.divider()

    # 2. Separate Enhanced Accessibility Specification: Ramp vs. Ramp with Handrails
    render_section_header(
        title="Enhanced Accessibility Specification: Ramp vs. Ramp with Handrails",
        description=(
            "Evaluated separately from functionality gaps. Schools with ramps lacking handrails "
            "represent an enhanced accessibility gap, not non-functional ramps."
        ),
    )
    render_kpi_row([
        KpiItem(
            label="Ramps Available",
            value=f"{int(ramp_spec_nat['schools_available']):,}",
            subtitle=f"{float(ramp_spec_nat['availability_pct']):.2f}% of all schools",
            accent="slate",
        ),
        KpiItem(
            label="Ramps with Handrails",
            value=f"{int(ramp_spec_nat['schools_meeting_spec']):,}",
            subtitle=f"{float(ramp_spec_nat['share_of_available_pct']):.1f}% of schools with ramps",
            accent="teal",
        ),
        KpiItem(
            label="Ramps Without Handrails",
            value=f"{int(ramp_spec_nat['gap_schools']):,}",
            subtitle=f"Enhanced accessibility gap ({float(ramp_spec_nat['gap_pct_points']):.2f} pp)",
            accent="amber",
            value_tone="amber",
        ),
    ])
    ramp_df = paired_nat[paired_nat["paired_key"] == "ramp_with_handrails"]
    render_chart(
        make_paired_gap_chart(
            ramp_df,
            title="Ramp Availability vs. Handrail-Equipped Ramps (%)",
            height=240,
        ),
        key="fa_ramp_paired",
    )

    st.divider()

    # 3. Standalone Functional Indicator: Functional Rainwater Harvesting
    render_section_header(
        title="Standalone Functional Indicator: Rainwater Harvesting",
        description=(
            "The official UDISE+ CSV reports functional_rainwater_harvesting without a "
            "separate raw availability column, so no availability-to-functionality gap can be computed."
        ),
    )
    rwh_c1, rwh_c2 = st.columns([1.0, 1.45])
    with rwh_c1:
        rwh_pct = float(rwh_row["coverage_percentage"])
        render_kpi_row([
            KpiItem(
                label="Functional Rainwater Harvesting",
                value=f"{rwh_pct:.2f}%",
                subtitle=f"{int(rwh_row['schools_with_facility']):,} schools reporting functional systems",
                accent=coverage_tone(rwh_pct),
            ),
            KpiItem(
                label="Without Reported System",
                value=f"{int(rwh_row['schools_without_facility']):,}",
                subtitle="No separate raw availability column in source",
                accent="slate",
            ),
        ], columns=1)
    with rwh_c2:
        rwh_states = bundle.primary[["state", "functional_rainwater_harvesting_pct"]].copy()
        bottom_top = pd.concat([
            rwh_states.sort_values("functional_rainwater_harvesting_pct").head(5),
            rwh_states.sort_values("functional_rainwater_harvesting_pct", ascending=False).head(5),
        ]).drop_duplicates()
        render_chart(
            make_horizontal_bar_chart(
                bottom_top,
                y_col="state",
                x_col="functional_rainwater_harvesting_pct",
                mode="coverage",
                title="Highest & Lowest 5 States — Functional Rainwater Harvesting (%)",
                height=310,
            ),
            key="fa_rwh_chart",
        )

    st.divider()

    # 4. State-level paired gap explorer
    render_section_header(
        title="State-Level Gap Breakdown",
        description="Inspect state-by-state gaps for any of the five functionality pairs or the ramp handrail specification.",
    )
    pair_options = paired_nat["availability_key"].tolist()
    pair_labels = {
        row["availability_key"]: (
            f"{row['availability_label']} → {row['paired_label']} [{row['pair_kind']}]"
        )
        for _, row in paired_nat.iterrows()
    }
    selected_avail = st.selectbox(
        "Select Paired Indicator",
        options=pair_options,
        format_func=lambda k: pair_labels[k],
        key="fa_state_pair",
    )

    state_audit = build_state_paired_audit(bundle, availability_key=selected_avail)
    display_cols = [
        "state",
        "total_schools",
        "label",
        "pair_kind",
        "gap_label",
        "schools_available",
        "schools_functional",
        "non_functional_schools",
        "availability_pct",
        "functionality_pct",
        "gap_pct_points",
        "functional_share_of_available_pct",
    ]
    render_styled_table(
        state_audit[display_cols],
        column_config=build_paired_audit_column_config(),
        height=460,
        key="fa_state_table",
    )

    render_csv_download(
        state_audit[display_cols],
        filename=f"paired_audit_{selected_avail}.csv",
        label="Download State Audit CSV",
        key="fa_download",
    )
