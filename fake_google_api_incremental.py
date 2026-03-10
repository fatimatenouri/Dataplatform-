from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from faker import Faker
from datetime import date, timedelta
import json, random

fake = Faker()

campaigns = []
for _ in range(5):
    campaigns.append({
        "campaign_id":  str(random.randint(10**8, 10**9)),
        "name":         fake.bs().title(),
        "status":       random.choice(["ENABLED", "PAUSED"]),
        "channel_type": random.choice(["SEARCH", "DISPLAY", "VIDEO", "SHOPPING"]),
        "budget":       round(random.uniform(10, 1000), 2),
    })

adgroups = []
for campaign in campaigns:
    for _ in range(3):
        adgroups.append({
            "adgroup_id":  str(random.randint(10**8, 10**9)),
            "campaign_id": campaign["campaign_id"],
            "name":        fake.catch_phrase(),
            "status":      random.choice(["ENABLED", "PAUSED"]),
            "cpc_bid":     round(random.uniform(0.5, 10.0), 2),
        })

ads = []
for adgroup in adgroups:
    for _ in range(2):
        ads.append({
            "ad_id":       str(random.randint(10**8, 10**9)),
            "adgroup_id":  adgroup["adgroup_id"],
            "campaign_id": adgroup["campaign_id"],
            "headline":    fake.catch_phrase(),
            "description": fake.sentence(nb_words=10),
            "status":      random.choice(["ENABLED", "PAUSED"]),
        })

print(f"Google Ads : {len(campaigns)} campaigns / {len(adgroups)} adgroups / {len(ads)} ads")


def generate_insights(since: str) -> list:
    result  = []
    start   = date.fromisoformat(since)
    end     = date.today()
    current = start

    while current <= end:
        for ad in ads:
            impressions = random.randint(500, 50_000)
            clicks      = int(impressions * random.uniform(0.01, 0.08))
            result.append({
                "ad_id":                   ad["ad_id"],
                "campaign_id":             ad["campaign_id"],
                "date":                    current.isoformat(),
                "impressions":             impressions,
                "clicks":                  clicks,
                "spend":                   round(clicks * random.uniform(0.5, 8.0), 2),
                "conversions":             int(clicks * random.uniform(0.02, 0.15)),
                "quality_score":           random.randint(1, 10),
                "search_impression_share": round(random.uniform(0.1, 1.0), 2),
            })
        current += timedelta(days=1)

    return result


STATIC_ROUTES = {
    "/campaigns": campaigns,
    "/adgroups":  adgroups,
    "/ads":       ads,
}

class API(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        path   = parsed.path
        params = parse_qs(parsed.query)

        if path in STATIC_ROUTES:
            self._send_json(STATIC_ROUTES[path])
            return

        if path == "/insights":
            default_since = (date.today() - timedelta(days=30)).isoformat()
            since = params.get("since", [default_since])[0]
            data  = generate_insights(since)
            print(f"→ /insights?since={since} : {len(data)} lignes")
            self._send_json(data)
            return

        self.send_response(404)
        self.end_headers()

    def _send_json(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


print("Google Ads API sur http://localhost:8001")
HTTPServer(("localhost", 8001), API).serve_forever()