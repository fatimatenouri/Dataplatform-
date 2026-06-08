-- bronze_google_insights.sql
-- Override uniquement ce qui diffère du défaut
{{ config(
    materialized='incremental',
    unique_key='date || cast(campaign_id as varchar)'
) }}

SELECT *
FROM read_parquet('{{ var("data_path") }}/output/all_ads_data/google_insights/*.parquet')

{% if is_incremental() %}
WHERE _dlt_load_id > (SELECT MAX(_dlt_load_id) FROM {{ this }})
{% endif %}