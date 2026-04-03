{{ config(materialized='view') }}

SELECT *
FROM read_parquet('C:/Users/hp/Downloads/dataplatform/output/importations_data/importations_douanieres/*.parquet')
