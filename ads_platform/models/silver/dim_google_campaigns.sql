{{ config(materialized='table') }}

SELECT
    dbt_scd_id                                 AS campaign_sk, --Clé artificielle unique générée pour chaque version
    campaign_id                                AS campaign_nk,
    name                                       AS campaign_name,
    status,
    budget,
    channel_type,
    'google'                                   AS platform,
    dbt_valid_from                             AS valid_from,
    COALESCE(dbt_valid_to, '9999-12-31'::DATE) AS valid_to,
    (dbt_valid_to IS NULL)                     AS is_current
FROM {{ ref('snapshot_google_campaigns') }}