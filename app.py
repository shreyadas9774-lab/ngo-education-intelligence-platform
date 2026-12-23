"""NGO Education Intelligence Platform — thin Streamlit entrypoint.

Run:
    streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from components.layout import (
    load_styles,
    render_footer,
    render_sidebar_brand,
    render_sidebar_label,
    render_sidebar_meta,
)
from src.data_loader import get_cached_datasets
from views import (
    functionality_audit,
    gap_intelligence,
    methodology,
    national_overview,
    state_comparison,
    state_explorer,
)

PAGES = {
    "National Overview": national_overview.render,
    "State Explorer": state_explorer.render,
    "State Comparison": state_comparison.render,
    "Infrastructure Gap Intelligence": gap_intelligence.render,
    "Functionality Audit": functionality_audit.render,
    "Methodology & Data": methodology.render,
}


def main() -> None:
    """Configure page, load official datasets, and dispatch selected view."""
    st.set_page_config(
        page_title="NGO Education Intelligence | India",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    load_styles()

    try:
        bundle = get_cached_datasets()
    except FileNotFoundError as error:
        st.error(f"Required UDISE+ dataset file not found: {error}")
        st.info("Run `python -m src.pipeline` from the project root to regenerate derived CSVs.")
        st.stop()

    render_sidebar_brand(
        eyebrow="India · Education Analytics",
        title="NGO Education Intelligence",
        subtitle="School Infrastructure Platform",
    )
    render_sidebar_label("Navigation")

    selected_page = st.sidebar.radio(
        "Navigate",
        options=list(PAGES.keys()),
        label_visibility="collapsed",
        key="nav_page",
    )

    render_sidebar_meta(
        heading="Data Source",
        lines=[
            "UDISE+ 2024–25 (Official)",
            f"{bundle.state_count} States & UTs",
            f"{bundle.total_schools:,} Total Schools",
            f"{len(bundle.catalog)} Infrastructure Indicators",
        ],
    )

    PAGES[selected_page](bundle)

    render_footer(
        left_text="NGO EDUCATION INTELLIGENCE PLATFORM · INDIA",
        right_text="SOURCE: UDISE+ 2024–25 · DESCRIPTIVE ANALYTICS",
    )


if __name__ == "__main__":
    main()
