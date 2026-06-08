{{ config(materialized='table') }}

WITH base AS (
    SELECT
        fi.date_id,
        fi.pays_code,
        SUM(fi.valeur_mad) AS valeur_mad,
        SUM(fi.quantite)   AS quantite
    FROM {{ ref('fact_imports') }} fi
    GROUP BY fi.date_id, fi.pays_code
),

base_with_date AS (
    SELECT
        b.date_id,
        b.pays_code,
        b.valeur_mad,
        b.quantite,
        d.year,
        d.month
    FROM base b
    LEFT JOIN {{ ref('dim_date') }} d ON b.date_id = d.date_id
),

base_with_ytd AS (
    SELECT
        date_id,
        pays_code,
        valeur_mad,
        quantite,
        year,
        month,
        SUM(valeur_mad) OVER (
            PARTITION BY year, pays_code
            ORDER BY month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS valeur_ytd
    FROM base_with_date
),

base_with_n1 AS (
    SELECT
        b.date_id,
        b.pays_code,
        b.valeur_mad,
        b.quantite,
        b.year,
        b.month,
        b.valeur_ytd,
        n1.valeur_mad AS valeur_n1
    FROM base_with_ytd b
    LEFT JOIN {{ ref('dim_date') }} d_n1
        ON  d_n1.year  = b.year - 1
        AND d_n1.month = b.month
        AND d_n1.day   = 1
    LEFT JOIN base n1
        ON  n1.pays_code = b.pays_code
        AND n1.date_id   = d_n1.date_id
)

SELECT
    b.year,
    b.month,
    c.libelle_pays,
    b.valeur_mad,
    b.quantite,
    ROUND(b.valeur_mad / NULLIF(b.quantite, 0), 2)                                                           AS valeur_moy_unitaire,
    ROUND(b.valeur_ytd, 2)                                                                                    AS valeur_ytd,
    ROUND(b.valeur_n1, 2)                                                                                     AS valeur_n1,
    ROUND((b.valeur_mad - b.valeur_n1) / NULLIF(b.valeur_n1, 0) * 100, 2)                                    AS growth_pct,
    ROUND(b.valeur_mad / NULLIF(SUM(b.valeur_mad) OVER (PARTITION BY b.date_id), 0) * 100, 2)                AS market_share_pct,
    RANK() OVER (PARTITION BY b.date_id ORDER BY b.valeur_mad DESC)                                           AS rang_pays
FROM base_with_n1 b
LEFT JOIN {{ ref('dim_countries') }} c ON b.pays_code = c.pays_code
