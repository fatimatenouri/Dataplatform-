{{ config(materialized='table') }}

WITH base AS (
    SELECT
        fi.date_id,
        fi.sh,
        fi.pays_code,
        SUM(fi.valeur_mad) AS valeur_mad,
        SUM(fi.quantite)   AS quantite,
        SUM(fi.poids_kg)   AS poids_kg
    FROM {{ ref('fact_imports') }} fi
    GROUP BY fi.date_id, fi.sh, fi.pays_code
),

base_with_date AS (
    SELECT
        b.date_id,
        b.sh,
        b.pays_code,
        b.valeur_mad,
        b.quantite,
        b.poids_kg,
        d.year,
        d.month
    FROM base b
    LEFT JOIN {{ ref('dim_date') }} d ON b.date_id = d.date_id
),

base_with_segment AS (
    SELECT
        b.date_id,
        b.sh,
        b.pays_code,
        b.valeur_mad,
        b.quantite,
        b.poids_kg,
        b.year,
        b.month,
        p.designation,
        COALESCE(p.cylindree, 'Autre') AS cylindree
    FROM base_with_date b
    LEFT JOIN {{ ref('dim_products') }} p ON b.sh = p.sh
),

base_with_ytd AS (
    SELECT
        date_id,
        sh,
        pays_code,
        valeur_mad,
        quantite,
        poids_kg,
        year,
        month,
        designation,
        cylindree,
        SUM(valeur_mad) OVER (
            PARTITION BY year, sh, pays_code
            ORDER BY month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS valeur_ytd
    FROM base_with_segment
),

base_with_n1 AS (
    SELECT
        b.date_id,
        b.sh,
        b.pays_code,
        b.valeur_mad,
        b.quantite,
        b.poids_kg,
        b.year,
        b.month,
        b.designation,
        b.cylindree,
        b.valeur_ytd,
        n1.valeur_mad AS valeur_n1
    FROM base_with_ytd b
    LEFT JOIN {{ ref('dim_date') }} d_n1
        ON  d_n1.year  = b.year - 1
        AND d_n1.month = b.month
        AND d_n1.day   = 1
    LEFT JOIN base n1
        ON  n1.sh        = b.sh
        AND n1.pays_code = b.pays_code
        AND n1.date_id   = d_n1.date_id
)

SELECT
    b.year,
    b.month,
    b.designation,
    c.libelle_pays,
    b.valeur_mad,
    b.quantite,
    b.poids_kg,
    ROUND(b.valeur_mad / NULLIF(b.quantite, 0), 2)                                                                        AS valeur_moy_unitaire,
    ROUND(b.valeur_ytd, 2)                                                                                                AS valeur_ytd,
    ROUND(b.valeur_n1, 2)                                                                                                 AS valeur_n1,
    ROUND((b.valeur_mad - b.valeur_n1) / NULLIF(b.valeur_n1, 0) * 100, 2)                                                AS growth_pct,
    ROUND(b.valeur_mad / NULLIF(SUM(b.valeur_mad) OVER (PARTITION BY b.date_id, b.cylindree), 0) * 100, 2)               AS part_dans_segment
FROM base_with_n1 b
LEFT JOIN {{ ref('dim_countries') }} c ON b.pays_code = c.pays_code
