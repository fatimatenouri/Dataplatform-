import sys
from pathlib import Path
from dagster_dbt import DbtCliResource, DbtProject

# Chemin absolu vers le dossier du projet dbt
DBT_PROJECT_DIR = Path(__file__).resolve().parent.parent.parent / "ads_platform"

# Chemin vers l'exécutable dbt dans le même venv que Python
# Sur Windows : venv/Scripts/dbt.exe
DBT_EXECUTABLE = Path(sys.executable).parent / "dbt"

# DbtProject dit à Dagster où se trouve le projet dbt
# prepare_if_dev() lance "dbt parse" pour générer target/manifest.json
dbt_project = DbtProject(project_dir=DBT_PROJECT_DIR)
dbt_project.prepare_if_dev()

# DbtCliResource est l'objet que les assets utilisent pour lancer dbt
dbt_resource = DbtCliResource(
    project_dir=dbt_project,
    dbt_executable=str(DBT_EXECUTABLE),
)
