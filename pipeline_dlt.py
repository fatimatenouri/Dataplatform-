import dlt
import requests
import os

os.environ["DESTINATION__FILESYSTEM__BUCKET_URL"] = "C:/Users/hp/Downloads/faker_API/output"

# ═══════════════════════════════════════════
#  SOURCE META ADS (port 8000)
# ═══════════════════════════════════════════

@dlt.resource(name="meta_campaigns")
def meta_campaigns():
    yield requests.get("http://localhost:8000/campaigns").json()

@dlt.resource(name="meta_insights")
def meta_insights():
    yield requests.get("http://localhost:8000/insights").json()

@dlt.source
def meta_ads_source():
    return [meta_campaigns(), meta_insights()]

# ═══════════════════════════════════════════
#  SOURCE GOOGLE ADS (port 8001)
# ═══════════════════════════════════════════

@dlt.resource(name="google_campaigns")
def google_campaigns():
    yield requests.get("http://localhost:8001/campaigns").json()

@dlt.resource(name="google_insights")
def google_insights():
    yield requests.get("http://localhost:8001/insights").json()

@dlt.source
def google_ads_source():
    return [google_campaigns(), google_insights()]

# ═══════════════════════════════════════════
#  PIPELINE — centralise les 2 sources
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