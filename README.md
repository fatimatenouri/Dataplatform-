# Ads & Imports Data Platform

Local data platform using **dlt** (ingestion) → **dbt** (transformation) → **DuckDB** (storage).
Follows a **Medallion architecture**: Bronze → Silver → Gold.

---

## Data Sources

| Source | Description | Pipeline |
|--------|-------------|----------|
| Google Ads API | Simulated via FastAPI (port 8001) | `pipeline_dlt_incremental.py` |
| Meta Ads API | Simulated via FastAPI (port 8000) | `pipeline_dlt_incremental.py` |
| MIFA Motors Excel | Monthly customs import file | `pipeline_dlt_imports.py` |

---

## Architecture

```
Ingestion (dlt)
    ├── Google & Meta APIs  →  Parquet (output/all_ads_data/)
    └── Excel MIFA Motors   →  Parquet (output/importations_data/)
            │
            ▼
Transformation (dbt)
    ├── Bronze  →  raw views on Parquet
    ├── Silver  →  cleaned & typed tables + SCD2 snapshots
    └── Gold    →  star schema (dims + fact)
            │
            ▼
Storage (DuckDB)
    └── main_bronze / main_silver / main_gold
```

---

## MIFA Motors — Column Transformation (Bronze → Silver → Gold)

### Bronze (raw — as delivered by dlt)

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

### Snapshot — SCD Type 2 (`snap_importations_douanieres`)

Before any transformation, a snapshot captures every row change (monthly corrections included).

| Added column | Description |
|-------------|-------------|
| `dbt_scd_id` | Unique surrogate key per version |
| `dbt_valid_from` | Date the record became active |
| `dbt_valid_to` | Date the record was superseded (NULL = current) |

> `WHERE dbt_valid_to IS NULL` keeps only the current version of each record.

---

### Silver (`silver_importations_douanieres`)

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

---

### Gold — Star Schema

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

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install dbt-core dbt-duckdb

# 2. Start fake APIs
python fake_meta_api_incremental.py    # port 8000
python fake_google_api_incremental.py  # port 8001

# 3. Run ingestion
python pipeline_dlt_incremental.py     # Ads data
python pipeline_dlt_imports.py         # MIFA Motors data

# 4. Run dbt
cd ads_platform
dbt snapshot   # SCD2 historization
dbt run        # Build all models
dbt test       # Run all tests
```

---

## Current Status

| Component | Status |
|-----------|--------|
| Fake APIs (Google + Meta) | Done |
| dlt pipelines (Ads + Imports) | Done |
| Bronze layer | Done |
| Silver layer + SCD2 snapshots | Done |
| Gold layer (dims + fact) | Done |
| dbt tests — schema (62 tests) | Done |
| dbt tests — business rules (Ads) | Done |
| dbt tests — business rules (Imports) | Pending |
