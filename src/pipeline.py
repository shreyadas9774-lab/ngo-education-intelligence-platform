"""Reproducible data pipeline for the NGO Education Intelligence Platform.

Reads ONLY the official read-only dataset ``data/udise_2024_25.csv``,
validates its schema and numeric integrity, verifies the 5 existing core-11
derived CSVs without silently overwriting any unexpected differences, and
writes the additive 22-indicator analytical CSVs to ``data/derived/``.

Usage:
    python -m src.pipeline
    python -m src.pipeline --force   # explicitly rewrite core-11 CSVs if missing/forced
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from src.indicators import (
    CORE_11_INDICATORS,
    FUNCTIONALITY_PAIRS,
    INDICATORS,
    get_catalog_records,
)
from src.paths import (
    DERIVED_DIR,
    FUNCTIONALITY_GAPS_22_CSV,
    INDICATOR_CATALOG_CSV,
    LEGACY_COMPAT_LOWEST_COVERAGE_CSV,
    LEGACY_COMPAT_NATIONAL_CSV,
    LEGACY_COMPAT_STATE_COVERAGE_CSV,
    LEGACY_COMPAT_STATE_GAPS_CSV,
    LEGACY_COMPAT_STATE_PROFILES_CSV,
    LOWEST_COVERAGE_22_CSV,
    NATIONAL_SUMMARY_22_CSV,
    STATE_COVERAGE_22_CSV,
    STATE_GAPS_22_CSV,
    STATE_PROFILES_22_CSV,
    UDISE_PRIMARY_CSV,
)


def load_and_validate_primary(path: Path = UDISE_PRIMARY_CSV) -> pd.DataFrame:
    """Load the official UDISE+ 2024-25 CSV and validate integrity."""
    df = pd.read_csv(path)

    expected_columns = (
        ["state", "total_schools"]
        + [spec.key for spec in INDICATORS]
        + [spec.pct_column for spec in INDICATORS]
    )
    missing = [col for col in expected_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Primary dataset missing expected columns: {missing}")

    if df.isnull().any().any():
        null_cols = df.columns[df.isnull().any()].tolist()
        raise ValueError(f"Primary dataset contains missing values in: {null_cols}")

    if df.duplicated().any() or df["state"].duplicated().any():
        raise ValueError("Primary dataset contains duplicate rows or states.")

    if (df["total_schools"] <= 0).any():
        raise ValueError("Primary dataset contains non-positive total_schools.")

    for spec in INDICATORS:
        if (df[spec.key] < 0).any():
            raise ValueError(f"Negative count found in column '{spec.key}'.")
        if (df[spec.key] > df["total_schools"]).any():
            raise ValueError(
                f"Count exceeds total_schools in column '{spec.key}'."
            )
        recomputed = np.round((df[spec.key] / df["total_schools"]) * 100.0, 2)
        max_diff = float(np.max(np.abs(recomputed - df[spec.pct_column])))
        if max_diff > 0.01:
            raise ValueError(
                f"Percentage mismatch for '{spec.pct_column}' "
                f"(max abs diff = {max_diff:.4f})."
            )

    for avail, func in FUNCTIONALITY_PAIRS:
        if (df[func.key] > df[avail.key]).any():
            raise ValueError(
                f"Functional count '{func.key}' exceeds availability '{avail.key}'."
            )

    return df


# ----------------------------------------------------------------------
# Core-11 backward-compatible builders (exact legacy schemas & formulas)
# ----------------------------------------------------------------------

def build_core_11_outputs(df: pd.DataFrame) -> Dict[Path, pd.DataFrame]:
    """Reproduce the 5 existing core-11 derived CSVs using exact legacy logic."""
    # 1. state_infrastructure_gaps.csv (all primary cols + 11 *_gap cols)
    gaps_df = df.copy()
    for spec in CORE_11_INDICATORS:
        gaps_df[f"{spec.core_11_stem}_gap"] = gaps_df["total_schools"] - gaps_df[spec.key]

    # 2. national_infrastructure_summary.csv (school-weighted national coverage)
    total_schools = df["total_schools"].sum()
    nat_rows = []
    for spec in CORE_11_INDICATORS:
        with_facility = df[spec.key].sum()
        without_facility = total_schools - with_facility
        coverage = (with_facility / total_schools) * 100.0
        nat_rows.append({
            "infrastructure": spec.core_11_label,
            "schools_with_facility": with_facility,
            "schools_without_facility": without_facility,
            "coverage_percentage": round(float(coverage), 2),
        })
    national_df = (
        pd.DataFrame(nat_rows)
        .sort_values(by="coverage_percentage", ascending=True)
        .reset_index(drop=True)
    )

    # 3. state_coverage_comparison.csv
    coverage_df = pd.DataFrame({"state": df["state"]})
    coverage_cols: List[str] = []
    for spec in CORE_11_INDICATORS:
        col_name = f"{spec.core_11_stem}_coverage"
        coverage_df[col_name] = ((df[spec.key] / df["total_schools"]) * 100.0).round(2)
        coverage_cols.append(col_name)

    # 4. state_infrastructure_profiles.csv (computed from rounded coverage_df)
    profile_rows = []
    for _, row in coverage_df.iterrows():
        values = row[coverage_cols]
        profile_rows.append({
            "state": row["state"],
            "average_coverage": round(float(values.mean()), 2),
            "indicators_below_50": int((values < 50).sum()),
            "indicators_below_75": int((values < 75).sum()),
            "weakest_indicator": str(values.idxmin()).replace("_coverage", ""),
            "weakest_coverage": round(float(values.min()), 2),
        })
    profiles_df = (
        pd.DataFrame(profile_rows)
        .sort_values(by="average_coverage")
        .reset_index(drop=True)
    )

    # 5. lowest_coverage_states.csv (5 smallest per indicator)
    lowest_rows = []
    for col_name in coverage_cols:
        lowest = coverage_df.nsmallest(5, col_name)
        for _, row in lowest.iterrows():
            lowest_rows.append({
                "infrastructure": col_name,
                "state": row["state"],
                "coverage_percentage": row[col_name],
            })
    lowest_df = pd.DataFrame(lowest_rows)

    return {
        LEGACY_COMPAT_NATIONAL_CSV: national_df,
        LEGACY_COMPAT_STATE_COVERAGE_CSV: coverage_df,
        LEGACY_COMPAT_STATE_PROFILES_CSV: profiles_df,
        LEGACY_COMPAT_STATE_GAPS_CSV: gaps_df,
        LEGACY_COMPAT_LOWEST_COVERAGE_CSV: lowest_df,
    }


def compare_dataframes(
    generated: pd.DataFrame, existing: pd.DataFrame, tolerance: float = 1e-9
) -> Tuple[bool, str]:
    """Compare two DataFrames cell-by-cell without ignoring schema or order."""
    if list(generated.columns) != list(existing.columns):
        return False, (
            f"Column mismatch: generated={list(generated.columns)} "
            f"vs existing={list(existing.columns)}"
        )
    if len(generated) != len(existing):
        return False, f"Row count mismatch: generated={len(generated)} vs existing={len(existing)}"

    gen = generated.reset_index(drop=True)
    ext = existing.reset_index(drop=True)

    for col in gen.columns:
        if pd.api.types.is_numeric_dtype(gen[col]) and pd.api.types.is_numeric_dtype(ext[col]):
            diffs = np.abs(gen[col].to_numpy(dtype=float) - ext[col].to_numpy(dtype=float))
            max_diff = float(np.nanmax(diffs)) if len(diffs) else 0.0
            if max_diff > tolerance:
                return False, f"Numeric mismatch in '{col}': max abs diff = {max_diff}"
        else:
            mismatches = (gen[col].astype(str) != ext[col].astype(str)).sum()
            if mismatches > 0:
                return False, f"Value mismatch in '{col}': {mismatches} differing rows"

    return True, "identical"


# ----------------------------------------------------------------------
# Additive 22-indicator builders
# ----------------------------------------------------------------------

def build_expanded_22_outputs(df: pd.DataFrame) -> Dict[Path, pd.DataFrame]:
    """Build additive 22-indicator analytical CSVs in data/derived/."""
    total_schools = int(df["total_schools"].sum())

    # 1. national_summary_22.csv
    nat_rows = []
    for spec in INDICATORS:
        with_fac = int(df[spec.key].sum())
        without_fac = total_schools - with_fac
        nat_rows.append({
            "key": spec.key,
            "label": spec.label,
            "category": spec.category,
            "subcategory": spec.subcategory,
            "metric_type": spec.metric_type,
            "paired_availability": spec.paired_availability or "",
            "is_core_11": spec.is_core_11,
            "schools_with_facility": with_fac,
            "schools_without_facility": without_fac,
            "coverage_percentage": round((with_fac / total_schools) * 100.0, 2),
        })
    nat_22 = (
        pd.DataFrame(nat_rows)
        .sort_values(by="coverage_percentage", ascending=True)
        .reset_index(drop=True)
    )

    # 2. state_coverage_22.csv
    cov_22 = df[["state", "total_schools"] + [spec.pct_column for spec in INDICATORS]].copy()

    # 3. state_gaps_22.csv (clean deficit counts without duplicating raw columns)
    gaps_data: Dict[str, object] = {
        "state": df["state"],
        "total_schools": df["total_schools"],
    }
    for spec in INDICATORS:
        gaps_data[f"{spec.key}_gap"] = df["total_schools"] - df[spec.key]
    gaps_22 = pd.DataFrame(gaps_data)

    # 4. state_profiles_22.csv
    all_pct_cols = [spec.pct_column for spec in INDICATORS]
    core_11_pct_cols = [spec.pct_column for spec in INDICATORS if spec.is_core_11]
    avail_14_pct_cols = [
        spec.pct_column for spec in INDICATORS if spec.metric_type == "availability"
    ]
    func_6_pct_cols = [
        spec.pct_column for spec in INDICATORS if spec.metric_type == "functionality"
    ]

    prof_rows = []
    for _, row in cov_22.iterrows():
        all_vals = row[all_pct_cols]
        weakest_pct_col = str(all_vals.idxmin())
        weakest_key = weakest_pct_col[: -len("_pct")]
        prof_rows.append({
            "state": row["state"],
            "total_schools": int(row["total_schools"]),
            "average_coverage_all_22": round(float(all_vals.mean()), 2),
            "average_coverage_core_11": round(float(row[core_11_pct_cols].mean()), 2),
            "average_coverage_availability_14": round(float(row[avail_14_pct_cols].mean()), 2),
            "average_coverage_functionality_6": round(float(row[func_6_pct_cols].mean()), 2),
            "indicators_below_50": int((all_vals < 50).sum()),
            "indicators_below_75": int((all_vals < 75).sum()),
            "weakest_indicator": weakest_key,
            "weakest_coverage": round(float(all_vals.min()), 2),
        })
    prof_22 = (
        pd.DataFrame(prof_rows)
        .sort_values(by="average_coverage_all_22", ascending=True)
        .reset_index(drop=True)
    )

    # 5. functionality_gaps_22.csv (6 availability -> functionality / spec pairs)
    func_rows = []
    for avail, func in FUNCTIONALITY_PAIRS:
        avail_arr = df[avail.key].to_numpy(dtype=float)
        func_arr = df[func.key].to_numpy(dtype=float)
        non_func = df[avail.key] - df[func.key]
        func_share = np.where(avail_arr > 0, (func_arr / avail_arr) * 100.0, np.nan)
        for idx in range(len(df)):
            avail_pct = float(df.at[idx, avail.pct_column])
            func_pct = float(df.at[idx, func.pct_column])
            func_rows.append({
                "state": df.at[idx, "state"],
                "total_schools": int(df.at[idx, "total_schools"]),
                "availability_key": avail.key,
                "functionality_key": func.key,
                "category": func.category,
                "label": func.label,
                "schools_available": int(df.at[idx, avail.key]),
                "schools_functional": int(df.at[idx, func.key]),
                "non_functional_schools": int(non_func.iloc[idx]),
                "availability_pct": round(avail_pct, 2),
                "functionality_pct": round(func_pct, 2),
                "gap_pct_points": round(avail_pct - func_pct, 2),
                "functional_share_of_available_pct": (
                    round(float(func_share[idx]), 2) if not np.isnan(func_share[idx]) else np.nan
                ),
            })
    func_22 = pd.DataFrame(func_rows)

    # 6. lowest_coverage_22.csv (bottom 5 states per indicator across all 22)
    low_rows = []
    for spec in INDICATORS:
        bottom = df.nsmallest(5, spec.pct_column)
        for _, row in bottom.iterrows():
            low_rows.append({
                "indicator": spec.key,
                "label": spec.label,
                "category": spec.category,
                "subcategory": spec.subcategory,
                "state": row["state"],
                "total_schools": int(row["total_schools"]),
                "coverage_percentage": float(row[spec.pct_column]),
                "schools_without_facility": int(row["total_schools"] - row[spec.key]),
            })
    low_22 = pd.DataFrame(low_rows)

    # 7. indicator_catalog.csv
    catalog_df = pd.DataFrame(get_catalog_records())

    return {
        NATIONAL_SUMMARY_22_CSV: nat_22,
        STATE_COVERAGE_22_CSV: cov_22,
        STATE_GAPS_22_CSV: gaps_22,
        STATE_PROFILES_22_CSV: prof_22,
        FUNCTIONALITY_GAPS_22_CSV: func_22,
        LOWEST_COVERAGE_22_CSV: low_22,
        INDICATOR_CATALOG_CSV: catalog_df,
    }


def run_pipeline(force_core_11: bool = False) -> Dict[str, str]:
    """Execute validation, core-11 safety verification, and additive 22-indicator generation."""
    df = load_and_validate_primary()
    core_11_outputs = build_core_11_outputs(df)
    status: Dict[str, str] = {}

    # Safely verify every existing core-11 output BEFORE any overwrite
    mismatches: List[str] = []
    for path, generated_df in core_11_outputs.items():
        if path.exists():
            existing_df = pd.read_csv(path)
            is_same, reason = compare_dataframes(generated_df, existing_df)
            if not is_same:
                mismatches.append(f"{path.name}: {reason}")
                status[str(path.name)] = f"MISMATCH ({reason})"
            elif force_core_11:
                generated_df.to_csv(path, index=False)
                status[str(path.name)] = "IDENTICAL (rewritten with --force)"
            else:
                status[str(path.name)] = "IDENTICAL (preserved untouched)"
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            generated_df.to_csv(path, index=False)
            status[str(path.name)] = "CREATED"

    if mismatches:
        details = "\n  - ".join(mismatches)
        raise RuntimeError(
            "Core-11 output drift detected! Stopping without overwriting existing files:\n  - "
            + details
        )

    # Write additive 22-indicator outputs
    DERIVED_DIR.mkdir(parents=True, exist_ok=True)
    expanded_outputs = build_expanded_22_outputs(df)
    for path, out_df in expanded_outputs.items():
        out_df.to_csv(path, index=False)
        status[f"derived/{path.name}"] = f"WRITTEN ({out_df.shape[0]}x{out_df.shape[1]})"

    return status


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate UDISE+ 2024-25 data and generate reproducible derived CSVs."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Rewrite core-11 CSVs after verifying they match existing files.",
    )
    args = parser.parse_args()

    results = run_pipeline(force_core_11=args.force)
    print("Pipeline completed successfully.")
    for name, msg in results.items():
        print(f"  {name}: {msg}")


if __name__ == "__main__":
    main()
