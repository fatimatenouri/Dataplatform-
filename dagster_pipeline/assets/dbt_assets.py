from pathlib import Path
from dagster import AssetExecutionContext, asset
from dbt.cli.main import dbtRunner

DBT_PROJECT_DIR = Path(__file__).resolve().parent.parent.parent / "ads_platform"


@asset(
    deps=["dlt_ads", "dlt_imports"],
    compute_kind="dbt",
    group_name="transformation",
)
def dbt_transformations(context: AssetExecutionContext):
    """Execute les snapshots puis tous les modeles dbt (silver + gold)."""
    runner = dbtRunner()
    for cmd in [["snapshot"], ["build"]]:
        result = runner.invoke(cmd + ["--project-dir", str(DBT_PROJECT_DIR)])
        if result.exception:
            raise result.exception
        context.log.info(f"dbt {cmd[0]} termine avec succes")
