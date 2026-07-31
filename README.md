# 📊 Data Platform

A local-first, end-to-end analytics engineering project: **ingestion → transformation → orchestration → BI**, built on a **Medallion architecture** (Bronze → Silver → Gold).

Two real-world-style data domains are modeled end to end — **digital advertising** (Google Ads & Meta Ads) and **customs import data** — each going from raw ingestion to tested, dashboard-ready KPIs.

| | |
|---|---|
| **Ingestion** | [dlt](https://dlthub.com/) |
| **Transformation** | [dbt-core](https://www.getdbt.com/) (dbt-duckdb) + [dbt-expectations](https://github.com/metaplane/dbt-expectations) |
| **Storage** | [DuckDB](https://duckdb.org/) |
| **Orchestration** | [Dagster](https://dagster.io/) |
| **BI / Reporting** | [Rill](https://www.rilldata.com/) |

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Data Sources](#data-sources)
- [Repository Structure](#repository-structure)
- [Orchestration — Dagster](#orchestration--dagster)
- [Transformation — dbt](#transformation--dbt)
  - [Ads domain](#ads-domain)
  - [Imports domain](#imports-domain)
- [Testing](#testing)
- [BI — Rill dashboards](#bi--rill-dashboards)
- [How to Run](#how-to-run)
- [Skills Demonstrated](#skills-demonstrated)

---

## Overview

The platform simulates a small analytics team's stack from scratch: two upstream sources are ingested incrementally, historized, modeled into star schemas, aggregated into business KPIs, tested automatically, and exposed through BI dashboards — all orchestrated by a single pipeline.

- **Ads performance** — Google Ads & Meta Ads campaign and daily metrics (simulated via local fake APIs), with **SCD Type 2** tracking of campaign changes over time.
- **Customs imports** — monthly trade data (HS codes, country, weight, value) for a fictional importer, modeled into a star schema with automatic handling of late corrections.

---

## Architecture

```
Orchestration (Dagster)
    └── Materialize All → runs assets in dependency order

Ingestion (dlt)
    ├── [dlt_ads]      Google & Meta APIs  →  Parquet (output/all_ads_data/)
    └── [dlt_imports]  Excel MIFA Motors   →  Parquet (output/importations_data/)
            │  (both run in parallel)
            ▼
Transformation (dbt)
    └── [dbt_transformations]
            ├── dbt snapshot  →  SCD2 historization
            └── dbt build
                    ├── Bronze  →  raw views on Parquet
                    ├── Silver  →  cleaned, typed, historized star schema
                    └── Gold    →  aggregated business KPIs
            │
            ▼
Storage (DuckDB)
    └── main_bronze / main_silver / main_gold / snapshots
            │
            ▼
BI (Rill)
    └── Metrics views on Gold  →  interactive dashboards
```

---

## Data Sources

| Source | Description | Pipeline |
|--------|-------------|----------|
| Google Ads API | Simulated HTTP server (port 8001) | `pipeline_dlt_incremental.py` |
| Meta Ads API | Simulated HTTP server (port 8000) | `pipeline_dlt_incremental.py` |
| MIFA Motors Excel | Monthly customs import file | `pipeline_dlt_imports.py` |

Both ad platforms are simulated by lightweight local HTTP servers (`fake_google_api_incremental.py`, `fake_meta_api_incremental.py`) exposing `/campaigns`, `/adsets` (or `/adgroups`), `/ads`, and `/insights?since=YYYY-MM-DD` — so the whole pipeline can be run and tested without real API credentials.

---

## Repository Structure

```
dataplatform/
├── ads_platform/            # dbt project (Bronze → Silver → Gold)
│   ├── models/
│   ├── snapshots/           # SCD2 snapshots
│   └── tests/                # custom business-rule tests
├── dagster_pipeline/         # Dagster assets & orchestration
├── rill_reporting/           # Rill BI metrics views & dashboards
├── pipeline_dlt_incremental.py   # dlt pipeline — Ads
├── pipeline_dlt_imports.py       # dlt pipeline — Imports
├── fake_google_api_incremental.py
├── fake_meta_api_incremental.py
└── requirements.txt
```

---

## Orchestration — Dagster

The pipeline is fully orchestrated via Dagster. A single **"Materialize All"** in the Dagster UI runs the entire pipeline end to end.

| Asset | Group | Role |
|-------|-------|------|
| `dlt_ads` | ingestion | Loads Google Ads + Meta Ads data via dlt |
| `dlt_imports` | ingestion | Loads MIFA Motors customs data via dlt |
| `dbt_transformations` | transformation | Runs `dbt snapshot` + `dbt build` (depends on both dlt assets) |

`dlt_ads` and `dlt_imports` run in **parallel**; `dbt_transformations` starts only after both succeed.

```bash
dagster dev -f dagster_pipeline/definitions.py
# open http://localhost:3000 → click "Materialize All"
```

---

## Transformation — dbt

### Ads domain

**Bronze** — raw views directly on the Parquet files produced by dlt (`bronze_google_campaigns`, `bronze_google_insights`, `bronze_meta_campaigns`, `bronze_meta_insights`).

**Snapshots (SCD2)** — campaign changes (name, status, budget, objective…) are tracked via `snapshot_google_campaigns` and `snapshot_meta_campaigns` before any transformation.

**Silver** — a unified star schema across both platforms:

```
dim_campaigns
──────────────────
campaign_sk  (PK)
campaign_name
status
campaign_type
platform
        │
        ▼
silver_ad_insights
──────────────────────────
date
campaign_sk  → dim_campaigns
platform
impressions / clicks / spend / conversions
```

**Gold** — `gold_ad_performance`: one row per (date, campaign, platform) with pre-calculated **CTR, CPC, CPA**, ready for dashboards.

### Imports domain

**Bronze** — raw view on the Parquet file produced by dlt (all columns as strings, as delivered).

**Snapshot (SCD2)** — `snap_importations_douanieres` captures every row change, including late monthly corrections.

**Silver** — typed, cleaned, and modeled into a star schema:

```
   dim_products              dim_countries         dim_date
        │                         │                     │
        └─────────────────────────┼─────────────────────┘
                                  │
                            fact_imports
                            ───────────────
                            valeur_mad · quantite · poids_kg
                            is_corrected  (flags late corrections)
```

`fact_imports` uses an **incremental delete+insert** strategy so late corrections automatically replace prior values for the same (product, country, month).

**Gold** — three KPI models for market-intelligence reporting:

| Model | Grain | KPIs |
|-------|-------|------|
| `gold_import_by_country` | year, month, country | value, quantity, YoY growth, market share |
| `gold_import_by_product` | year, month, product segment | value, quantity, YoY growth, market share |
| `gold_import_performance` | year, month, product × country | cross-dimensional detail, rankings |

---

## Testing

**Schema tests** — built-in dbt tests + [dbt-expectations](https://github.com/metaplane/dbt-expectations) for richer validation: `not_null`, `unique`, `relationships`, `accepted_values`, row-count bounds, value ranges, and cross-column comparisons (e.g. `clicks <= impressions`).

**Business rule tests** — custom SQL assertions in `ads_platform/tests/` (e.g. spend/value/weight/quantity must be non-negative). A test passes when it returns 0 rows — any row returned is a rule violation.

```bash
cd ads_platform
dbt build   # runs models + schema tests
dbt test    # runs all tests standalone
```

---

## BI — Rill Dashboards

[Rill](https://www.rilldata.com/) sits on top of the Gold layer and exposes interactive, drillable dashboards directly on DuckDB — no data movement required.

| Metrics view | Source table |
|---|---|
| `ads_performance` | `gold_ad_performance` |
| `imports_by_country` | `gold_import_by_country` |
| `imports_by_product` | `gold_import_by_product` |
| `imports_detail` | `gold_import_performance` |

```bash
cd rill_reporting
rill start
```

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the fake API servers
python fake_meta_api_incremental.py    # port 8000
python fake_google_api_incremental.py  # port 8001

# 3. Launch Dagster and materialize everything
dagster dev -f dagster_pipeline/definitions.py
# → open http://localhost:3000 → click "Materialize All"

# 4. (Optional) Explore dashboards
cd rill_reporting && rill start
```

<details>
<summary>Manual run (without Dagster)</summary>

```bash
pip install -r requirements.txt
python fake_meta_api_incremental.py
python fake_google_api_incremental.py
python pipeline_dlt_incremental.py
python pipeline_dlt_imports.py

cd ads_platform
dbt snapshot
dbt build
dbt test
```
</details>

---

## Skills Demonstrated

- **Medallion architecture** design (Bronze / Silver / Gold) across two independent business domains
- **Slowly Changing Dimensions (SCD Type 2)** for full change history
- **Dimensional modeling** — star schemas with facts and dimensions
- **Incremental processing** with delete+insert strategy for correction handling
- **Pipeline orchestration** with explicit dependency graphs (Dagster)
- **Data quality testing** — schema tests, custom business rules, and `dbt-expectations`
- **BI integration** — metrics layer and dashboards on top of the warehouse
