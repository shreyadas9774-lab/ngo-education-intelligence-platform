"""Data-integrity and Stage 1 hygiene tests (stdlib unittest, zero extra deps)."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.indicators import (
    CATEGORIES,
    CORE_11_INDICATORS,
    FUNCTIONALITY_PAIRS,
    INDICATORS,
    INDICATORS_BY_KEY,
    format_indicator_name,
)
from src.paths import (
    FUNCTIONALITY_GAPS_22_CSV,
    INDICATOR_CATALOG_CSV,
    LEGACY_COMPAT_LOWEST_COVERAGE_CSV,
    LEGACY_COMPAT_NATIONAL_CSV,
    LEGACY_COMPAT_STATE_COVERAGE_CSV,
    LEGACY_COMPAT_STATE_GAPS_CSV,
    LEGACY_COMPAT_STATE_PROFILES_CSV,
    LOWEST_COVERAGE_22_CSV,
    NATIONAL_SUMMARY_22_CSV,
    PROJECT_ROOT,
    STATE_COVERAGE_22_CSV,
    STATE_GAPS_22_CSV,
    STATE_PROFILES_22_CSV,
    UDISE_PRIMARY_CSV,
)
from src.pipeline import (
    build_core_11_outputs,
    compare_dataframes,
    load_and_validate_primary,
)


class TestPrimaryDatasetIntegrity(unittest.TestCase):
    """Validate the primary official UDISE+ 2024-25 CSV."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.df = load_and_validate_primary(UDISE_PRIMARY_CSV)

    def test_shape_and_uniqueness(self) -> None:
        self.assertEqual(self.df.shape, (36, 46))
        self.assertEqual(self.df["state"].nunique(), 36)
        self.assertEqual(int(self.df.isnull().sum().sum()), 0)
        self.assertEqual(int(self.df.duplicated().sum()), 0)

    def test_total_schools_positive_and_consistent(self) -> None:
        total = int(self.df["total_schools"].sum())
        self.assertGreater(total, 0)
        self.assertEqual(total, 1_471_473)

    def test_all_22_percentages_reconcile(self) -> None:
        for spec in INDICATORS:
            recomputed = np.round((self.df[spec.key] / self.df["total_schools"]) * 100.0, 2)
            max_diff = float(np.max(np.abs(recomputed - self.df[spec.pct_column])))
            self.assertLessEqual(max_diff, 0.01, msg=f"Mismatch in {spec.pct_column}")

    def test_functional_never_exceeds_availability(self) -> None:
        for avail, func in FUNCTIONALITY_PAIRS:
            self.assertTrue(
                (self.df[func.key] <= self.df[avail.key]).all(),
                msg=f"{func.key} exceeded {avail.key}",
            )


class TestIndicatorMetadata(unittest.TestCase):
    """Verify centralized indicator catalog, categories, and acronym formatting."""

    def test_counts_and_categories(self) -> None:
        self.assertEqual(len(INDICATORS), 22)
        self.assertEqual(len(CORE_11_INDICATORS), 11)
        self.assertEqual(len(FUNCTIONALITY_PAIRS), 6)
        self.assertEqual(len(CATEGORIES), 5)
        for spec in INDICATORS:
            self.assertIn(spec.category, CATEGORIES)

    def test_medical_checkup_subcategory(self) -> None:
        med = INDICATORS_BY_KEY["medical_checkup"]
        self.assertEqual(med.category, "Water, Sanitation and Hygiene")
        self.assertEqual(med.subcategory, "School Health")
        self.assertEqual(med.metric_type, "service")

    def test_rainwater_harvesting_has_no_paired_raw_column(self) -> None:
        rwh = INDICATORS_BY_KEY["functional_rainwater_harvesting"]
        self.assertEqual(rwh.metric_type, "functionality")
        self.assertIsNone(rwh.paired_availability)

    def test_acronym_formatting(self) -> None:
        self.assertEqual(format_indicator_name("cwsn_toilet"), "CWSN Toilet")
        self.assertEqual(format_indicator_name("cwsn_toilet_coverage"), "CWSN Toilet")
        self.assertEqual(format_indicator_name("cwsn_toilet_pct"), "CWSN Toilet")
        self.assertEqual(format_indicator_name("cwsn_toilet_gap"), "CWSN Toilet")
        self.assertEqual(format_indicator_name("library_coverage"), "Library")
        self.assertEqual(
            format_indicator_name("library_reading_corner"), "Library / Reading Corner"
        )
        self.assertEqual(
            format_indicator_name("functional_computer_pedagogical"),
            "Functional Computer (Pedagogical)",
        )


class TestCore11Compatibility(unittest.TestCase):
    """Confirm existing core-11 derived CSVs remain 100% identical to pipeline."""

    def test_core_11_csvs_match_pipeline(self) -> None:
        df = load_and_validate_primary(UDISE_PRIMARY_CSV)
        expected = build_core_11_outputs(df)
        for path, generated_df in expected.items():
            self.assertTrue(path.exists(), msg=f"Missing core-11 CSV: {path}")
            existing_df = pd.read_csv(path)
            is_same, reason = compare_dataframes(generated_df, existing_df)
            self.assertTrue(is_same, msg=f"{path.name} drift: {reason}")

    def test_core_11_national_reconciles_with_gaps(self) -> None:
        nat = pd.read_csv(LEGACY_COMPAT_NATIONAL_CSV)
        gaps = pd.read_csv(LEGACY_COMPAT_STATE_GAPS_CSV)
        total = int(gaps["total_schools"].sum())
        self.assertTrue(((nat["schools_with_facility"] + nat["schools_without_facility"]) == total).all())
        for spec in CORE_11_INDICATORS:
            gap_sum = int(gaps[f"{spec.core_11_stem}_gap"].sum())
            nat_missing = int(
                nat.loc[nat["infrastructure"] == spec.core_11_label, "schools_without_facility"].iloc[0]
            )
            self.assertEqual(gap_sum, nat_missing, msg=f"Gap mismatch for {spec.core_11_label}")

    def test_other_core_11_shapes(self) -> None:
        self.assertEqual(pd.read_csv(LEGACY_COMPAT_STATE_COVERAGE_CSV).shape, (36, 12))
        self.assertEqual(pd.read_csv(LEGACY_COMPAT_STATE_PROFILES_CSV).shape, (36, 6))
        self.assertEqual(pd.read_csv(LEGACY_COMPAT_LOWEST_COVERAGE_CSV).shape, (55, 3))


class TestExpanded22Outputs(unittest.TestCase):
    """Validate additive 22-indicator CSVs in data/derived/."""

    def test_derived_files_exist_and_reconcile(self) -> None:
        nat = pd.read_csv(NATIONAL_SUMMARY_22_CSV)
        cov = pd.read_csv(STATE_COVERAGE_22_CSV)
        gaps = pd.read_csv(STATE_GAPS_22_CSV)
        prof = pd.read_csv(STATE_PROFILES_22_CSV)
        func = pd.read_csv(FUNCTIONALITY_GAPS_22_CSV)
        low = pd.read_csv(LOWEST_COVERAGE_22_CSV)
        cat = pd.read_csv(INDICATOR_CATALOG_CSV)

        self.assertEqual(nat.shape[0], 22)
        self.assertEqual(cov.shape, (36, 24))
        self.assertEqual(gaps.shape, (36, 24))
        self.assertEqual(prof.shape, (36, 10))
        self.assertEqual(func.shape[0], 36 * 6)
        self.assertEqual(low.shape[0], 22 * 5)
        self.assertEqual(cat.shape[0], 22)

        total = int(gaps["total_schools"].sum())
        self.assertEqual(total, 1_471_473)
        self.assertTrue(((nat["schools_with_facility"] + nat["schools_without_facility"]) == total).all())
        self.assertTrue((func["non_functional_schools"] >= 0).all())
        self.assertTrue((func["gap_pct_points"] >= -0.01).all())

        for spec in INDICATORS:
            gap_sum = int(gaps[f"{spec.key}_gap"].sum())
            nat_missing = int(
                nat.loc[nat["key"] == spec.key, "schools_without_facility"].iloc[0]
            )
            self.assertEqual(gap_sum, nat_missing, msg=f"Gap mismatch for {spec.key}")


class TestProjectHygiene(unittest.TestCase):
    """Ensure no legacy Kaggle references or deprecated Streamlit args in active code."""

    def test_active_code_excludes_kaggle_datasets(self) -> None:
        forbidden = ("merged_data.csv", "cleaned_data.csv")
        active_files = (
            PROJECT_ROOT / "app.py",
            PROJECT_ROOT / "src" / "paths.py",
            PROJECT_ROOT / "src" / "indicators.py",
            PROJECT_ROOT / "src" / "pipeline.py",
        )
        for path in active_files:
            content = path.read_text(encoding="utf-8")
            for name in forbidden:
                self.assertNotIn(name, content, msg=f"Legacy file referenced in {path}")

    def test_app_has_no_deprecated_use_container_width_or_hardcoded_total(self) -> None:
        app_text = (PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
        self.assertNotIn("use_container_width", app_text)
        self.assertNotIn('"1,471,473"', app_text)
        # Syntax check via AST
        ast.parse(app_text, filename="app.py")

    def test_backup_exists(self) -> None:
        backup = PROJECT_ROOT / "backups" / "app_v1_backup.py"
        self.assertTrue(backup.exists(), msg="Missing backups/app_v1_backup.py")
        self.assertGreater(backup.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
