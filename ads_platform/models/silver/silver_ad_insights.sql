{{ config(
    materialized='incremental',
    unique_key='cast(date_id as varchar) || cast(campaign_id as varchar)',
    incremental_strategy='delete+insert'
) }}

SELECT
    CAST(STRFTIME(CAST(i.date AS DATE), '%Y%m%d') AS INTEGER) AS date_id,
    i.campaign_id,
    c.campaign_sk,
    CAST(i.impressions AS INTEGER) AS impressions,
    CAST(i.clicks      AS INTEGER) AS clicks,
    CAST(i.spend       AS DOUBLE)  AS spend,
    CAST(i.conversions AS INTEGER) AS conversions
FROM {{ ref('bronze_google_insights') }} i
LEFT JOIN {{ ref('dim_campaigns_scd2') }} c
    ON  i.campaign_id = c.campaign_nk
    AND c.platform    = 'google'
    AND CAST(i.date AS DATE) >= c.valid_from
    AND CAST(i.date AS DATE) <  c.valid_to
{% if is_incremental() %}
WHERE CAST(STRFTIME(CAST(i.date AS DATE), '%Y%m%d') AS INTEGER) > (SELECT MAX(date_id) FROM {{ this }})
{% endif %}

UNION ALL

SELECT
    CAST(STRFTIME(CAST(i.date AS DATE), '%Y%m%d') AS INTEGER) AS date_id,
    i.campaign_id,
    c.campaign_sk,
    CAST(i.impressions AS INTEGER) AS impressions,
    CAST(i.clicks      AS INTEGER) AS clicks,
    CAST(i.spend       AS DOUBLE)  AS spend,
    CAST(i.conversions AS INTEGER) AS conversions
FROM {{ ref('bronze_meta_insights') }} i
LEFT JOIN {{ ref('dim_campaigns_scd2') }} c
    ON  i.campaign_id = c.campaign_nk
    AND c.platform    = 'meta'
    AND CAST(i.date AS DATE) >= c.valid_from
    AND CAST(i.date AS DATE) <  c.valid_to
{% if is_incremental() %}
WHERE CAST(STRFTIME(CAST(i.date AS DATE), '%Y%m%d') AS INTEGER) > (SELECT MAX(date_id) FROM {{ this }})
{% endif %}
