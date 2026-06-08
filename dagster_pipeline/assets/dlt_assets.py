import sys
from pathlib import Path
from dagster import asset, AssetExecutionContext

# Ajoute la racine du projet à sys.path pour pouvoir importer
# les fichiers pipeline_dlt_*.py existants
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@asset(compute_kind="dlt", group_name="ingestion")
def dlt_ads(context: AssetExecutionContext):
    """Ingère les données Google Ads et Meta Ads via dlt → Parquet."""
    from pipeline_dlt_incremental import pipeline, meta_ads_source, google_ads_source

    load_info = pipeline.run(
        [meta_ads_source(), google_ads_source()],
        loader_file_format="parquet",
    )
    context.log.info(str(load_info))


@asset(compute_kind="dlt", group_name="ingestion")
def dlt_imports(context: AssetExecutionContext):
    """Ingère les données douanières MIFA Motors via dlt → Parquet."""
    from pipeline_dlt_imports import pipeline, mifa_motors_source

    load_info = pipeline.run(
        mifa_motors_source(),
        loader_file_format="parquet",
    )
    context.log.info(str(load_info))
