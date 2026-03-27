-- TEST : spend ne doit jamais être négatif (Meta)
-- Règle métier : une dépense publicitaire ne peut pas être négative
-- 0 ligne retournée = test PASSE 
-- Des lignes retournées = test ÉCHOUE 

select *
from {{ ref('silver_meta_insights') }}
where spend < 0
