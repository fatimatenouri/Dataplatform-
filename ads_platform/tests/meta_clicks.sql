-- TEST : les clics ne peuvent pas dépasser les impressions (Meta)
-- Règle métier : impossible de cliquer plus de fois qu'on a vu la pub
-- 0 ligne retournée = test PASSE 
-- Des lignes retournées = test ÉCHOUE 

select *
from {{ ref('silver_meta_insights') }}
where clicks > impressions
