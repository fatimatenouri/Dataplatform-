{{ config(
    materialized='incremental',
    unique_key='cast(date_id as varchar) || campaign_name || platform',
    incremental_strategy='delete+insert'
) }}

SELECT
    f.date_id,
    dd.date,
    dd.year,
    dd.month,
    dd.day,
    dd.quarter,
    dd.week,
    dd.day_name,
    dd.month_name,
    d.campaign_name,
    d.platform,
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

FROM {{ ref('silver_ad_insights') }} f
LEFT JOIN {{ ref('dim_campaigns') }} d
    ON  f.campaign_sk = d.campaign_sk
LEFT JOIN {{ ref('dim_date') }} dd
    ON  f.date_id = dd.date_id

{% if is_incremental() %}
WHERE f.date_id > (SELECT MAX(date_id) FROM {{ this }})
{% endif %}

GROUP BY
    f.date_id,
    dd.date,
    dd.year,
    dd.month,
    dd.day,
    dd.quarter,
    dd.week,
    dd.day_name,
    dd.month_name,
    d.campaign_name,
    d.platform,
    d.campaign_type,
    d.status
