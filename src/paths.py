"""Centralized project paths using pathlib.

All paths resolve relative to the repository root so scripts and the
Streamlit dashboard work regardless of the caller's working directory.
"""

from pathlib import Path

# Repository root (parent of src/)
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

# Static assets
ASSETS_DIR: Path = PROJECT_ROOT / "assets"
STYLES_CSS: Path = ASSETS_DIR / "styles.css"

# Data directories
DATA_DIR: Path = PROJECT_ROOT / "data"
DERIVED_DIR: Path = DATA_DIR / "derived"

# Primary official dataset (READ-ONLY)
UDISE_PRIMARY_CSV: Path = DATA_DIR / "udise_2024_25.csv"

# Existing core-11 derived CSVs (backward-compatible schemas & locations)
LEGACY_COMPAT_NATIONAL_CSV: Path = DATA_DIR / "national_infrastructure_summary.csv"
LEGACY_COMPAT_STATE_COVERAGE_CSV: Path = DATA_DIR / "state_coverage_comparison.csv"
LEGACY_COMPAT_STATE_PROFILES_CSV: Path = DATA_DIR / "state_infrastructure_profiles.csv"
LEGACY_COMPAT_STATE_GAPS_CSV: Path = DATA_DIR / "state_infrastructure_gaps.csv"
LEGACY_COMPAT_LOWEST_COVERAGE_CSV: Path = DATA_DIR / "lowest_coverage_states.csv"

# Expanded additive 22-indicator derived CSVs
NATIONAL_SUMMARY_22_CSV: Path = DERIVED_DIR / "national_summary_22.csv"
STATE_COVERAGE_22_CSV: Path = DERIVED_DIR / "state_coverage_22.csv"
STATE_GAPS_22_CSV: Path = DERIVED_DIR / "state_gaps_22.csv"
STATE_PROFILES_22_CSV: Path = DERIVED_DIR / "state_profiles_22.csv"
FUNCTIONALITY_GAPS_22_CSV: Path = DERIVED_DIR / "functionality_gaps_22.csv"
LOWEST_COVERAGE_22_CSV: Path = DERIVED_DIR / "lowest_coverage_22.csv"
INDICATOR_CATALOG_CSV: Path = DERIVED_DIR / "indicator_catalog.csv"

# Quarantine note: legacy Kaggle files exist in data/ for historical reference
# only and MUST NOT be imported or referenced by the active platform.
