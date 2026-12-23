"""Shared layout primitives, approved color tokens, and semantic threshold helpers."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Dict, Optional, Sequence

import pandas as pd
import streamlit as st

from src.paths import STYLES_CSS

# Approved institutional color palette
PALETTE: Dict[str, str] = {
    "canvas": "#0B111B",
    "surface": "#121A26",
    "elevated": "#182232",
    "sidebar": "#0E1520",
    "border": "#223044",
    "border_strong": "#2E4059",
    "grid": "#1E2B3E",
    "teal": "#2B9E96",
    "teal_text": "#54BFB7",
    "slate": "#5C7C99",
    "amber": "#C9933B",
    "amber_text": "#DFB062",
    "red": "#C45C5C",
    "red_text": "#DD7E7E",
    "text_primary": "#E6EDF5",
    "text_secondary": "#9BAABA",
    "text_muted": "#6E7F93",
}


def coverage_tone(pct: float) -> str:
    """Map coverage percentage to approved semantic tone key."""
    if pct >= 85.0:
        return "teal"
    if pct >= 75.0:
        return "slate"
    if pct >= 50.0:
        return "amber"
    return "red"


def coverage_color(pct: float) -> str:
    """Map coverage percentage to approved hex color."""
    return PALETTE[coverage_tone(pct)]


def load_styles(css_path: Path = STYLES_CSS) -> None:
    """Inject the institutional stylesheet into the active Streamlit page."""
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.html(f"<style>{css}</style>")


def render_sidebar_brand(eyebrow: str, title: str, subtitle: str) -> None:
    """Render compact typographic sidebar branding."""
    st.sidebar.html(
        f'<div class="app-brand">'
        f'<div class="app-brand-eyebrow">{html.escape(eyebrow)}</div>'
        f'<div class="app-brand-title">{html.escape(title)}</div>'
        f'<div class="app-brand-sub">{html.escape(subtitle)}</div>'
        f"</div>"
    )


def render_sidebar_label(text: str) -> None:
    """Render subtle uppercase sidebar section label."""
    st.sidebar.html(f'<div class="sidebar-section-label">{html.escape(text)}</div>')


def render_sidebar_meta(heading: str, lines: Sequence[str]) -> None:
    """Render compact metadata footer block inside the sidebar."""
    body = "<br>".join(html.escape(line) for line in lines)
    st.sidebar.html(
        f'<div class="sidebar-meta">'
        f"<strong>{html.escape(heading)}</strong><br>{body}"
        f"</div>"
    )


def render_page_header(eyebrow: str, title: str, subtitle: str) -> None:
    """Render a compact, non-hero institutional header for a page."""
    st.html(
        f'<div class="page-header">'
        f'<div class="page-eyebrow">{html.escape(eyebrow)}</div>'
        f'<h1 class="page-title">{html.escape(title)}</h1>'
        f'<p class="page-subtitle">{html.escape(subtitle)}</p>'
        f"</div>"
    )


def render_section_header(title: str, description: Optional[str] = None) -> None:
    """Render a consistent section heading and optional one-line description."""
    desc_html = (
        f'<p class="section-desc">{html.escape(description)}</p>'
        if description
        else ""
    )
    st.html(
        f'<div class="section-header">'
        f'<h3 class="section-title">{html.escape(title)}</h3>'
        f"{desc_html}"
        f"</div>"
    )


def render_callout(
    body: str,
    title: Optional[str] = None,
    tone: str = "neutral",
) -> None:
    """Render a restrained bordered callout note."""
    tone_class = f" tone-{tone}" if tone in ("teal", "amber", "red") else ""
    title_html = f"<strong>{html.escape(title)}:</strong> " if title else ""
    st.html(
        f'<div class="callout-box{tone_class}">{title_html}{html.escape(body)}</div>'
    )


def render_category_strip(category_df: pd.DataFrame) -> None:
    """Render compact category summary tiles from analytics.build_category_summary output."""
    if category_df.empty:
        return
    tiles = []
    for _, row in category_df.iterrows():
        avg_pct = float(row["avg_weighted_coverage"])
        color = coverage_color(avg_pct)
        tiles.append(
            f'<div class="summary-tile" style="border-top: 2px solid {color};">'
            f'<div class="summary-tile-title">{html.escape(str(row["category"]))}</div>'
            f'<div class="summary-tile-metric">{avg_pct:.1f}%</div>'
            f'<div class="summary-tile-meta">'
            f'{int(row["indicator_count"])} indicators &middot; '
            f'Lowest: {html.escape(str(row["lowest_label"]))} ({float(row["lowest_coverage"]):.1f}%)'
            f"</div>"
            f"</div>"
        )
    st.html(f'<div class="summary-strip">{"".join(tiles)}</div>')


def render_footer(left_text: str, right_text: str) -> None:
    """Render a subtle institutional footer bar."""
    st.html(
        f'<div class="footer-bar">'
        f"<span>{html.escape(left_text)}</span>"
        f"<span>{html.escape(right_text)}</span>"
        f"</div>"
    )
