"""Reusable styled table renderers, column configs, and CSV export helpers."""

from __future__ import annotations

from typing import Dict, Optional, Sequence

import pandas as pd
import streamlit as st


def render_styled_table(
    df: pd.DataFrame,
    column_config: Optional[Dict[str, object]] = None,
    height: Optional[int] = None,
    hide_index: bool = True,
    key: Optional[str] = None,
) -> None:
    """Render a dataframe using non-deprecated stretch sizing and institutional config."""
    kwargs = dict(
        width="stretch",
        hide_index=hide_index,
    )
    if column_config is not None:
        kwargs["column_config"] = column_config
    if height is not None:
        kwargs["height"] = height
    if key is not None:
        kwargs["key"] = key
    st.dataframe(df, **kwargs)


def apply_coverage_styler(
    df: pd.DataFrame,
    coverage_cols: Sequence[str] = (),
    delta_cols: Sequence[str] = (),
):
    """Apply restrained dark-theme conditional tints to coverage and delta columns."""

    def _cov_style(val):
        if pd.isna(val):
            return ""
        v = float(val)
        if v < 50.0:
            return "background-color: rgba(196, 92, 92, 0.22); color: #F0B4B4;"
        if v < 75.0:
            return "background-color: rgba(201, 147, 59, 0.18); color: #EED09A;"
        if v >= 85.0:
            return "background-color: rgba(43, 158, 150, 0.16); color: #9EDDD8;"
        return ""

    def _delta_style(val):
        if pd.isna(val):
            return ""
        v = float(val)
        if v <= -15.0:
            return "color: #DD7E7E; font-weight: 600;"
        if v < 0.0:
            return "color: #DFB062;"
        if v > 0.0:
            return "color: #54BFB7;"
        return "color: #9BAABA;"

    styler = df.style
    valid_cov = [c for c in coverage_cols if c in df.columns]
    valid_delta = [c for c in delta_cols if c in df.columns]
    if valid_cov:
        styler = styler.map(_cov_style, subset=valid_cov)
    if valid_delta:
        styler = styler.map(_delta_style, subset=valid_delta)
    return styler


def render_csv_download(
    df: pd.DataFrame,
    filename: str,
    label: str = "Download CSV",
    key: Optional[str] = None,
) -> None:
    """Render a consistent CSV download button."""
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def build_national_column_config() -> Dict[str, object]:
    """Column config for National Overview summary table."""
    return {
        "label": st.column_config.TextColumn("Indicator", width="large"),
        "category": st.column_config.TextColumn("Category", width="medium"),
        "subcategory": st.column_config.TextColumn("Subcategory", width="medium"),
        "metric_type_label": st.column_config.TextColumn("Type", width="medium"),
        "schools_with_facility": st.column_config.NumberColumn(
            "Schools With Facility", format="localized"
        ),
        "schools_without_facility": st.column_config.NumberColumn(
            "Schools Without Facility", format="localized"
        ),
        "coverage_percentage": st.column_config.ProgressColumn(
            "Coverage (%)", format="%.2f%%", min_value=0.0, max_value=100.0
        ),
    }


def build_state_detail_column_config() -> Dict[str, object]:
    """Column config for State Explorer facility table."""
    return {
        "label": st.column_config.TextColumn("Indicator", width="large"),
        "category": st.column_config.TextColumn("Category", width="medium"),
        "subcategory": st.column_config.TextColumn("Subcategory", width="medium"),
        "metric_type_label": st.column_config.TextColumn("Type", width="medium"),
        "state_coverage": st.column_config.ProgressColumn(
            "State Coverage", format="%.2f%%", min_value=0.0, max_value=100.0
        ),
        "national_weighted_coverage": st.column_config.NumberColumn(
            "Weighted National", format="%.2f%%"
        ),
        "delta_vs_national_pp": st.column_config.NumberColumn(
            "Delta (pp)", format="%+.2f"
        ),
        "schools_missing": st.column_config.NumberColumn(
            "Schools Missing", format="localized"
        ),
        "schools_with_facility": st.column_config.NumberColumn(
            "Schools With Facility", format="localized"
        ),
    }


def build_profiles_column_config() -> Dict[str, object]:
    """Column config for 36-state infrastructure profiles table."""
    return {
        "state": st.column_config.TextColumn("State / UT", width="medium"),
        "total_schools": st.column_config.NumberColumn("Total Schools", format="localized"),
        "average_coverage_all_22": st.column_config.ProgressColumn(
            "Avg All 22 (%)", format="%.2f%%", min_value=0.0, max_value=100.0
        ),
        "average_coverage_core_11": st.column_config.NumberColumn(
            "Avg Core 11 (%)", format="%.2f%%"
        ),
        "average_coverage_availability_14": st.column_config.NumberColumn(
            "Avg Avail. 14 (%)", format="%.2f%%"
        ),
        "average_coverage_functionality_6": st.column_config.NumberColumn(
            "Avg Func. 6 (%)", format="%.2f%%"
        ),
        "average_coverage": st.column_config.ProgressColumn(
            "Avg Coverage (%)", format="%.2f%%", min_value=0.0, max_value=100.0
        ),
        "indicators_below_50": st.column_config.NumberColumn("Below 50%", format="localized"),
        "indicators_below_75": st.column_config.NumberColumn("Below 75%", format="localized"),
        "weakest_indicator": st.column_config.TextColumn("Lowest Indicator", width="medium"),
        "weakest_coverage": st.column_config.NumberColumn("Lowest (%)", format="%.2f%%"),
    }


def build_lowest_coverage_column_config() -> Dict[str, object]:
    """Column config for bottom-N lowest coverage table."""
    return {
        "label": st.column_config.TextColumn("Indicator", width="medium"),
        "category": st.column_config.TextColumn("Category", width="medium"),
        "state": st.column_config.TextColumn("State / UT", width="medium"),
        "total_schools": st.column_config.NumberColumn("Total Schools", format="localized"),
        "coverage_percentage": st.column_config.ProgressColumn(
            "Coverage (%)", format="%.2f%%", min_value=0.0, max_value=100.0
        ),
        "schools_without_facility": st.column_config.NumberColumn(
            "Schools Missing", format="localized"
        ),
    }


def build_paired_audit_column_config() -> Dict[str, object]:
    """Column config for state-level Functionality / Enhanced Accessibility Audit table."""
    return {
        "state": st.column_config.TextColumn("State / UT", width="medium"),
        "total_schools": st.column_config.NumberColumn("Total Schools", format="localized"),
        "label": st.column_config.TextColumn("Paired Indicator", width="medium"),
        "pair_kind": st.column_config.TextColumn("Gap Classification", width="medium"),
        "gap_label": st.column_config.TextColumn("Affected Metric", width="medium"),
        "schools_available": st.column_config.NumberColumn("Available", format="localized"),
        "schools_functional": st.column_config.NumberColumn("Meeting Spec", format="localized"),
        "non_functional_schools": st.column_config.NumberColumn("Gap (Schools)", format="localized"),
        "availability_pct": st.column_config.NumberColumn("Availability (%)", format="%.2f%%"),
        "functionality_pct": st.column_config.NumberColumn("Meeting Spec (%)", format="%.2f%%"),
        "gap_pct_points": st.column_config.NumberColumn("Gap (pp)", format="%.2f"),
        "functional_share_of_available_pct": st.column_config.ProgressColumn(
            "Share of Available", format="%.1f%%", min_value=0.0, max_value=100.0
        ),
    }
