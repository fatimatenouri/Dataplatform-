-- TEST : les clics ne peuvent pas dépasser les impressions (Google + Meta)
-- Règle métier : impossible de cliquer plus de fois qu'on a vu la pub
-- 0 ligne retournée = test PASSE
-- Des lignes retournées = test ÉCHOUE

SELECT *
FROM {{ ref('silver_ad_insights') }}
WHERE clicks > impressions
