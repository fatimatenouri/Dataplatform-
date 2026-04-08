-- TEST : le poids en kg ne peut pas être négatif
-- Règle métier : un poids douanier ne peut pas être négatif
-- 0 ligne retournée = test PASSE
-- Des lignes retournées = test ÉCHOUE

SELECT *
FROM {{ ref('silver_importations_douanieres') }}
WHERE poids_kg < 0
