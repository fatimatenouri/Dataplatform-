{{ config(materialized='table') }}

SELECT
    dbt_scd_id                                                                      AS import_sk,
    CAST(mois   AS INTEGER)                                                         AS mois,
    CAST(annee  AS INTEGER)                                                         AS annee,
    CAST(STRFTIME('%Y%m%d', MAKE_DATE(CAST(annee AS INTEGER), CAST(mois AS INTEGER), 1)) AS INTEGER) AS date_id,
    CAST(sh AS VARCHAR)                                                             AS sh,
    libelle_sh,
    pays                                                                            AS pays_code,
    libelle_pays,
    CAST(poids  AS DOUBLE)                                                          AS poids_kg,
    CAST(valeur AS DOUBLE)                                                          AS valeur_mad,
    CAST(qtt    AS INTEGER)                                                         AS quantite,
    (dbt_valid_from > MAKE_DATE(CAST(annee AS INTEGER), CAST(mois AS INTEGER), 1)) AS is_corrected,
    dbt_valid_from,
    dbt_valid_to
FROM {{ ref('snap_importations_douanieres') }}
WHERE dbt_valid_to IS NULL
