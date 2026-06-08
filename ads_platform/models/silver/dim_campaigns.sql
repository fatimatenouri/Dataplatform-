{{ config(materialized='table') }}

SELECT
    campaign_sk,
    campaign_nk,
    campaign_name,
    status,
    campaign_type,
    platform
FROM {{ ref('dim_campaigns_scd2') }}
WHERE is_current = TRUE
