"""Read-only analytical helpers built on official UDISE+ 2024-25 data.

Terminology guarantees:
- ``ramp_with_handrails`` is classified as an **Enhanced Accessibility
  Specification** paired with ``ramp`` availability. Its gap is always
  labeled an *Enhanced Accessibility Gap* (schools without handrails),
  never a non-functional ramp count.
- Summed deficit counts across multiple indicators are explicitly named
  ``total_facility_deficits`` ("Total Facility Deficits Across Indicators"),
  never unique underserved schools.
- National benchmarks are strictly **school-weighted national coverage**
  (sum of schools with facility / total schools), explicitly distinguished
  from unweighted state averages.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from src.data_loader import DatasetBundle
from src.indicators import (
    CATEGORIES,
    FUNCTIONALITY_PAIRS,
    INDICATORS,
    INDICATORS_BY_KEY,
    IndicatorSpec,
)

# Metric-type human-readable labels (strictly separates enhanced spec from functionality)
METRIC_TYPE_LABELS: Dict[str, str] = {
    "availability": "Availability",
    "functionality": "Functionality",
    "enhanced_spec": "Enhanced Accessibility Spec",
    "service": "School Health Service",
}

# Explicit pair classifications for the 6 availability -> paired indicator comparisons
PAIR_CLASSIFICATION: Dict[str, Tuple[str, str]] = {
    "functional_computer_pedagogical": ("Functionality Gap", "Non-Pedagogical / Non-Functional"),
    "functional_drinking_water": ("Functionality Gap", "Non-Functional Schools"),
    "functional_girls_toilet": ("Functionality Gap", "Non-Functional Schools"),
    "functional_boys_toilet": ("Functionality Gap", "Non-Functional Schools"),
    "functional_electricity": ("Functionality Gap", "Non-Functional Schools"),
    "ramp_with_handrails": ("Enhanced Accessibility Gap", "Ramps Without Handrails"),
}

NORTHEAST_STATES: Tuple[str, ...] = (
    "Arunachal Pradesh",
    "Assam",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Sikkim",
    "Tripura",
)


def format_metric_type(metric_type: str) -> str:
    """Return institutional display label for an indicator metric_type."""
    return METRIC_TYPE_LABELS.get(metric_type, metric_type.replace("_", " ").title())


def filter_indicators(
    scope: str = "all_22",
    categories: Optional[Sequence[str]] = None,
) -> List[IndicatorSpec]:
    """Return IndicatorSpec list filtered by scope ('all_22' | 'core_11') and categories."""
    items = list(INDICATORS)
    if scope == "core_11":
        items = [spec for spec in items if spec.is_core_11]
    if categories:
        allowed = set(categories)
        items = [spec for spec in items if spec.category in allowed]
    return items


def filter_national_summary(
    bundle: DatasetBundle,
    scope: str = "all_22",
    categories: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    """Filter national_summary_22 by scope and categories, keeping enriched labels."""
    df = bundle.national_22.copy()
    if scope == "core_11":
        df = df[df["is_core_11"]]
    if categories:
        df = df[df["category"].isin(categories)]
    df["metric_type_label"] = df["metric_type"].map(format_metric_type)
    return df.reset_index(drop=True)


def compute_total_facility_deficits(national_subset: pd.DataFrame) -> int:
    """Return Total Facility Deficits Across Indicators (NOT unique underserved schools)."""
    return int(national_subset["schools_without_facility"].sum())


def build_category_summary(
    bundle: DatasetBundle,
    scope: str = "all_22",
) -> pd.DataFrame:
    """Compute per-category school-weighted avg coverage & Total Facility Deficits."""
    df = filter_national_summary(bundle, scope=scope)
    rows = []
    for cat in CATEGORIES:
        sub = df[df["category"] == cat]
        if sub.empty:
            continue
        rows.append({
            "category": cat,
            "indicator_count": int(len(sub)),
            "avg_weighted_coverage": round(float(sub["coverage_percentage"].mean()), 2),
            "lowest_label": str(sub.sort_values("coverage_percentage").iloc[0]["label"]),
            "lowest_coverage": float(sub["coverage_percentage"].min()),
            "total_facility_deficits": int(sub["schools_without_facility"].sum()),
        })
    return pd.DataFrame(rows)


def build_state_detail_table(
    bundle: DatasetBundle,
    state: str,
    scope: str = "all_22",
    categories: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    """Build per-indicator table for one state compared against weighted national baseline."""
    specs = filter_indicators(scope=scope, categories=categories)
    prim_row = bundle.primary[bundle.primary["state"] == state].iloc[0]
    nat_lookup = bundle.national_22.set_index("key")
    total_schools = int(prim_row["total_schools"])

    rows = []
    for spec in specs:
        state_count = int(prim_row[spec.key])
        state_pct = float(prim_row[spec.pct_column])
        nat_pct = float(nat_lookup.at[spec.key, "coverage_percentage"])
        rows.append({
            "key": spec.key,
            "label": spec.label,
            "category": spec.category,
            "subcategory": spec.subcategory,
            "metric_type": spec.metric_type,
            "metric_type_label": format_metric_type(spec.metric_type),
            "schools_with_facility": state_count,
            "schools_missing": total_schools - state_count,
            "state_coverage": round(state_pct, 2),
            "national_weighted_coverage": round(nat_pct, 2),
            "delta_vs_national_pp": round(state_pct - nat_pct, 2),
        })
    return pd.DataFrame(rows).sort_values("state_coverage", ascending=True).reset_index(drop=True)


def build_comparison_matrix(
    bundle: DatasetBundle,
    states: Sequence[str],
    scope: str = "all_22",
    categories: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    """Return State x Indicator coverage (%) matrix with readable column labels."""
    specs = filter_indicators(scope=scope, categories=categories)
    subset = bundle.primary[bundle.primary["state"].isin(states)].copy()
    subset = subset.sort_values("state")
    data = {"State / UT": subset["state"].tolist()}
    for spec in specs:
        data[spec.label] = subset[spec.pct_column].round(2).tolist()
    return pd.DataFrame(data).set_index("State / UT")


def build_quadrant_data(bundle: DatasetBundle, indicator_key: str) -> pd.DataFrame:
    """Prepare Coverage (%) vs. Absolute School Deficit scatter data for one indicator."""
    spec = INDICATORS_BY_KEY[indicator_key]
    df = bundle.primary[["state", "total_schools", spec.key, spec.pct_column]].copy()
    df["schools_without_facility"] = df["total_schools"] - df[spec.key]
    df = df.rename(columns={
        spec.key: "schools_with_facility",
        spec.pct_column: "coverage_percentage",
    })
    nat_pct = float(bundle.national_22.loc[bundle.national_22["key"] == indicator_key, "coverage_percentage"].iloc[0])
    median_deficit = float(np.median(df["schools_without_facility"]))

    conditions = [
        (df["coverage_percentage"] < nat_pct) & (df["schools_without_facility"] >= median_deficit),
        (df["coverage_percentage"] < nat_pct) & (df["schools_without_facility"] < median_deficit),
        (df["coverage_percentage"] >= nat_pct) & (df["schools_without_facility"] >= median_deficit),
    ]
    choices = [
        "Low Coverage · High Deficit",
        "Low Coverage · Smaller Scale",
        "Above Baseline · High Scale Deficit",
    ]
    df["quadrant"] = np.select(conditions, choices, default="Above Baseline · Lower Deficit")
    df["national_weighted_coverage"] = nat_pct
    df["median_deficit"] = median_deficit
    return df.sort_values("schools_without_facility", ascending=False).reset_index(drop=True)


def build_national_paired_audit(bundle: DatasetBundle) -> pd.DataFrame:
    """Build national summary across all 6 paired availability -> functionality/spec indicators.

    Explicitly separates the 5 *Functionality Gaps* from the 1
    *Enhanced Accessibility Gap* (``ramp -> ramp_with_handrails``).
    """
    ts = bundle.total_schools
    rows = []
    for avail, paired in FUNCTIONALITY_PAIRS:
        avail_sum = int(bundle.primary[avail.key].sum())
        paired_sum = int(bundle.primary[paired.key].sum())
        gap_count = avail_sum - paired_sum
        avail_pct = (avail_sum / ts) * 100.0
        paired_pct = (paired_sum / ts) * 100.0
        share_pct = (paired_sum / avail_sum * 100.0) if avail_sum > 0 else np.nan
        pair_kind, gap_label = PAIR_CLASSIFICATION[paired.key]

        rows.append({
            "availability_key": avail.key,
            "paired_key": paired.key,
            "availability_label": avail.label,
            "paired_label": paired.label,
            "category": paired.category,
            "pair_kind": pair_kind,
            "gap_label": gap_label,
            "schools_available": avail_sum,
            "schools_meeting_spec": paired_sum,
            "gap_schools": gap_count,
            "availability_pct": round(avail_pct, 2),
            "paired_pct": round(paired_pct, 2),
            "gap_pct_points": round(avail_pct - paired_pct, 2),
            "share_of_available_pct": round(float(share_pct), 2) if not np.isnan(share_pct) else np.nan,
        })
    return pd.DataFrame(rows).sort_values("gap_pct_points", ascending=False).reset_index(drop=True)


def build_state_paired_audit(
    bundle: DatasetBundle,
    availability_key: Optional[str] = None,
) -> pd.DataFrame:
    """Return tidy state-level paired audit enriched with accurate gap classification."""
    df = bundle.functionality_gaps_22.copy()
    if availability_key:
        df = df[df["availability_key"] == availability_key]
    df["pair_kind"] = df["functionality_key"].map(
        lambda k: PAIR_CLASSIFICATION[k][0]
    )
    df["gap_label"] = df["functionality_key"].map(
        lambda k: PAIR_CLASSIFICATION[k][1]
    )
    return df.sort_values("gap_pct_points", ascending=False).reset_index(drop=True)


def build_weighted_vs_unweighted_table(
    bundle: DatasetBundle,
    scope: str = "all_22",
) -> pd.DataFrame:
    """Compare school-weighted national coverage against unweighted state averages."""
    specs = filter_indicators(scope=scope)
    nat_lookup = bundle.national_22.set_index("key")
    rows = []
    for spec in specs:
        weighted = float(nat_lookup.at[spec.key, "coverage_percentage"])
        unweighted = float(bundle.primary[spec.pct_column].mean())
        rows.append({
            "Indicator": spec.label,
            "Category": spec.category,
            "Subcategory": spec.subcategory,
            "Type": format_metric_type(spec.metric_type),
            "Weighted National (%)": round(weighted, 2),
            "Unweighted State Avg (%)": round(unweighted, 2),
            "Difference (Unwt - Wt, pp)": round(unweighted - weighted, 2),
        })
    return pd.DataFrame(rows).sort_values(
        "Difference (Unwt - Wt, pp)", key=lambda s: s.abs(), ascending=False
    ).reset_index(drop=True)


def get_state_presets(bundle: DatasetBundle) -> Dict[str, List[str]]:
    """Return curated state comparison presets grounded in UDISE+ 2024-25 data."""
    all_states = set(bundle.primary["state"].tolist())
    lowest_5 = (
        bundle.state_profiles_22.sort_values("average_coverage_all_22")
        .head(5)["state"]
        .tolist()
    )
    largest_5 = (
        bundle.primary.sort_values("total_schools", ascending=False)
        .head(5)["state"]
        .tolist()
    )
    northeast = [s for s in NORTHEAST_STATES if s in all_states]
    return {
        "Lowest Average Coverage (5)": lowest_5,
        "Largest by School Count (5)": largest_5,
        "Northeast States (8)": northeast,
        "Benchmark Trio": [s for s in ["Meghalaya", "Uttar Pradesh", "Tamil Nadu"] if s in all_states],
    }
