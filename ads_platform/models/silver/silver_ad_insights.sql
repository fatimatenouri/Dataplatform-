{{ config(
    materialized='incremental',
    unique_key='date || cast(campaign_id as varchar) || platform',
    incremental_strategy='delete+insert'
) }}

SELECT
    i.date,
    i.campaign_id,
    c.campaign_sk,
    c.campaign_name,
    'google'                       AS platform,
    CAST(i.impressions AS INTEGER) AS impressions,
    CAST(i.clicks      AS INTEGER) AS clicks,
    CAST(i.spend       AS DOUBLE)  AS spend,
    CAST(i.conversions AS INTEGER) AS conversions
FROM {{ ref('bronze_google_insights') }} i
LEFT JOIN {{ ref('dim_campaigns_scd2') }} c
    ON  i.campaign_id = c.campaign_nk
    AND c.platform = 'google'
    AND CAST(i.date AS DATE) >= CAST(c.valid_from AS DATE)
    AND CAST(i.date AS DATE) <  CAST(c.valid_to   AS DATE)
{% if is_incremental() %}
WHERE i.date > (SELECT MAX(date) FROM {{ this }} WHERE platform = 'google')
{% endif %}

UNION ALL

SELECT
    i.date,
    i.campaign_id,
    c.campaign_sk,
    c.campaign_name,
    'meta'                         AS platform,
    CAST(i.impressions AS INTEGER) AS impressions,
    CAST(i.clicks      AS INTEGER) AS clicks,
    CAST(i.spend       AS DOUBLE)  AS spend,
    CAST(i.conversions AS INTEGER) AS conversions
FROM {{ ref('bronze_meta_insights') }} i
LEFT JOIN {{ ref('dim_campaigns_scd2') }} c
    ON  i.campaign_id = c.campaign_nk
    AND c.platform = 'meta'
    AND CAST(i.date AS DATE) >= CAST(c.valid_from AS DATE)
    AND CAST(i.date AS DATE) <  CAST(c.valid_to   AS DATE)
{% if is_incremental() %}
WHERE i.date > (SELECT MAX(date) FROM {{ this }} WHERE platform = 'meta')
{% endif %}
