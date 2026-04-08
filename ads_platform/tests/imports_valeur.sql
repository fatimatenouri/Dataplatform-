-- TEST : la valeur en MAD ne peut pas être négative
-- Règle métier : une valeur douanière ne peut pas être négative
-- 0 ligne retournée = test PASSE
-- Des lignes retournées = test ÉCHOUE

SELECT *
FROM {{ ref('silver_importations_douanieres') }}
WHERE valeur_mad < 0
