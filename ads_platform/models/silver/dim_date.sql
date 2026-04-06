{{ config(materialized='table') }}

SELECT
    annee * 100 + mois          AS date_id,
    annee,
    mois
FROM (
    SELECT
        CAST(ANNEE AS INTEGER) AS annee,
        CAST(MOIS  AS INTEGER) AS mois
    FROM generate_series(2020, 2030) AS t(ANNEE)
    CROSS JOIN generate_series(1, 12) AS m(MOIS)
)
ORDER BY date_id
