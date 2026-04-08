{{ config(
    materialized='incremental',
    unique_key='date || cast(campaign_sk as varchar) || platform',
    incremental_strategy='delete+insert'
) }}

SELECT
    f.date,
    f.campaign_sk,
    f.campaign_name,
    f.platform,
    d.campaign_type,
    d.status,

    SUM(f.impressions)                                          AS impressions,
    SUM(f.clicks)                                              AS clicks,
    SUM(f.spend)                                               AS spend,
    SUM(f.conversions)                                         AS conversions,

    ROUND(
        CASE WHEN SUM(f.impressions) > 0
             THEN SUM(f.clicks) * 100.0 / SUM(f.impressions)
             ELSE NULL END,
        2
    )                                                          AS ctr,

    ROUND(
        CASE WHEN SUM(f.clicks) > 0
             THEN SUM(f.spend) / SUM(f.clicks)
             ELSE NULL END,
        4
    )                                                          AS cpc,

    ROUND(
        CASE WHEN SUM(f.conversions) > 0
             THEN SUM(f.spend) / SUM(f.conversions)
             ELSE NULL END,
        4
    )                                                          AS cpa

FROM {{ ref('fact_ad_performance') }} f
LEFT JOIN {{ ref('dim_campaigns') }} d
    ON f.campaign_sk = d.campaign_sk

{% if is_incremental() %}
WHERE f.date > (SELECT MAX(date) FROM {{ this }})
{% endif %}

GROUP BY
    f.date,
    f.campaign_sk,
    f.campaign_name,
    f.platform,
    d.campaign_type,
    d.status
