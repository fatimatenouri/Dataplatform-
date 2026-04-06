{{ config(
    materialized='incremental',
    unique_key='sh || pays_code || CAST(date_id AS VARCHAR)',
    incremental_strategy='delete+insert'
) }}

SELECT
    s.import_sk,
    s.sh,
    s.pays_code,
    s.date_id,
    s.poids_kg,
    s.valeur_mad,
    s.quantite,
    s.is_corrected
FROM {{ ref('silver_importations_douanieres') }} s
LEFT JOIN {{ ref('dim_products') }}  p ON s.sh        = p.sh
LEFT JOIN {{ ref('dim_countries') }} c ON s.pays_code = c.pays_code
LEFT JOIN {{ ref('dim_date') }}      d ON s.date_id   = d.date_id
{% if is_incremental() %}
WHERE s.dbt_valid_from > (SELECT MAX(dbt_valid_from) FROM {{ this }})
{% endif %}
