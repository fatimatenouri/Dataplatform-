{{ config(
    unique_key='date || cast(campaign_id as varchar)',
    incremental_strategy='delete+insert'
) }}

SELECT
    i.date,
    i.campaign_id,
    c.campaign_name,
    c.campaign_sk,
    'google'                       AS platform,
    CAST(i.impressions AS INTEGER) AS impressions,
    CAST(i.clicks      AS INTEGER) AS clicks,
    CAST(i.spend       AS DOUBLE)  AS spend,
    CAST(i.conversions AS INTEGER) AS conversions
FROM {{ ref('bronze_google_insights') }} i

--join temporel : relie chaque insight à la bonne version de la campaign
LEFT JOIN {{ ref('dim_google_campaigns') }} c
    ON  i.campaign_id = c.campaign_nk
    AND CAST(i.date AS DATE) >= CAST(c.valid_from AS DATE)
    AND CAST(i.date AS DATE) <  CAST(c.valid_to AS DATE)
{% if is_incremental() %}
WHERE i.date > (SELECT MAX(date) FROM {{ this }})
{% endif %}