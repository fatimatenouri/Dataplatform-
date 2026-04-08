{{ config(materialized='table') }}

SELECT
    campaign_sk,
    campaign_nk,
    campaign_name,
    status,
    channel_type AS campaign_type,
    platform
FROM {{ ref('dim_google_campaigns') }}
WHERE is_current = TRUE

UNION ALL

SELECT
    campaign_sk,
    campaign_nk,
    campaign_name,
    status,
    objective    AS campaign_type,
    platform
FROM {{ ref('dim_meta_campaigns') }}
WHERE is_current = TRUE
