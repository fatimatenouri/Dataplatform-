{% snapshot snap_importations_douanieres %}

{{
    config(
        target_schema='snapshots',
        unique_key="MOIS || '-' || ANNEE || '-' || SH || '-' || PAYS || '-' || SENS",
        strategy='check',
        check_cols='all',
    )
}}

SELECT * FROM {{ ref('bronze_importations_douanieres') }}

{% endsnapshot %}
