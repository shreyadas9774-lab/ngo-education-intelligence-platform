"""Flat, institutional KPI card components with tabular numerical formatting."""

from __future__ import annotations

import html
from dataclasses import dataclass
from typing import Sequence

import streamlit as st

_VALID_ACCENTS = {"teal", "slate", "amber", "red"}
_VALID_VALUE_TONES = {"default", "teal", "amber", "red"}


@dataclass(frozen=True)
class KpiItem:
    """Data descriptor for a single KPI card."""

    label: str
    value: str
    subtitle: str = ""
    accent: str = "slate"        # "teal" | "slate" | "amber" | "red"
    value_tone: str = "default"  # "default" | "teal" | "amber" | "red"


def render_kpi_row(items: Sequence[KpiItem], columns: int | None = None) -> None:
    """Render a responsive horizontal grid of flat bordered KPI cards using st.html."""
    if not items:
        return

    cols_count = columns or min(len(items), 5)
    grid_cls = f"kpi-grid kpi-cols-{cols_count}" if cols_count in (1, 2, 3, 4, 5) else "kpi-grid"

    cards = []
    for item in items:
        accent_cls = f" accent-{item.accent}" if item.accent in _VALID_ACCENTS else " accent-slate"
        tone_cls = (
            f" tone-{item.value_tone}"
            if item.value_tone in _VALID_VALUE_TONES and item.value_tone != "default"
            else ""
        )
        sub_html = (
            f'<div class="kpi-sub">{html.escape(item.subtitle)}</div>'
            if item.subtitle
            else ""
        )
        cards.append(
            f'<div class="kpi-card{accent_cls}">'
            f'<div class="kpi-label">{html.escape(item.label)}</div>'
            f'<div class="kpi-value{tone_cls}">{html.escape(item.value)}</div>'
            f"{sub_html}"
            f"</div>"
        )

    st.html(f'<div class="{grid_cls}">{"".join(cards)}</div>')
