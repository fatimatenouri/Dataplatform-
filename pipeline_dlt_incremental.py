import dlt
import requests
import os
from datetime import date, timedelta

os.environ["DESTINATION__FILESYSTEM__BUCKET_URL"] = os.getenv("DATA_PATH", "C:/Users/hp/Downloads/dataplatform") + "/output"

# ═══════════════════════════════════════════
#  SOURCE META ADS (port 8000)
# ═══════════════════════════════════════════

@dlt.resource(name="meta_campaigns", write_disposition="replace")
def meta_campaigns():
    yield requests.get("http://localhost:8000/campaigns").json()

@dlt.resource(name="meta_insights", write_disposition="append")
def meta_insights(
    updated_at=dlt.sources.incremental("date", initial_value="2026-03-27")
):
    since = updated_at.last_value  # dlt mémorise la dernière date chargée
    print(f"[META] Chargement depuis : {since}")
    yield requests.get(f"http://localhost:8000/insights?since={since}").json()

@dlt.source
def meta_ads_source():
    return [meta_campaigns(), meta_insights()]


# ═══════════════════════════════════════════
#  SOURCE GOOGLE ADS (port 8001)
# ═══════════════════════════════════════════

@dlt.resource(name="google_campaigns", write_disposition="replace")
def google_campaigns():
    yield requests.get("http://localhost:8001/campaigns").json()

@dlt.resource(name="google_insights", write_disposition="append")
def google_insights(
    updated_at=dlt.sources.incremental("date", initial_value="2026-03-27")
):
    since = updated_at.last_value
    print(f"[GOOGLE] Chargement depuis : {since}")
    yield requests.get(f"http://localhost:8001/insights?since={since}").json()

@dlt.source
def google_ads_source():
    return [google_campaigns(), google_insights()]


# ═══════════════════════════════════════════
#  PIPELINE
# ═══════════════════════════════════════════

pipeline = dlt.pipeline(
    pipeline_name="ads_platform",
    destination="filesystem",
    dataset_name="all_ads_data",
)

if __name__ == "__main__":
    load_info = pipeline.run(
        [meta_ads_source(), google_ads_source()],
        loader_file_format="parquet"
    )
    print(load_info)
