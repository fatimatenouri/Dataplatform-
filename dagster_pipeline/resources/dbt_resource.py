import sys
from pathlib import Path
from dbt.cli.main import dbtRunner
from dagster_dbt import DbtCliResource, DbtProject

# Chemin absolu vers le dossier du projet dbt
DBT_PROJECT_DIR = Path(__file__).resolve().parent.parent.parent / "ads_platform"

# Sur Windows, dbt.exe a un venv hardcode. On appelle dbt via dbtRunner (API Python).
# Genere target/manifest.json
dbtRunner().invoke(["parse", "--project-dir", str(DBT_PROJECT_DIR)])

# DbtProject pointe vers le manifest genere
dbt_project = DbtProject(project_dir=DBT_PROJECT_DIR)

# DBT_EXECUTABLE pointe vers le .exe mais on ne s'en sert que pour DbtCliResource
# On garde le chemin complet pour les runs Dagster
DBT_EXECUTABLE = str(Path(sys.executable).parent / "dbt")

dbt_resource = DbtCliResource(
    project_dir=str(DBT_PROJECT_DIR),
    dbt_executable=DBT_EXECUTABLE,
)
