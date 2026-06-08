{{ config(materialized='table') }}

WITH base AS (
    SELECT
        fi.date_id,
        COALESCE(p.cylindree, 'Autre') AS cylindree,
        SUM(fi.valeur_mad)           AS valeur_mad,
        SUM(fi.quantite)             AS quantite,
        COUNT(DISTINCT fi.sh)        AS nb_produits_distincts,
        COUNT(DISTINCT fi.pays_code) AS nb_pays_fournisseurs
    FROM {{ ref('fact_imports') }} fi
    LEFT JOIN {{ ref('dim_products') }} p ON fi.sh = p.sh
    GROUP BY fi.date_id, p.cylindree
),

base_with_date AS (
    SELECT
        b.date_id,
        b.cylindree,
        b.valeur_mad,
        b.quantite,
        b.nb_produits_distincts,
        b.nb_pays_fournisseurs,
        d.year,
        d.month
    FROM base b
    LEFT JOIN {{ ref('dim_date') }} d ON b.date_id = d.date_id
),

base_with_ytd AS (
    SELECT
        date_id,
        cylindree,
        valeur_mad,
        quantite,
        nb_produits_distincts,
        nb_pays_fournisseurs,
        year,
        month,
        SUM(valeur_mad) OVER (
            PARTITION BY year, cylindree
            ORDER BY month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS valeur_ytd
    FROM base_with_date
),

base_with_n1 AS (
    SELECT
        b.date_id,
        b.cylindree,
        b.valeur_mad,
        b.quantite,
        b.nb_produits_distincts,
        b.nb_pays_fournisseurs,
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
        ON  n1.cylindree = b.cylindree
        AND n1.date_id   = d_n1.date_id
)

SELECT
    year,
    month,
    cylindree,
    nb_produits_distincts,
    nb_pays_fournisseurs,
    valeur_mad,
    quantite,
    ROUND(valeur_mad / NULLIF(quantite, 0), 2)                                                           AS valeur_moy_unitaire,
    ROUND(valeur_ytd, 2)                                                                                  AS valeur_ytd,
    ROUND(valeur_n1, 2)                                                                                   AS valeur_n1,
    ROUND((valeur_mad - valeur_n1) / NULLIF(valeur_n1, 0) * 100, 2)                                      AS growth_pct,
    ROUND(valeur_mad / NULLIF(SUM(valeur_mad) OVER (PARTITION BY date_id), 0) * 100, 2)                  AS segment_share_pct,
    RANK() OVER (PARTITION BY date_id ORDER BY valeur_mad DESC)                                           AS rang_segment
FROM base_with_n1
