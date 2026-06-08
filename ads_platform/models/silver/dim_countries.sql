{{ config(materialized='table') }}

SELECT DISTINCT
    pays_code,
    libelle_pays
FROM {{ ref('silver_importations_douanieres') }}
