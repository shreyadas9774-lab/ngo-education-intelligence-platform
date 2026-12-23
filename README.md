# NGO Education Intelligence Platform

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ngo-education-intelligence-platform-5pwzuchpwmfksqjdqqtvau.streamlit.app/)

Independent descriptive analytics platform examining school infrastructure coverage, facility functionality, enhanced accessibility specifications, and state-level deficits across India's **36 States and Union Territories** (**1,471,473 schools**) using publicly published **UDISE+ 2024–25** aggregate statistics.

## Live Demo

Launch the interactive dashboard on Streamlit Community Cloud:
[Open NGO Education Intelligence Platform](https://ngo-education-intelligence-platform-5pwzuchpwmfksqjdqqtvau.streamlit.app/)

> **Disclaimer:** This is an **independent descriptive data analysis project** built for portfolio and educational exploration. It is **not** an official product of, nor endorsed by, the Government of India, the Ministry of Education, or UDISE+.

---

## Application Pages

1. **National Overview** — Executive-first view with 4 KPI cards (`Total Schools`, `States & UTs`, `Lowest National Coverage`, `Total Facility Deficits Across Indicators`), `All 22 / Core 11` scope toggle, `Coverage (%) / Schools Without Facility` chart switch, category summary strip, and category-filtered detail table with CSV export.
2. **State Explorer** — Individual state/UT brief comparing reported coverage against the school-weighted national benchmark, percentage-point variance (`Δ pp`), absolute school deficits, largest functionality gap, and CSV export.
3. **State Comparison** — Multi-state benchmarking with curated presets (*Benchmark Trio*, *Lowest Average Coverage (5)*, *Largest by School Count (5)*, *Northeast States (8)*, *Custom*), ranked indicator bar chart with weighted national baseline line, `State × Indicator` coverage heatmap, and conditionally tinted comparison table.
4. **Infrastructure Gap Intelligence** — Coverage `%` vs. absolute school deficit quadrant scatter (area-proportional bubble size = total schools, selective non-overlapping outlier labels), bottom-5 lowest coverage explorer (`lowest_coverage_22.csv`), and full 36-state infrastructure profiles table (`All 22` / `Core 11`).
5. **Functionality Audit** — Strictly separates:
   - **5 true availability vs. functionality pairs** (`computer_facility`, `drinking_water`, `girls_toilet`, `boys_toilet`, `electricity`)
   - **1 enhanced accessibility specification pair** (`ramp → ramp_with_handrails`, reported as *Ramps Without Handrails / Enhanced Accessibility Gap*, never as non-functional ramps)
   - **1 standalone functionality indicator** (`functional_rainwater_harvesting`, which has no separate raw availability column in the source CSV)
   - Filterable state-level paired gap table and CSV export.
6. **Methodology & Data** — Searchable/filterable 22-indicator UDISE+ data dictionary (including `School Health` subcategory under *Water, Sanitation and Hygiene*), live school-weighted national vs. unweighted state average divergence table, provenance/limitations, and a 9-file Download Centre.

---

## Project Architecture

```text
ngo-impact-analyzer/
├── app.py                        # Thin entrypoint: config, styles, sidebar nav, view dispatch
├── .python-version               # Target runtime: Python 3.13
├── .streamlit/
│   └── config.toml               # Native dark theme tokens
├── assets/
│   └── styles.css                # Editorial dark CSS system (tabular-nums)
├── components/
│   ├── __init__.py
│   ├── layout.py                 # Shared layout primitives, headers, callouts, footer
│   ├── kpis.py                   # Flat bordered KPI cards (st.html)
│   ├── charts.py                 # Institutional Plotly chart builders
│   └── tables.py                 # Column configs, dark-theme Styler, CSV downloads
├── views/
│   ├── __init__.py
│   ├── national_overview.py
│   ├── state_explorer.py
│   ├── state_comparison.py
│   ├── gap_intelligence.py
│   ├── functionality_audit.py
│   └── methodology.py
├── src/
│   ├── __init__.py
│   ├── paths.py                  # pathlib project-root constants
│   ├── indicators.py             # Single source of truth for all 22 official indicators
│   ├── pipeline.py               # Reproducible validation & derivation pipeline
│   ├── data_loader.py            # Cached DatasetBundle loader (official UDISE+ only)
│   └── analytics.py              # Read-only analytical helpers & terminology enforcement
├── data/
│   ├── udise_2024_25.csv         # Primary UDISE+ 2024–25 dataset (read-only)
│   ├── national_infrastructure_summary.csv
│   ├── state_coverage_comparison.csv
│   ├── state_infrastructure_profiles.csv
│   ├── state_infrastructure_gaps.csv
│   ├── lowest_coverage_states.csv
│   └── derived/                  # Reproducible additive 22-indicator CSVs (7 files)
├── tests/
│   ├── test_data_integrity.py    # 15 data integrity, metadata & hygiene tests
│   └── test_ui_smoke.py          # 8 headless AppTest smoke & regression tests
├── LICENSE                       # MIT License (code only; UDISE+ data excluded)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Data Source, Attribution & Usage Terms

- **Source:** Official **UDISE+ 2024–25** booklet (Unified District Information System for Education Plus), **Table 2.5, pages 35–36**, published by the **Department of School Education & Literacy, Ministry of Education, Government of India**.
- **Official portal:** [https://udiseplus.gov.in/](https://udiseplus.gov.in/) · Interactive dashboard: [https://dashboard.udiseplus.gov.in/](https://dashboard.udiseplus.gov.in/)
- **Scope & privacy:** `data/udise_2024_25.csv` contains **aggregate state/UT-level counts** (`36 rows × 46 columns`, `1,471,473` schools, 0 missing values, 0 duplicates). It contains no individual school, teacher, or student personally identifiable information (PII).
- **Extraction & verification methodology:** State/UT infrastructure counts were extracted directly from **Table 2.5 (pages 35–36)** of the official UDISE+ 2024–25 booklet, converted into `data/udise_2024_25.csv` alongside paired `*_pct` columns (`count / total_schools × 100`), and audited both manually against the official PDF and automatically via `src/pipeline.py` and `tests/test_data_integrity.py`. Verification confirmed:
  - All **36** State/UT records matched.
  - All **22** infrastructure indicator counts matched.
  - All **22** calculated percentage columns reconciled (within `0.01 pp`).
  - Zero missing values, zero duplicate State/UT records, and zero numerical discrepancies.
- **Official report disclaimer (accuracy & legal use):** Consistent with the official UDISE+ 2024–25 report disclaimer, figures are based on school-submitted Data Capture Format (DCF) entries and **should not be construed as a statement of law or used for any legal purposes**. The Ministry of Education assumes no responsibility or liability for errors or omissions in reported indicators; ambiguous entries should be verified with appropriate government authorities.
- **Usage terms:** This repository does **not** relicense the UDISE+ 2024–25 dataset under MIT, CC-BY, or GODL. Reproduction, attribution, and redistribution of official UDISE+ statistical data remain subject to the terms published by the Ministry of Education / Department of School Education & Literacy on the official portal ([https://udiseplus.gov.in/](https://udiseplus.gov.in/)). Verify applicable terms directly before commercial reuse or further redistribution.

### Derived Outputs

- **Core-11 derived CSVs (`data/`):** `national_infrastructure_summary.csv`, `state_coverage_comparison.csv`, `state_infrastructure_profiles.csv`, `state_infrastructure_gaps.csv`, `lowest_coverage_states.csv`
- **Additive 22-indicator derived CSVs (`data/derived/`):** `national_summary_22.csv` (`22 × 10`), `state_coverage_22.csv` (`36 × 24`), `state_gaps_22.csv` (`36 × 24`), `state_profiles_22.csv` (`36 × 10`), `functionality_gaps_22.csv` (`216 × 13`), `lowest_coverage_22.csv` (`110 × 8`), `indicator_catalog.csv` (`22 × 11`)

### Official 22-Indicator Catalog

| Category | Indicators |
|---|---|
| **Digital Infrastructure** | Computer Facility, Functional Computer (Pedagogical), Internet, Digital Library |
| **Water, Sanitation and Hygiene** | Drinking Water, Functional Drinking Water, Girls Toilet, Functional Girls Toilet, Boys Toilet, Functional Boys Toilet, Handwash, Medical Checkup *(Subcategory: School Health)* |
| **Accessibility and Inclusion** | Ramp, Ramp with Handrails *(Enhanced Accessibility Spec)*, CWSN Toilet |
| **Basic Infrastructure** | Electricity, Functional Electricity, Library / Reading Corner, Playground |
| **Climate and Sustainability** | Solar Panel, Functional Rainwater Harvesting *(no raw availability column in source)*, Kitchen Garden |

---

## Methodology & Limitations

- **School-weighted national benchmark:** Calculated as `sum(schools_with_facility) / sum(total_schools) × 100`. Because state sizes range from **36** schools (Lakshadweep) to **262,358** schools (Uttar Pradesh), weighted national coverage can differ substantially from unweighted state averages (for example, Computer Facility: `64.69%` weighted vs. `73.64%` unweighted state mean).
- **Total Facility Deficits Across Indicators:** Sums missing-facility counts across multiple indicators. It double-counts schools lacking more than one facility and **must not** be interpreted as unique underserved schools.
- **Availability vs. functionality distinction:** Facilities reported with both raw availability and usable functionality (5 pairs: `computer_facility`, `drinking_water`, `girls_toilet`, `boys_toilet`, `electricity`) are audited separately from raw presence so non-functional or non-pedagogical counts remain visible.
- **Ramp classification:** `ramp_with_handrails` is an *enhanced accessibility specification* paired with `ramp` availability. The gap (`355,814` schools) is labeled **Ramps Without Handrails / Enhanced Accessibility Gap**, not non-functional ramps.
- **Standalone rainwater harvesting:** `functional_rainwater_harvesting` has no paired raw availability column in `udise_2024_25.csv`, so no availability-to-functionality gap is computed.
- **Descriptive scope:** Equal-weight state summary averages are descriptive summaries only — not official education-quality scores or causal indicators of NGO impact.

---

## Setup & Commands

**Target runtime:** Python `3.13` (see `.python-version`).

```bash
# 1. Install minimal dependencies
pip install -r requirements.txt

# 2. Validate primary data & regenerate additive 22-indicator CSVs
#    (checks core-11 CSVs and stops without overwriting on unexpected drift)
python -m src.pipeline

# 3. Run the full automated test suite (data integrity + UI smoke tests)
python -m unittest discover -s tests -v

# 4. Launch the dashboard
streamlit run app.py
```

---

## Visual System

Editorial dark interface built with native Streamlit theming (`.streamlit/config.toml`), centralized CSS tokens (`assets/styles.css`), and Plotly:
- **Midnight navy canvas:** `#151923` · **Sidebar base:** `#11141C`
- **Warm charcoal surfaces / cards:** `#242321` · **Espresso hover & borders:** `#34302C` / `#46403A`
- **Muted bronze accent:** `#B99570` *(sparing emphasis: eyebrows, active navigation bar, hover borders)*
- **Soft teal highlight:** `#78BDB0` *(positive & healthy states)*
- **Warm ivory typography:** `#E6E0D7` · secondary stone `#B7AEA2` · muted taupe `#978E82` *(tabular numerals across KPIs and tables)*
- *Note:* Plotly chart canvases retain a restrained cool slate-navy surface (`#121A26`) inside the warm charcoal interface chrome.

---

## License

Original source code, styling, tests, and documentation are licensed under the **MIT License** — see [LICENSE](LICENSE). The underlying **UDISE+ 2024–25** statistical data is explicitly **excluded** from the MIT License and remains subject to official Government of India / UDISE+ source terms.
