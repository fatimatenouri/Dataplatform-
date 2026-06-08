from dagster import Definitions
from dagster_pipeline.assets.dlt_assets import dlt_ads, dlt_imports
from dagster_pipeline.assets.dbt_assets import dbt_transformations

defs = Definitions(
    assets=[dlt_ads, dlt_imports, dbt_transformations],
)
