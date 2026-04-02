{{ config(materialized='view') }}

SELECT *
FROM read_parquet('C:/Users/hp/Downloads/faker_API/output/importations_data/importations_douanieres/*.parquet')
