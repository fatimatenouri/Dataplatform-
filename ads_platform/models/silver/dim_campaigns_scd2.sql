{{ config(materialized='table') }}

SELECT
    dbt_scd_id                                 AS campaign_sk,
    campaign_id                                AS campaign_nk,
    name                                       AS campaign_name,
    status,
    channel_type                               AS campaign_type,
    'google'                                   AS platform,
    dbt_valid_from                             AS valid_from,
    COALESCE(dbt_valid_to, '9999-12-31'::DATE) AS valid_to,
    (dbt_valid_to IS NULL)                     AS is_current
FROM {{ ref('snapshot_google_campaigns') }}

UNION ALL

SELECT
    dbt_scd_id                                 AS campaign_sk,
    campaign_id                                AS campaign_nk,
    name                                       AS campaign_name,
    status,
    objective                                  AS campaign_type,
    'meta'                                     AS platform,
    dbt_valid_from                             AS valid_from,
    COALESCE(dbt_valid_to, '9999-12-31'::DATE) AS valid_to,
    (dbt_valid_to IS NULL)                     AS is_current
FROM {{ ref('snapshot_meta_campaigns') }}
