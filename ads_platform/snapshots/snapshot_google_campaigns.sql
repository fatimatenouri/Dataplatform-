{% snapshot snapshot_google_campaigns %}

-- snapshots : detecte le changement et historique automatiquement
{{
  config(
    target_schema='snapshots',
    unique_key='campaign_id',
    strategy='check',
    check_cols='all'
  )
}}

SELECT
    campaign_id,
    name,
    status,
    budget,
    channel_type,
    start_date
FROM {{ ref('bronze_google_campaigns') }}

{% endsnapshot %}