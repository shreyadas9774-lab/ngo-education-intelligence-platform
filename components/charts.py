"""Reusable institutional Plotly chart builders.

All builders expect pre-computed DataFrames (e.g. from ``src.analytics``) and
perform zero independent analytical aggregation.
"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.layout import PALETTE, coverage_color

PLOTLY_CONFIG = {
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d", "toggleSpikelines"],
}

# Restrained sequential heatmap scale (muted red -> muted amber -> slate -> muted teal)
HEATMAP_COLORSCALE = [
    [0.0, "#6E2E2E"],
    [0.35, "#8E4B3B"],
    [0.55, "#8E6B35"],
    [0.75, "#3C5C77"],
    [1.0, "#2B9E96"],
]


def apply_institutional_layout(
    fig: go.Figure,
    height: int = 420,
    title: Optional[str] = None,
    xaxis_title: Optional[str] = None,
    yaxis_title: Optional[str] = None,
    show_legend: bool = False,
    margin: Optional[dict] = None,
) -> go.Figure:
    """Apply consistent flat slate-navy institutional styling to a Plotly figure."""
    layout_kwargs = dict(
        template="plotly_dark",
        paper_bgcolor=PALETTE["surface"],
        plot_bgcolor=PALETTE["surface"],
        font=dict(
            family="Inter, -apple-system, Segoe UI, sans-serif",
            color=PALETTE["text_secondary"],
            size=12,
        ),
        height=height,
        margin=margin or dict(l=16, r=28, t=42 if title else 24, b=36),
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor=PALETTE["elevated"],
            bordercolor=PALETTE["border_strong"],
            font=dict(
                family="Inter, -apple-system, Segoe UI, sans-serif",
                color=PALETTE["text_primary"],
                size=12,
            ),
        ),
        xaxis=dict(
            title=dict(text=xaxis_title or "", font=dict(size=11, color=PALETTE["text_muted"])),
            gridcolor=PALETTE["grid"],
            zerolinecolor=PALETTE["border_strong"],
            linecolor=PALETTE["border"],
            tickfont=dict(size=11, color=PALETTE["text_secondary"]),
            automargin=True,
        ),
        yaxis=dict(
            title=dict(text=yaxis_title or "", font=dict(size=11, color=PALETTE["text_muted"])),
            gridcolor=PALETTE["grid"],
            zerolinecolor=PALETTE["border_strong"],
            linecolor=PALETTE["border"],
            tickfont=dict(size=11, color=PALETTE["text_secondary"]),
            automargin=True,
        ),
    )
    if title:
        layout_kwargs["title"] = dict(
            text=title,
            x=0.01,
            y=0.97,
            font=dict(size=13, color=PALETTE["text_primary"]),
        )
    if show_legend:
        layout_kwargs["legend"] = dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(size=11, color=PALETTE["text_secondary"]),
            bgcolor="rgba(0,0,0,0)",
        )
    fig.update_layout(**layout_kwargs)
    return fig


def render_chart(fig: go.Figure, key: Optional[str] = None) -> None:
    """Render a Plotly figure using Streamlit's non-deprecated stretch width API."""
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG, key=key)


def make_horizontal_bar_chart(
    df: pd.DataFrame,
    y_col: str,
    x_col: str,
    mode: str = "coverage",  # "coverage" | "deficit"
    title: Optional[str] = None,
    xaxis_title: Optional[str] = None,
    height: Optional[int] = None,
    hover_extra_cols: Optional[list] = None,
    baseline_value: Optional[float] = None,
    baseline_label: Optional[str] = None,
) -> go.Figure:
    """Build a horizontal bar chart with semantic colors and rich hover details."""
    plot_df = df.sort_values(x_col, ascending=(mode == "coverage")).copy()
    if mode == "coverage":
        colors = [coverage_color(float(v)) for v in plot_df[x_col]]
        text_vals = [f"{float(v):.1f}%" for v in plot_df[x_col]]
    else:
        max_val = float(plot_df[x_col].max()) if len(plot_df) else 1.0
        colors = [
            PALETTE["red"] if (max_val > 0 and float(v) / max_val >= 0.65)
            else (PALETTE["amber"] if (max_val > 0 and float(v) / max_val >= 0.30) else PALETTE["slate"])
            for v in plot_df[x_col]
        ]
        text_vals = [f"{int(round(float(v))):,}" for v in plot_df[x_col]]

    customdata = plot_df[hover_extra_cols].to_numpy() if hover_extra_cols else None
    if mode == "coverage" and hover_extra_cols and len(hover_extra_cols) >= 3:
        hovertemplate = (
            "<b>%{y}</b><br>"
            "Coverage: %{x:.2f}%<br>"
            "With facility: %{customdata[0]:,}<br>"
            "Without facility: %{customdata[1]:,}<br>"
            "Type: %{customdata[2]}<extra></extra>"
        )
    elif mode == "deficit" and hover_extra_cols and len(hover_extra_cols) >= 3:
        hovertemplate = (
            "<b>%{y}</b><br>"
            "Schools without facility: %{x:,}<br>"
            "With facility: %{customdata[0]:,}<br>"
            "Coverage: %{customdata[1]:.2f}%<br>"
            "Type: %{customdata[2]}<extra></extra>"
        )
    elif mode == "coverage":
        hovertemplate = "<b>%{y}</b><br>Coverage: %{x:.2f}%<extra></extra>"
    else:
        hovertemplate = "<b>%{y}</b><br>Schools without facility: %{x:,}<extra></extra>"

    fig = go.Figure(
        go.Bar(
            x=plot_df[x_col],
            y=plot_df[y_col],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=text_vals,
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_primary"]),
            cliponaxis=False,
            customdata=customdata,
            hovertemplate=hovertemplate,
        )
    )

    if baseline_value is not None:
        fig.add_vline(
            x=baseline_value,
            line_dash="dash",
            line_width=1.4,
            line_color=PALETTE["text_secondary"],
            annotation_text=baseline_label or f"Baseline: {baseline_value:.1f}%",
            annotation_position="top",
            annotation_font=dict(size=10, color=PALETTE["text_secondary"]),
        )

    computed_height = height or max(320, len(plot_df) * 28 + 80)
    apply_institutional_layout(
        fig,
        height=computed_height,
        title=title,
        xaxis_title=xaxis_title or ("Coverage (%)" if mode == "coverage" else "Schools Without Facility"),
        show_legend=False,
        margin=dict(l=16, r=72, t=46 if title else 24, b=40),
    )
    fig.update_yaxes(showgrid=False)
    if mode == "coverage":
        fig.update_xaxes(range=[0, 113], dtick=20)
    else:
        fig.update_xaxes(tickformat=",")
    return fig


def make_comparison_bar_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    baseline_value: Optional[float] = None,
    baseline_label: Optional[str] = None,
    title: Optional[str] = None,
    yaxis_title: str = "Coverage (%)",
    height: int = 400,
    hover_extra_cols: Optional[list] = None,
) -> go.Figure:
    """Build a vertical ranked comparison bar chart with optional national baseline line."""
    plot_df = df.sort_values(y_col, ascending=False).copy()
    colors = [coverage_color(float(v)) for v in plot_df[y_col]]
    customdata = plot_df[hover_extra_cols].to_numpy() if hover_extra_cols else None

    if hover_extra_cols and len(hover_extra_cols) >= 3:
        hovertemplate = (
            "<b>%{x}</b><br>"
            "Coverage: %{y:.2f}%<br>"
            "Total schools: %{customdata[0]:,}<br>"
            "With facility: %{customdata[1]:,}<br>"
            "Without facility: %{customdata[2]:,}<extra></extra>"
        )
    else:
        hovertemplate = "<b>%{x}</b><br>Coverage: %{y:.2f}%<extra></extra>"

    fig = go.Figure(
        go.Bar(
            x=plot_df[x_col],
            y=plot_df[y_col],
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{float(v):.1f}%" for v in plot_df[y_col]],
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_primary"]),
            cliponaxis=False,
            customdata=customdata,
            hovertemplate=hovertemplate,
        )
    )

    if baseline_value is not None:
        fig.add_hline(
            y=baseline_value,
            line_dash="dash",
            line_width=1.5,
            line_color=PALETTE["text_primary"],
        )
        fig.add_annotation(
            x=1.0,
            xref="paper",
            y=baseline_value,
            yref="y",
            text=baseline_label or f"Weighted National: {baseline_value:.2f}%",
            showarrow=False,
            xanchor="right",
            yanchor="bottom",
            yshift=5,
            bgcolor="rgba(18, 26, 38, 0.92)",
            bordercolor=PALETTE["border_strong"],
            borderwidth=0.7,
            borderpad=3,
            font=dict(size=10, color=PALETTE["text_primary"]),
        )

    apply_institutional_layout(
        fig,
        height=height,
        title=title,
        yaxis_title=yaxis_title,
        margin=dict(l=16, r=28, t=46 if title else 28, b=44),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(range=[0, 112], dtick=20)
    return fig


def make_diverging_delta_chart(
    df: pd.DataFrame,
    y_col: str,
    delta_col: str,
    title: Optional[str] = None,
    height: Optional[int] = None,
) -> go.Figure:
    """Plot percentage-point difference vs. school-weighted national benchmark."""
    plot_df = df.sort_values(delta_col, ascending=True).copy()
    colors = [
        PALETTE["teal"] if float(v) >= 0
        else (PALETTE["amber"] if float(v) >= -15 else PALETTE["red"])
        for v in plot_df[delta_col]
    ]
    customdata = plot_df[["state_coverage", "national_weighted_coverage", "schools_missing"]].to_numpy()

    fig = go.Figure(
        go.Bar(
            x=plot_df[delta_col],
            y=plot_df[y_col],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{float(v):+.1f}" for v in plot_df[delta_col]],
            textposition="outside",
            textfont=dict(size=10, color=PALETTE["text_secondary"]),
            cliponaxis=False,
            customdata=customdata,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "State vs. National: %{x:+.2f} pp<br>"
                "State coverage: %{customdata[0]:.2f}%<br>"
                "Weighted national: %{customdata[1]:.2f}%<br>"
                "Schools missing: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )
    fig.add_vline(x=0, line_width=1.2, line_color=PALETTE["border_strong"])

    max_abs = max(abs(float(plot_df[delta_col].min())), abs(float(plot_df[delta_col].max())), 5.0)
    pad = max_abs * 0.22
    computed_height = height or max(340, len(plot_df) * 26 + 80)
    apply_institutional_layout(
        fig,
        height=computed_height,
        title=title,
        xaxis_title="Difference vs. School-Weighted National Baseline (pp)",
        margin=dict(l=16, r=42, t=42 if title else 24, b=38),
    )
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(range=[-(max_abs + pad), max_abs + pad])
    return fig


def make_heatmap_chart(
    matrix_df: pd.DataFrame,
    title: Optional[str] = None,
    height: Optional[int] = None,
) -> go.Figure:
    """Build a restrained State x Indicator coverage (%) heatmap matrix."""
    z_vals = matrix_df.to_numpy(dtype=float)
    text_vals = np.vectorize(lambda v: f"{v:.1f}")(z_vals)
    show_text = matrix_df.shape[0] * matrix_df.shape[1] <= 180

    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=list(matrix_df.columns),
            y=list(matrix_df.index),
            colorscale=HEATMAP_COLORSCALE,
            zmin=0,
            zmax=100,
            text=text_vals if show_text else None,
            texttemplate="%{text}" if show_text else None,
            textfont=dict(size=10, color=PALETTE["text_primary"]),
            xgap=2,
            ygap=2,
            colorbar=dict(
                title=dict(text="Coverage %", font=dict(size=11, color=PALETTE["text_secondary"])),
                ticksuffix="%",
                tickfont=dict(size=10, color=PALETTE["text_secondary"]),
                thickness=12,
                len=0.85,
            ),
            hovertemplate="<b>%{y}</b><br>%{x}: %{z:.2f}%<extra></extra>",
        )
    )
    computed_height = height or max(320, matrix_df.shape[0] * 40 + 150)
    apply_institutional_layout(
        fig,
        height=computed_height,
        title=title,
        margin=dict(l=16, r=24, t=44 if title else 24, b=104),
    )
    fig.update_xaxes(tickangle=-32, showgrid=False)
    fig.update_yaxes(showgrid=False, autorange="reversed")
    return fig


def make_quadrant_scatter_chart(
    df: pd.DataFrame,
    indicator_label: str,
    title: Optional[str] = None,
    height: int = 510,
) -> go.Figure:
    """Build Coverage (%) vs. Absolute School Deficit scatter plot with selective outlier labels."""
    nat_pct = float(df["national_weighted_coverage"].iloc[0])
    median_deficit = float(df["median_deficit"].iloc[0])

    quadrant_colors = {
        "Low Coverage · High Deficit": PALETTE["red"],
        "Low Coverage · Smaller Scale": PALETTE["amber"],
        "Above Baseline · High Scale Deficit": PALETTE["slate"],
        "Above Baseline · Lower Deficit": PALETTE["teal"],
    }

    # Area-proportional sizing via sqrt so large states do not overwhelm smaller points
    max_schools = float(df["total_schools"].max()) if len(df) else 1.0
    max_deficit = float(df["schools_without_facility"].max()) if len(df) else 1.0
    x_min = max(0.0, float(df["coverage_percentage"].min()) - 6.0)
    x_max = 104.0
    y_max = max_deficit * 1.14 if max_deficit > 0 else 10.0

    fig = go.Figure()
    for quad_name, color in quadrant_colors.items():
        sub = df[df["quadrant"] == quad_name]
        if sub.empty:
            continue
        sizes = np.clip(np.sqrt(sub["total_schools"] / max_schools) * 30 + 7, 7, 37)
        customdata = sub[
            ["state", "total_schools", "schools_with_facility", "schools_without_facility"]
        ].to_numpy()
        fig.add_trace(
            go.Scatter(
                x=sub["coverage_percentage"],
                y=sub["schools_without_facility"],
                mode="markers",
                name=quad_name,
                marker=dict(
                    size=sizes,
                    color=color,
                    opacity=0.82,
                    line=dict(width=1.1, color=PALETTE["canvas"]),
                ),
                customdata=customdata,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    f"{indicator_label}: %{{x:.2f}}%<br>"
                    "Total schools: %{customdata[1]:,}<br>"
                    "With facility: %{customdata[2]:,}<br>"
                    "Without facility: %{customdata[3]:,}"
                    "<extra>" + quad_name + "</extra>"
                ),
            )
        )

    # Select up to 5 meaningful outliers: top 3 by deficit + lowest 2 by coverage (deduplicated)
    candidates = pd.concat([
        df.sort_values("schools_without_facility", ascending=False).head(3),
        df.sort_values("coverage_percentage", ascending=True).head(2),
    ]).drop_duplicates(subset=["state"]).reset_index(drop=True)

    # Place annotations selectively with proximity filtering and alternating offsets to avoid overlap
    offset_presets = [
        (-58, -8),
        (0, -30),
        (52, 16),
        (16, -34),
        (-44, 18),
    ]
    placed_norm = []
    for idx, row in candidates.iterrows():
        nx = (float(row["coverage_percentage"]) - x_min) / max(x_max - x_min, 1.0)
        ny = float(row["schools_without_facility"]) / max(y_max, 1.0)
        if any(((nx - px) ** 2 + (ny - py) ** 2) ** 0.5 < 0.09 for px, py in placed_norm):
            continue
        placed_norm.append((nx, ny))

        base_ax, base_ay = offset_presets[idx % len(offset_presets)]
        # Keep edge labels inside the plot frame and clear of neighboring clusters
        if nx > 0.84 and base_ax > 0:
            base_ax = -abs(base_ax)
        elif nx < 0.14:
            base_ax = 18
            base_ay = -34 if ny < 0.5 else 24
        if ny > 0.88 and base_ay < 0:
            base_ay = 0

        short_label = (
            str(row["state"])
            .replace("Andaman and Nicobar Islands", "A&N Islands")
            .replace("Dadra and Nagar Haveli and Daman and Diu", "DNH & DD")
        )
        fig.add_annotation(
            x=float(row["coverage_percentage"]),
            y=float(row["schools_without_facility"]),
            text=short_label,
            showarrow=True,
            arrowhead=0,
            arrowwidth=0.9,
            arrowcolor=PALETTE["text_muted"],
            ax=base_ax,
            ay=base_ay,
            bgcolor="rgba(18, 26, 38, 0.92)",
            bordercolor=PALETTE["border_strong"],
            borderwidth=0.7,
            borderpad=2.5,
            font=dict(size=10, color=PALETTE["text_primary"]),
        )

    fig.add_vline(
        x=nat_pct,
        line_dash="dash",
        line_width=1.2,
        line_color=PALETTE["text_secondary"],
    )
    fig.add_annotation(
        x=nat_pct,
        xref="x",
        y=0.97,
        yref="paper",
        text=f"Weighted National: {nat_pct:.1f}%",
        showarrow=False,
        xanchor="left" if nat_pct < 75 else "right",
        xshift=6 if nat_pct < 75 else -6,
        yanchor="top",
        bgcolor="rgba(18, 26, 38, 0.92)",
        bordercolor=PALETTE["border_strong"],
        borderwidth=0.7,
        borderpad=2.5,
        font=dict(size=10, color=PALETTE["text_secondary"]),
    )
    fig.add_hline(
        y=median_deficit,
        line_dash="dot",
        line_width=1.1,
        line_color=PALETTE["text_muted"],
    )
    fig.add_annotation(
        x=1.0,
        xref="paper",
        y=median_deficit,
        yref="y",
        text=f"Median Deficit: {int(round(median_deficit)):,}",
        showarrow=False,
        xanchor="right",
        yanchor="bottom",
        yshift=5,
        bgcolor="rgba(18, 26, 38, 0.92)",
        bordercolor=PALETTE["border_strong"],
        borderwidth=0.7,
        borderpad=2.5,
        font=dict(size=10, color=PALETTE["text_muted"]),
    )

    apply_institutional_layout(
        fig,
        height=height,
        title=title,
        xaxis_title=f"{indicator_label} Coverage (%)",
        yaxis_title="Schools Without Facility",
        show_legend=True,
        margin=dict(l=20, r=32, t=78 if title else 62, b=46),
    )
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="left",
            x=0.0,
            font=dict(size=11, color=PALETTE["text_secondary"]),
            bgcolor="rgba(0,0,0,0)",
        )
    )
    fig.update_xaxes(range=[x_min, x_max])
    fig.update_yaxes(range=[-y_max * 0.04, y_max], tickformat=",")
    return fig


def make_paired_gap_chart(
    df: pd.DataFrame,
    title: Optional[str] = None,
    height: int = 390,
) -> go.Figure:
    """Grouped horizontal bars comparing Availability vs. Functional / Enhanced Spec (%)."""
    plot_df = df.sort_values("gap_pct_points", ascending=True).copy()
    labels = [
        f"{r['availability_label']} vs. {r['paired_label']}"
        for _, r in plot_df.iterrows()
    ]
    custom = plot_df[
        ["pair_kind", "gap_label", "gap_schools", "gap_pct_points", "share_of_available_pct"]
    ].to_numpy()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=plot_df["availability_pct"],
            name="Availability (%)",
            orientation="h",
            marker=dict(color=PALETTE["slate"]),
            text=[f"{float(v):.1f}%" for v in plot_df["availability_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=PALETTE["text_secondary"]),
            cliponaxis=False,
            customdata=custom,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Availability: %{x:.2f}%<br>"
                "Gap type: %{customdata[0]} (%{customdata[3]:.2f} pp)<br>"
                "%{customdata[1]}: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Bar(
            y=labels,
            x=plot_df["paired_pct"],
            name="Functional / Enhanced Spec (%)",
            orientation="h",
            marker=dict(color=PALETTE["teal"]),
            text=[f"{float(v):.1f}%" for v in plot_df["paired_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=PALETTE["text_primary"]),
            cliponaxis=False,
            customdata=custom,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Functional / Spec Coverage: %{x:.2f}%<br>"
                "Share of available meeting spec: %{customdata[4]:.1f}%<br>"
                "%{customdata[1]}: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )

    apply_institutional_layout(
        fig,
        height=height,
        title=title,
        xaxis_title="School-Weighted Coverage (%)",
        show_legend=True,
        margin=dict(l=16, r=60, t=68 if title else 48, b=40),
    )
    fig.update_layout(barmode="group", bargap=0.26, bargroupgap=0.10)
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(range=[0, 116], dtick=20)
    return fig


def make_gap_count_bar_chart(
    df: pd.DataFrame,
    title: Optional[str] = None,
    height: int = 330,
) -> go.Figure:
    """Horizontal bar chart of gap school counts colored by Functionality vs. Enhanced Spec."""
    plot_df = df.sort_values("gap_schools", ascending=True).copy()
    colors = [
        PALETTE["amber"] if k == "Enhanced Accessibility Gap" else PALETTE["red"]
        for k in plot_df["pair_kind"]
    ]
    custom = plot_df[["pair_kind", "gap_label", "gap_pct_points"]].to_numpy()

    fig = go.Figure(
        go.Bar(
            y=plot_df["availability_label"],
            x=plot_df["gap_schools"],
            orientation="h",
            marker=dict(color=colors),
            text=[f"{int(v):,}" for v in plot_df["gap_schools"]],
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_primary"]),
            cliponaxis=False,
            customdata=custom,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "%{customdata[1]}: %{x:,} schools<br>"
                "Classification: %{customdata[0]}<br>"
                "Gap: %{customdata[2]:.2f} pp<extra></extra>"
            ),
        )
    )

    apply_institutional_layout(
        fig,
        height=height,
        title=title,
        xaxis_title="Affected Schools (Count)",
        margin=dict(l=16, r=80, t=46 if title else 24, b=40),
    )
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(tickformat=",")
    return fig
