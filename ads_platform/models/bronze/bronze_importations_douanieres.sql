{{ config(materialized='view') }}

SELECT *
FROM read_parquet('{{ var("data_path") }}/output/importations_data/importations_douanieres/*.parquet')
