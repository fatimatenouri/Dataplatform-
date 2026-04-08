{{ config(
    materialized='incremental',
    unique_key='date || cast(campaign_id as varchar) || platform',
    incremental_strategy='delete+insert'
) }}

SELECT
    date,
    campaign_id,
    campaign_sk,
    campaign_name,
    platform,
    impressions,
    clicks,
    spend,
    conversions
FROM {{ ref('silver_ad_insights') }}
{% if is_incremental() %}
WHERE date > (SELECT MAX(date) FROM {{ this }})
{% endif %}
