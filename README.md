# RetailVista — Power BI Demo

A complete, senior-level **Power BI** demo built end-to-end as a text-based **PBIP**
project: realistic dummy data → a star-schema semantic model → a polished 6-page
interactive report. Designed to look and behave like a report built by an expert.

> **At a glance:** ~**$24.4M** revenue · **33,333** orders · **39.3%** gross margin ·
> 3 years (2023–2025) · **85K** sales rows · **39 measures** · **6 report pages**.

---

## What it is

RetailVista is a fictional multi-channel retailer (USA, Canada, UK, Germany + Online)
selling across five categories. The report turns three years of transactional data
into a single, decision-ready analytics solution.

## What's inside

- **Star-schema model** — `Fact_Sales` (~85K lines) + `Fact_Targets`, surrounded by
  `Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Store`, `Dim_Promotion`, plus a
  conformed `Dim_Category` bridge. 8 relationships, 3 hierarchies.
- **39 measures** — sales, volume, customers, **time intelligence** (YoY/YTD/rolling/MAT),
  targets, ranking (ABC), and **what-if scenario** maths.
- **A calculation group** (Current / Prior Year / YTD / Rolling 12M) and **3 what-if
  parameters** (price, discount, demand).
- **6 pages** — Executive Overview · Sales Trends & Targets · Product & Category ·
  Customer Insights · What-If Scenario Planner · Insights & Narrative — with dropdown
  slicers, cards, line/bar/column, donut, map, gauge, waterfall, scatter, treemap & matrix.

## Open it

1. Open **Power BI Desktop** (2024+).
2. `File → Open` → **`RetailVista.pbip`**.
3. Click **Refresh now** when prompted (loads the CSVs / builds calculated tables).
4. Optional theme: **View → Themes → Browse for themes → `scripts/theme.json`**.

> Data loads via the `DataFolder` Power Query parameter (currently the `data\` folder
> here). To move the project, update that one parameter and refresh.

## Documentation

| File | Purpose |
|------|---------|
| **RetailVista_Business_Outcomes.html** | Business problem, outcomes & insights — the "why" and value (start here for stakeholders). |
| **RetailVista_Knowledge_Transfer.html** | Full technical KT — data dictionary, model, every measure & DAX, all visuals, and the build toolchain. |
| **INSIGHTS.md** | Page-by-page guide and the business narrative. |

## Project structure

```
RetailVista.pbip                 ← open this
data/                            ← 7 dummy CSV datasets
RetailVista.SemanticModel/       ← TMDL model (tables, measures, relationships)
RetailVista.Report/              ← PBIR report (6 pages, visuals)
scripts/
  generate_data.py               ← regenerate the dummy data (deterministic)
  theme.json                     ← corporate theme
  build_visuals.sh / layout2.sh  ← report build / layout
  validate_tmdl.py / check_report_refs.py / fix_field_kinds.py  ← validators
```

## Reproduce

```bash
python scripts/generate_data.py      # rewrite data/*.csv (seeded, reproducible)
python scripts/validate_tmdl.py      # offline model validation (real TMDL parser)
pbi report validate                  # PBIR structure check
```

## How it was built

Authored with **Claude Code** driving the **pbi-cli** tool, Power BI **Claude skills**
(`power-bi-report`, `-modeling`, `-visuals`, `-themes`, `-deployment`), the **Playwright
MCP** (layout screenshots), and **Python** (data generation + offline TMDL/PBIR
validation). The project is fully text-based and reproducible.
