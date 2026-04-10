import dlt
import pandas as pd
import os
from pathlib import Path

os.environ["DESTINATION__FILESYSTEM__BUCKET_URL"] = os.getenv("DATA_PATH", "C:/Users/hp/Downloads/dataplatform") + "/output"

EXCEL_PATH = Path(__file__).parent / "sources" / "MIFA MOTORS DEC 2025 (1).xlsx"


# write_disposition="replace" : le fichier mensuel contient les données du mois courant
# + corrections des mois précédents → il est la source de vérité complète à chaque livraison.
@dlt.resource(name="importations_douanieres", write_disposition="replace")
def importations_douanieres():
    df = pd.read_excel(EXCEL_PATH)
    yield df.to_dict(orient="records")


@dlt.source
def mifa_motors_source():
    return [importations_douanieres()]


pipeline = dlt.pipeline(
    pipeline_name="mifa_motors_platform",
    destination="filesystem",
    dataset_name="importations_data",
)

if __name__ == "__main__":
    load_info = pipeline.run(
        mifa_motors_source(),
        loader_file_format="parquet"
    )
    print(load_info)
