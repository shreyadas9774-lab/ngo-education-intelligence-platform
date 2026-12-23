"""Headless UI smoke tests for all 6 pages using Streamlit AppTest."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.paths import PROJECT_ROOT

APP_PATH = str(PROJECT_ROOT / "app.py")

EXPECTED_PAGES = [
    "National Overview",
    "State Explorer",
    "State Comparison",
    "Infrastructure Gap Intelligence",
    "Functionality Audit",
    "Methodology & Data",
]


class TestAllPagesSmoke(unittest.TestCase):
    """Render every page and exercise core filters via AppTest."""

    def _boot(self) -> AppTest:
        at = AppTest.from_file(APP_PATH, default_timeout=25).run()
        self.assertFalse(at.exception, msg=f"Initial load exception: {at.exception}")
        return at

    def _rendered_text(self, at: AppTest) -> str:
        """Collect text from both st.markdown and st.html elements."""
        parts = [m.value for m in at.markdown]
        if hasattr(at, "html"):
            parts.extend(h.value for h in at.html)
        return " ".join(parts)

    def _assert_no_raw_html_in_markdown(self, at: AppTest) -> None:
        """Guard against CommonMark rendering indented HTML as raw code blocks."""
        for m in at.markdown:
            self.assertNotIn("<div", m.value, msg=f"Raw HTML div sent to st.markdown: {m.value[:120]}")

    def test_navigation_has_exact_six_pages(self) -> None:
        at = self._boot()
        nav = at.sidebar.radio[0]
        self.assertEqual(list(nav.options), EXPECTED_PAGES)
        self._assert_no_raw_html_in_markdown(at)

    def test_national_overview_interactions(self) -> None:
        at = self._boot()
        self._assert_no_raw_html_in_markdown(at)
        joined = self._rendered_text(at)
        self.assertIn("1,471,473", joined)
        self.assertIn("Total Facility Deficits Across Indicators", joined)

        # Toggle scope and chart metric
        at.radio(key="ov_scope").set_value("Core 11 Baseline").run()
        self.assertFalse(at.exception)
        at.radio(key="ov_metric").set_value("Schools Without Facility").run()
        self.assertFalse(at.exception)
        # Switch back to All 22
        at.radio(key="ov_scope").set_value("All 22 Official").run()
        self.assertFalse(at.exception)

    def test_state_explorer_interactions(self) -> None:
        at = self._boot()
        at.sidebar.radio[0].set_value("State Explorer").run()
        self.assertFalse(at.exception)
        self._assert_no_raw_html_in_markdown(at)
        at.selectbox(key="se_state").set_value("Tamil Nadu").run()
        self.assertFalse(at.exception)
        at.radio(key="se_scope").set_value("Core 11 Baseline").run()
        self.assertFalse(at.exception)
        joined = self._rendered_text(at)
        self.assertIn("Tamil Nadu", joined)
        self.assertNotIn("Cwsn Toilet", joined)

    def test_state_comparison_interactions(self) -> None:
        at = self._boot()
        at.sidebar.radio[0].set_value("State Comparison").run()
        self.assertFalse(at.exception)
        self._assert_no_raw_html_in_markdown(at)
        at.selectbox(key="sc_preset").set_value("Northeast States (8)").run()
        self.assertFalse(at.exception)
        at.radio(key="sc_scope").set_value("Core 11 Baseline").run()
        self.assertFalse(at.exception)
        at.selectbox(key="sc_focus_indicator").set_value("cwsn_toilet").run()
        self.assertFalse(at.exception)

    def test_gap_intelligence_interactions(self) -> None:
        at = self._boot()
        at.sidebar.radio[0].set_value("Infrastructure Gap Intelligence").run()
        self.assertFalse(at.exception)
        self._assert_no_raw_html_in_markdown(at)
        joined = self._rendered_text(at)
        self.assertIn("Total Facility Deficits Across Indicators", joined)

        at.selectbox(key="gi_indicator").set_value("computer_facility").run()
        self.assertFalse(at.exception)
        at.radio(key="gi_low_mode").set_value("All Indicators in Scope").run()
        self.assertFalse(at.exception)
        at.radio(key="gi_scope").set_value("Core 11 Baseline").run()
        self.assertFalse(at.exception)

    def test_functionality_audit_terminology_and_interactions(self) -> None:
        at = self._boot()
        at.sidebar.radio[0].set_value("Functionality Audit").run()
        self.assertFalse(at.exception)
        self._assert_no_raw_html_in_markdown(at)
        joined = self._rendered_text(at)
        self.assertIn("Enhanced Accessibility Gap", joined)
        self.assertIn("Ramps Without Handrails", joined)
        self.assertIn("functional_rainwater_harvesting", joined)
        self.assertIn("355,814", joined)

        at.selectbox(key="fa_state_pair").set_value("ramp").run()
        self.assertFalse(at.exception)
        at.selectbox(key="fa_state_pair").set_value("computer_facility").run()
        self.assertFalse(at.exception)

    def test_methodology_dictionary_and_search(self) -> None:
        at = self._boot()
        at.sidebar.radio[0].set_value("Methodology & Data").run()
        self.assertFalse(at.exception)
        self._assert_no_raw_html_in_markdown(at)
        joined = self._rendered_text(at)
        self.assertIn("School Health", joined)
        self.assertIn("Excluded", joined)

        at.text_input(key="md_search").set_value("School Health").run()
        self.assertFalse(at.exception)
        df = at.dataframe[0].value
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]["subcategory"], "School Health")

        at.radio(key="md_wvu_scope").set_value("Core 11 Baseline").run()
        self.assertFalse(at.exception)

    def test_views_hygiene(self) -> None:
        forbidden = ("merged_data.csv", "cleaned_data.csv", "use_container_width")
        for p in sorted((PROJECT_ROOT / "views").glob("*.py")):
            txt = p.read_text(encoding="utf-8")
            for term in forbidden:
                self.assertNotIn(term, txt, msg=f"Forbidden term '{term}' in {p.name}")
            ast.parse(txt, filename=str(p))


if __name__ == "__main__":
    unittest.main()
