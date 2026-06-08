{% snapshot snapshot_meta_campaigns %}

-- snapshots : detecte le changement et gère l'historique automatiquement, À chaque exécution il compare l'état actuel avec le précédent, ferme l'ancienne ligne et insère une nouvelle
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
    objective,
    start_date
FROM {{ ref('bronze_meta_campaigns') }}

{% endsnapshot %}