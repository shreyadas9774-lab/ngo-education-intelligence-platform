"""Single source of truth for all 22 official UDISE+ 2024-25 indicators.

Defines:
- Exact source count and percentage column names in data/udise_2024_25.csv
- Canonical display labels with proper acronym preservation (e.g., CWSN Toilet)
- Thematic categories and subcategories (medical_checkup -> School Health)
- Distinction between facility availability, functionality, enhanced spec, and service
- Core-11 backward-compatibility metadata matching the original derived CSVs
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class IndicatorSpec:
    """Metadata specification for a single UDISE+ 2024-25 indicator."""

    key: str                       # Canonical source count column in udise_2024_25.csv
    pct_column: str                # Matching precomputed *_pct column in udise_2024_25.csv
    label: str                     # Display label preserving acronyms
    category: str                  # One of the 5 approved categories
    subcategory: str               # Granular grouping (e.g., School Health)
    metric_type: str               # "availability" | "functionality" | "enhanced_spec" | "service"
    is_core_11: bool               # Part of the original 11-indicator baseline
    description: str               # Concise definition of what is reported
    paired_availability: Optional[str] = None  # Source count col of base facility if applicable
    core_11_label: Optional[str] = None        # Label in national_infrastructure_summary.csv
    core_11_stem: Optional[str] = None         # Stem used in *_coverage / *_gap core-11 CSVs


CATEGORIES: Tuple[str, ...] = (
    "Digital Infrastructure",
    "Water, Sanitation and Hygiene",
    "Accessibility and Inclusion",
    "Basic Infrastructure",
    "Climate and Sustainability",
)


INDICATORS: Tuple[IndicatorSpec, ...] = (
    # ------------------------------------------------------------------
    # Digital Infrastructure (4)
    # ------------------------------------------------------------------
    IndicatorSpec(
        key="computer_facility",
        pct_column="computer_facility_pct",
        label="Computer Facility",
        category="Digital Infrastructure",
        subcategory="Computing & Hardware",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting availability of a computer facility.",
        core_11_label="Computer",
        core_11_stem="computer",
    ),
    IndicatorSpec(
        key="functional_computer_pedagogical",
        pct_column="functional_computer_pedagogical_pct",
        label="Functional Computer (Pedagogical)",
        category="Digital Infrastructure",
        subcategory="Computing & Hardware",
        metric_type="functionality",
        is_core_11=False,
        description="Schools with functional computers used for pedagogical purposes.",
        paired_availability="computer_facility",
    ),
    IndicatorSpec(
        key="internet",
        pct_column="internet_pct",
        label="Internet",
        category="Digital Infrastructure",
        subcategory="Connectivity",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting an internet facility.",
        core_11_label="Internet",
        core_11_stem="internet",
    ),
    IndicatorSpec(
        key="digital_library",
        pct_column="digital_library_pct",
        label="Digital Library",
        category="Digital Infrastructure",
        subcategory="Digital Learning Resources",
        metric_type="availability",
        is_core_11=False,
        description="Schools reporting a digital library facility.",
    ),
    # ------------------------------------------------------------------
    # Water, Sanitation and Hygiene (8, incl. School Health subcategory)
    # ------------------------------------------------------------------
    IndicatorSpec(
        key="drinking_water",
        pct_column="drinking_water_pct",
        label="Drinking Water",
        category="Water, Sanitation and Hygiene",
        subcategory="Drinking Water",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting availability of drinking water.",
        core_11_label="Drinking Water",
        core_11_stem="drinking_water",
    ),
    IndicatorSpec(
        key="functional_drinking_water",
        pct_column="functional_drinking_water_pct",
        label="Functional Drinking Water",
        category="Water, Sanitation and Hygiene",
        subcategory="Drinking Water",
        metric_type="functionality",
        is_core_11=False,
        description="Schools reporting a functional drinking water facility.",
        paired_availability="drinking_water",
    ),
    IndicatorSpec(
        key="girls_toilet",
        pct_column="girls_toilet_pct",
        label="Girls Toilet",
        category="Water, Sanitation and Hygiene",
        subcategory="Sanitation",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting availability of a girls' toilet facility.",
        core_11_label="Girls Toilet",
        core_11_stem="girls_toilet",
    ),
    IndicatorSpec(
        key="functional_girls_toilet",
        pct_column="functional_girls_toilet_pct",
        label="Functional Girls Toilet",
        category="Water, Sanitation and Hygiene",
        subcategory="Sanitation",
        metric_type="functionality",
        is_core_11=False,
        description="Schools reporting a functional girls' toilet facility.",
        paired_availability="girls_toilet",
    ),
    IndicatorSpec(
        key="boys_toilet",
        pct_column="boys_toilet_pct",
        label="Boys Toilet",
        category="Water, Sanitation and Hygiene",
        subcategory="Sanitation",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting availability of a boys' toilet facility.",
        core_11_label="Boys Toilet",
        core_11_stem="boys_toilet",
    ),
    IndicatorSpec(
        key="functional_boys_toilet",
        pct_column="functional_boys_toilet_pct",
        label="Functional Boys Toilet",
        category="Water, Sanitation and Hygiene",
        subcategory="Sanitation",
        metric_type="functionality",
        is_core_11=False,
        description="Schools reporting a functional boys' toilet facility.",
        paired_availability="boys_toilet",
    ),
    IndicatorSpec(
        key="handwash",
        pct_column="handwash_pct",
        label="Handwash",
        category="Water, Sanitation and Hygiene",
        subcategory="Hygiene",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting a handwash facility.",
        core_11_label="Handwash",
        core_11_stem="handwash",
    ),
    IndicatorSpec(
        key="medical_checkup",
        pct_column="medical_checkup_pct",
        label="Medical Checkup",
        category="Water, Sanitation and Hygiene",
        subcategory="School Health",
        metric_type="service",
        is_core_11=True,
        description="Schools reporting conduct of medical checkups (School Health service).",
        core_11_label="Medical Checkup",
        core_11_stem="medical_checkup",
    ),
    # ------------------------------------------------------------------
    # Accessibility and Inclusion (3)
    # ------------------------------------------------------------------
    IndicatorSpec(
        key="ramp",
        pct_column="ramp_pct",
        label="Ramp",
        category="Accessibility and Inclusion",
        subcategory="Physical Accessibility",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting availability of ramps.",
        core_11_label="Ramp",
        core_11_stem="ramp",
    ),
    IndicatorSpec(
        key="ramp_with_handrails",
        pct_column="ramp_with_handrails_pct",
        label="Ramp with Handrails",
        category="Accessibility and Inclusion",
        subcategory="Physical Accessibility",
        metric_type="enhanced_spec",
        is_core_11=False,
        description="Schools reporting ramps equipped with handrails.",
        paired_availability="ramp",
    ),
    IndicatorSpec(
        key="cwsn_toilet",
        pct_column="cwsn_toilet_pct",
        label="CWSN Toilet",
        category="Accessibility and Inclusion",
        subcategory="Inclusive Sanitation",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting toilets accessible for Children With Special Needs (CWSN).",
        core_11_label="CWSN Toilet",
        core_11_stem="cwsn_toilet",
    ),
    # ------------------------------------------------------------------
    # Basic Infrastructure (4)
    # ------------------------------------------------------------------
    IndicatorSpec(
        key="electricity",
        pct_column="electricity_pct",
        label="Electricity",
        category="Basic Infrastructure",
        subcategory="Power & Utilities",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting electricity availability.",
        core_11_label="Electricity",
        core_11_stem="electricity",
    ),
    IndicatorSpec(
        key="functional_electricity",
        pct_column="functional_electricity_pct",
        label="Functional Electricity",
        category="Basic Infrastructure",
        subcategory="Power & Utilities",
        metric_type="functionality",
        is_core_11=False,
        description="Schools reporting functional electricity supply.",
        paired_availability="electricity",
    ),
    IndicatorSpec(
        key="library_reading_corner",
        pct_column="library_reading_corner_pct",
        label="Library / Reading Corner",
        category="Basic Infrastructure",
        subcategory="Learning Spaces",
        metric_type="availability",
        is_core_11=True,
        description="Schools reporting a library or reading corner.",
        core_11_label="Library",
        core_11_stem="library",
    ),
    IndicatorSpec(
        key="playground",
        pct_column="playground_pct",
        label="Playground",
        category="Basic Infrastructure",
        subcategory="Sports & Play",
        metric_type="availability",
        is_core_11=False,
        description="Schools reporting availability of a playground.",
    ),
    # ------------------------------------------------------------------
    # Climate and Sustainability (3)
    # ------------------------------------------------------------------
    IndicatorSpec(
        key="solar_panel",
        pct_column="solar_panel_pct",
        label="Solar Panel",
        category="Climate and Sustainability",
        subcategory="Renewable Energy",
        metric_type="availability",
        is_core_11=False,
        description="Schools reporting installed solar panels.",
    ),
    IndicatorSpec(
        key="functional_rainwater_harvesting",
        pct_column="functional_rainwater_harvesting_pct",
        label="Functional Rainwater Harvesting",
        category="Climate and Sustainability",
        subcategory="Water Conservation",
        metric_type="functionality",
        is_core_11=False,
        description=(
            "Schools reporting functional rainwater harvesting. "
            "No separate raw availability column is present in the source CSV."
        ),
        paired_availability=None,
    ),
    IndicatorSpec(
        key="kitchen_garden",
        pct_column="kitchen_garden_pct",
        label="Kitchen Garden",
        category="Climate and Sustainability",
        subcategory="Green Campus & Nutrition",
        metric_type="availability",
        is_core_11=False,
        description="Schools reporting a kitchen garden.",
    ),
)

# Canonical ordering of the original 11 indicators matching legacy derived CSVs
CORE_11_STEM_ORDER: Tuple[str, ...] = (
    "computer",
    "internet",
    "drinking_water",
    "electricity",
    "girls_toilet",
    "boys_toilet",
    "handwash",
    "library",
    "medical_checkup",
    "ramp",
    "cwsn_toilet",
)

# Lookup maps
INDICATORS_BY_KEY: Dict[str, IndicatorSpec] = {spec.key: spec for spec in INDICATORS}
CORE_11_BY_STEM: Dict[str, IndicatorSpec] = {
    spec.core_11_stem: spec for spec in INDICATORS if spec.is_core_11 and spec.core_11_stem
}
CORE_11_INDICATORS: Tuple[IndicatorSpec, ...] = tuple(
    CORE_11_BY_STEM[stem] for stem in CORE_11_STEM_ORDER
)

# Paired availability -> functionality / enhanced spec relationships (6 pairs)
FUNCTIONALITY_PAIRS: Tuple[Tuple[IndicatorSpec, IndicatorSpec], ...] = tuple(
    (INDICATORS_BY_KEY[spec.paired_availability], spec)
    for spec in INDICATORS
    if spec.paired_availability is not None
)

# Acronyms preserved when formatting fallback indicator names
_ACRONYMS: Dict[str, str] = {
    "cwsn": "CWSN",
    "ut": "UT",
    "uts": "UTs",
    "udise": "UDISE",
    "ngo": "NGO",
}

# Exact label overrides for legacy core-11 stems & labels so existing dashboard
# wording stays consistent while fixing acronym casing ("Cwsn" -> "CWSN").
_LEGACY_DISPLAY_NAMES: Dict[str, str] = {
    spec.core_11_stem: spec.core_11_label
    for spec in CORE_11_INDICATORS
    if spec.core_11_stem and spec.core_11_label
}
_LEGACY_DISPLAY_NAMES.update({
    spec.key: spec.label for spec in INDICATORS if spec.key not in _LEGACY_DISPLAY_NAMES
})


def format_indicator_name(name: str) -> str:
    """Return a clean display name with proper acronym casing.

    Handles canonical UDISE+ column names (e.g. ``cwsn_toilet``), percentage
    columns (``cwsn_toilet_pct``), legacy coverage/gap columns
    (``cwsn_toilet_coverage``, ``library_coverage``), and fallback labels.
    """
    raw = str(name).strip()
    normalized = raw
    for suffix in ("_coverage", "_gap", "_pct"):
        if normalized.endswith(suffix):
            normalized = normalized[: -len(suffix)]
            break

    if normalized in _LEGACY_DISPLAY_NAMES:
        return _LEGACY_DISPLAY_NAMES[normalized]

    words: List[str] = []
    for part in normalized.split("_"):
        low = part.lower()
        words.append(_ACRONYMS.get(low, part.title()))
    return " ".join(words)


def get_indicators_by_category(category: str) -> List[IndicatorSpec]:
    """Return all IndicatorSpec items belonging to the given category."""
    return [spec for spec in INDICATORS if spec.category == category]


def get_catalog_records() -> List[Dict[str, object]]:
    """Return serializable metadata dictionaries for all 22 indicators."""
    return [
        {
            "key": spec.key,
            "pct_column": spec.pct_column,
            "label": spec.label,
            "category": spec.category,
            "subcategory": spec.subcategory,
            "metric_type": spec.metric_type,
            "is_core_11": spec.is_core_11,
            "paired_availability": spec.paired_availability or "",
            "core_11_label": spec.core_11_label or "",
            "core_11_stem": spec.core_11_stem or "",
            "description": spec.description,
        }
        for spec in INDICATORS
    ]
