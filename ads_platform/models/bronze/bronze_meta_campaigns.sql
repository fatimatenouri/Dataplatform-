SELECT *
FROM read_parquet('{{ var("data_path") }}/output/all_ads_data/meta_campaigns/*.parquet')