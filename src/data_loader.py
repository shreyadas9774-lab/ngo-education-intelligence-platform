"""Cached data access layer for official UDISE+ 2024-25 datasets.

Loads ONLY the read-only primary CSV and its verified derived outputs.
Never reads or references legacy Kaggle CSVs.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st

from src.paths import (
    FUNCTIONALITY_GAPS_22_CSV,
    INDICATOR_CATALOG_CSV,
    LEGACY_COMPAT_NATIONAL_CSV,
    LEGACY_COMPAT_STATE_COVERAGE_CSV,
    LEGACY_COMPAT_STATE_PROFILES_CSV,
    LOWEST_COVERAGE_22_CSV,
    NATIONAL_SUMMARY_22_CSV,
    STATE_COVERAGE_22_CSV,
    STATE_GAPS_22_CSV,
    STATE_PROFILES_22_CSV,
    UDISE_PRIMARY_CSV,
)


@dataclass(frozen=True)
class DatasetBundle:
    """Structured read-only container of all active UDISE+ 2024-25 tables."""

    primary: pd.DataFrame
    national_22: pd.DataFrame
    state_coverage_22: pd.DataFrame
    state_gaps_22: pd.DataFrame
    state_profiles_22: pd.DataFrame
    functionality_gaps_22: pd.DataFrame
    lowest_coverage_22: pd.DataFrame
    catalog: pd.DataFrame
    legacy_national_11: pd.DataFrame
    legacy_state_coverage_11: pd.DataFrame
    legacy_state_profiles_11: pd.DataFrame
    total_schools: int
    state_count: int


def load_dataset_bundle() -> DatasetBundle:
    """Load all official UDISE+ 2024-25 tables from disk (uncached)."""
    primary = pd.read_csv(UDISE_PRIMARY_CSV)
    return DatasetBundle(
        primary=primary,
        national_22=pd.read_csv(NATIONAL_SUMMARY_22_CSV),
        state_coverage_22=pd.read_csv(STATE_COVERAGE_22_CSV),
        state_gaps_22=pd.read_csv(STATE_GAPS_22_CSV),
        state_profiles_22=pd.read_csv(STATE_PROFILES_22_CSV),
        functionality_gaps_22=pd.read_csv(FUNCTIONALITY_GAPS_22_CSV),
        lowest_coverage_22=pd.read_csv(LOWEST_COVERAGE_22_CSV),
        catalog=pd.read_csv(INDICATOR_CATALOG_CSV),
        legacy_national_11=pd.read_csv(LEGACY_COMPAT_NATIONAL_CSV),
        legacy_state_coverage_11=pd.read_csv(LEGACY_COMPAT_STATE_COVERAGE_CSV),
        legacy_state_profiles_11=pd.read_csv(LEGACY_COMPAT_STATE_PROFILES_CSV),
        total_schools=int(primary["total_schools"].sum()),
        state_count=int(primary["state"].nunique()),
    )


@st.cache_data(show_spinner=False)
def get_cached_datasets() -> DatasetBundle:
    """Streamlit-cached accessor for the UDISE+ 2024-25 dataset bundle."""
    return load_dataset_bundle()
