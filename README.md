# Data Platform

Local data platform using **dlt** (ingestion) → **dbt** (transformation) → **DuckDB** (storage), orchestrated by **Dagster**.
Follows a **Medallion architecture**: Bronze → Silver → Gold.

---

## Data Sources

| Source | Description | Pipeline |
|--------|-------------|----------|
| Google Ads API | Simulated HTTP server (port 8001) | `pipeline_dlt_incremental.py` |
| Meta Ads API | Simulated HTTP server (port 8000) | `pipeline_dlt_incremental.py` |
| MIFA Motors Excel | Monthly customs import file | `pipeline_dlt_imports.py` |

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
                    ├── Silver  →  cleaned & typed tables
                    └── Gold    →  aggregated KPIs
            │
            ▼
Storage (DuckDB)
    └── main_bronze / main_silver / main_gold / snapshots
```

---

## Dagster Pipeline

The pipeline is fully orchestrated via Dagster. A single "Materialize All" in Dagit runs the entire pipeline.

### Assets

| Asset | Group | Role |
|-------|-------|------|
| `dlt_ads` | ingestion | Loads Google Ads + Meta Ads data via dlt |
| `dlt_imports` | ingestion | Loads MIFA Motors customs data via dlt |
| `dbt_transformations` | transformation | Runs `dbt snapshot` + `dbt build` (depends on both dlt assets) |

`dlt_ads` and `dlt_imports` run in **parallel**. `dbt_transformations` starts only after both succeed.

### Launch Dagster

```bash
venv\Scripts\python -m dagster dev -f dagster_pipeline/definitions.py
```

Then open [http://localhost:3000](http://localhost:3000) and click **Materialize All**.

---

## Fake API Servers

Both servers are lightweight Python HTTP servers that simulate the real ad platform APIs.

| Server | Port | File |
|--------|------|------|
| Meta Ads | 8000 | `fake_meta_api_incremental.py` |
| Google Ads | 8001 | `fake_google_api_incremental.py` |

**Endpoints:** `/campaigns`, `/adsets` (or `/adgroups`), `/ads`, `/insights?since=YYYY-MM-DD`

By default, insights are generated for the last **2 days** to keep test runs fast.
To generate more data, set the environment variable before starting:

```bash
FAKE_API_MAX_DAYS=30 python fake_google_api_incremental.py
```

---

## Ads

### Bronze

Raw views directly on the Parquet files produced by dlt.

| Model | Description |
|-------|-------------|
| `bronze_google_campaigns` | Google campaign metadata |
| `bronze_google_insights` | Google daily ad metrics |
| `bronze_meta_campaigns` | Meta campaign metadata |
| `bronze_meta_insights` | Meta daily ad metrics |

---
### Snapshots — SCD Type 2

Campaign changes are tracked via two snapshots before any transformation.

| Snapshot | Source | Tracked columns |
|----------|--------|-----------------|
| `snapshot_google_campaigns` | `bronze_google_campaigns` | name, status, budget, channel_type |
| `snapshot_meta_campaigns` | `bronze_meta_campaigns` | name, status, objective |

---
### Silver

#### Dimensions

| Model | Description |
|-------|-------------|
| `dim_campaigns_scd2` | Full SCD2 history — UNION ALL of Google + Meta campaigns, adds `valid_from`, `valid_to`, `is_current` |
| `dim_campaigns` | Current campaigns only (`is_current = TRUE`) — single entry per active campaign |

`dim_campaigns_scd2` unifies `channel_type` (Google) and `objective` (Meta) into a single `campaign_type` column.

#### Facts

| Model | Description |
|-------|-------------|
| `silver_ad_insights` | UNION ALL of Google + Meta insights, with SCD2 temporal join to resolve `campaign_sk` |

**Star schema:**

```
dim_campaigns
──────────────────
campaign_sk  (PK)
campaign_nk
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
impressions
clicks
spend
conversions
```

> `campaign_sk` can be NULL in `silver_ad_insights` when an insight predates the first snapshot run — expected SCD2 behaviour.

---

### Gold

#### `gold_ad_performance`

Aggregated ad performance with pre-calculated KPIs. One row per (date, campaign_sk, platform). Ready for dashboards.

| Column | Description |
|--------|-------------|
| `date` | Insight date |
| `campaign_sk` | FK → `dim_campaigns` |
| `campaign_name` | Denormalized campaign name |
| `platform` | `google` or `meta` |
| `campaign_type` | Denormalized from `dim_campaigns` |
| `status` | Denormalized from `dim_campaigns` |
| `impressions` | SUM of impressions |
| `clicks` | SUM of clicks |
| `spend` | SUM of spend |
| `conversions` | SUM of conversions |
| `ctr` | clicks × 100 / impressions (NULL if impressions = 0) |
| `cpc` | spend / clicks (NULL if clicks = 0) |
| `cpa` | spend / conversions (NULL if conversions = 0) |

---

## Imports

### Bronze

Raw view on the Parquet file produced by dlt. All columns arrive as strings.

| Column | Type | Note |
|--------|------|------|
| `sens` | VARCHAR | Import direction (e.g. IMPORTATIONS CAF) |
| `mois` | VARCHAR | Month number as string |
| `annee` | VARCHAR | Year as string |
| `sh` | VARCHAR | HS customs classification code |
| `libelle_sh` | VARCHAR | Product designation |
| `pays` | VARCHAR | Country code |
| `libelle_pays` | VARCHAR | Country name |
| `poids` | VARCHAR | Weight in kg |
| `valeur` | VARCHAR | Value in MAD |
| `qtt` | VARCHAR | Quantity |

> All columns arrive as strings — dlt converts column names to lowercase automatically.

---

### Silver

#### Snapshot — SCD Type 2 (`snap_importations_douanieres`)

Before any transformation, a snapshot captures every row change (monthly corrections included).

| Added column | Description |
|-------------|-------------|
| `dbt_scd_id` | Unique surrogate key per version |
| `dbt_valid_from` | Date the record became active |
| `dbt_valid_to` | Date the record was superseded (NULL = current) |

> `WHERE dbt_valid_to IS NULL` keeps only the current version of each record.

#### Transformation (`silver_importations_douanieres`)

| Bronze column | Transformation | Silver column |
|---------------|----------------|---------------|
| `dbt_scd_id` | Used as-is | `import_sk` — surrogate key |
| `mois` | CAST AS INTEGER | `mois` |
| `annee` | CAST AS INTEGER | `annee` |
| *(computed)* | `annee * 100 + mois` | `date_id` (e.g. 202501 for Jan 2025) |
| `sh` | CAST AS VARCHAR | `sh` |
| `libelle_sh` | Used as-is | `libelle_sh` |
| `pays` | Renamed | `pays_code` |
| `libelle_pays` | Used as-is | `libelle_pays` |
| `poids` | CAST AS DOUBLE | `poids_kg` |
| `valeur` | CAST AS DOUBLE | `valeur_mad` |
| `qtt` | CAST AS INTEGER | `quantite` |
| *(computed)* | `dbt_valid_from > first day of month` | `is_corrected` (TRUE if late correction) |

#### Star Schema

```
   dim_products              dim_countries         dim_date
   ─────────────────         ──────────────        ──────────────
   sh           (PK)         pays_code  (PK)       date_id  (PK)
   designation               libelle_pays          annee
   cylindree                                       mois
        │                         │                     │
        └─────────────────────────┼─────────────────────┘
                                  │
                            fact_imports
                            ───────────────────────────
                            import_sk    (PK)
                            sh           → dim_products
                            pays_code    → dim_countries
                            date_id      → dim_date
                            poids_kg
                            valeur_mad
                            quantite
                            is_corrected
```

**`dim_products`** — distinct sh codes extracted from silver:
- `designation` : product name (from `libelle_sh`)
- `cylindree` : engine displacement category derived from sh code prefix via `CASE`

**`fact_imports`** — incremental with `delete+insert` strategy:
corrections are handled automatically — each delivery replaces previous values for the same (sh, pays_code, date_id).

---

## Tests

### 1. Schema Tests (built-in dbt tests)

| Model | Column | Test |
|-------|--------|------|
| `dim_campaigns_scd2` | `campaign_sk` | not_null, unique |
| `dim_campaigns` | `campaign_sk` | not_null, unique |
| `silver_ad_insights` | `date`, `campaign_id`, `platform`, `spend` | not_null |
| `gold_ad_performance` | `campaign_sk` | relationship → `dim_campaigns` |
| `silver_importations_douanieres` | `import_sk` | not_null, unique |
| `dim_products` | `sh` | not_null, unique |
| `dim_countries` | `pays_code` | not_null, unique |
| `dim_date` | `date_id` | not_null, unique |
| `fact_imports` | `import_sk` | not_null, unique |
| `fact_imports` | `sh` | not_null, relationship → `dim_products` |
| `fact_imports` | `pays_code` | not_null, relationship → `dim_countries` |
| `fact_imports` | `date_id` | not_null, relationship → `dim_date` |
| `fact_imports` | `valeur_mad` | not_null |
| `fact_imports` | `quantite` | not_null |

### 2. Business Rule Tests (custom SQL — `tests/`)

| File | Model | Rule |
|------|-------|------|
| `ad_spend.sql` | `silver_ad_insights` | `spend >= 0` |
| `ad_clicks.sql` | `silver_ad_insights` | `clicks <= impressions` |
| `imports_valeur.sql` | `silver_importations_douanieres` | `valeur_mad >= 0` |
| `imports_poids.sql` | `silver_importations_douanieres` | `poids_kg >= 0` |
| `imports_quantite.sql` | `silver_importations_douanieres` | `quantite >= 0` |

> A test passes when it returns 0 rows. Any row returned = a violation.

---

## How to Run

### Option A — Dagster

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start fake API servers
python fake_meta_api_incremental.py    # port 8000
python fake_google_api_incremental.py  # port 8001

# 3. Launch Dagster
venv\Scripts\python -m dagster dev -f dagster_pipeline/definitions.py

# 4. Open http://localhost:3000 → click "Materialize All"
```

### Option B — Manual

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start fake APIs
python fake_meta_api_incremental.py
python fake_google_api_incremental.py

# 3. Run ingestion
python pipeline_dlt_incremental.py
python pipeline_dlt_imports.py

# 4. Run dbt
cd ads_platform
dbt snapshot
dbt build
dbt test
```

---

## Current Status

| Component | Status |
|-----------|--------|
| Fake APIs (Google + Meta) | Done |
| dlt pipelines (Ads + Imports) | Done |
| Bronze layer | Done |
| Silver layer — Ads (SCD2 + star schema) | Done |
| Silver layer — Imports (SCD2 + star schema) | Done |
| Gold layer — Ads KPIs | Done |
| dbt tests — schema | Done |
| dbt tests — business rules (Ads) | Done |
| dbt tests — business rules (Imports) | Done |
| Dagster orchestration | Done |
