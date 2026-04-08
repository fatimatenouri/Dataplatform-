-- TEST : spend ne doit jamais être négatif (Google + Meta)
-- Règle métier : une dépense publicitaire ne peut pas être négative
-- 0 ligne retournée = test PASSE
-- Des lignes retournées = test ÉCHOUE

SELECT *
FROM {{ ref('silver_ad_insights') }}
WHERE spend < 0
