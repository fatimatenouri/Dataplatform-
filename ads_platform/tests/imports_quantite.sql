-- TEST : la quantité ne peut pas être négative
-- Règle métier : une quantité importée ne peut pas être négative
-- 0 ligne retournée = test PASSE
-- Des lignes retournées = test ÉCHOUE

SELECT *
FROM {{ ref('silver_importations_douanieres') }}
WHERE quantite < 0
