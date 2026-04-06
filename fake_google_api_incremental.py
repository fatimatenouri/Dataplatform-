from http.server import ThreadingHTTPServer as HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from faker import Faker
from datetime import date, timedelta
import json, random, os

MAX_DAYS = int(os.getenv("FAKE_API_MAX_DAYS", "2"))

fake = Faker()

'''campaigns = []
for _ in range(5):
    campaigns.append({
        "campaign_id":  str(random.randint(10**8, 10**9)),
        "name":         fake.bs().title(),
        "status":       random.choice(["ENABLED", "PAUSED"]),
        "channel_type": random.choice(["SEARCH", "DISPLAY", "VIDEO", "SHOPPING"]),
        "budget":       round(random.uniform(10, 1000), 2),
    })'''

campaigns = [
    {"campaign_id": "111111111", "name": "Promo Été", "status": "ENABLED", "channel_type": "SEARCH", "budget": 500.00},
    {"campaign_id": "222222222", "name": "Black Friday", "status": "ENABLED", "channel_type": "DISPLAY", "budget": 300.00},
    {"campaign_id": "333333333", "name": "Noël 2026", "status": "ENABLED", "channel_type": "VIDEO", "budget": 800.00},
    {"campaign_id": "444444444", "name": "Rentrée", "status": "PAUSED", "channel_type": "SHOPPING", "budget": 200.00},
    {"campaign_id": "555555555", "name": "Soldes Hiver", "status": "ENABLED", "channel_type": "SEARCH", "budget": 650.00},
]

# Trouver et modifier la campagne 
'''for c in campaigns:
    if c["campaign_id"] == "111111111":
        c["status"] = "ENABLED"
        c["budget"] = 1200.00'''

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
    end     = date.today()
    start   = max(date.fromisoformat(since), end - timedelta(days=MAX_DAYS))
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
            default_since = (date.today() - timedelta(days=MAX_DAYS)).isoformat()
            since = params.get("since", [default_since])[0]
            data  = generate_insights(since)
            self._send_json(data)
            return

        self.send_response(404)
        self.end_headers()

    def _send_json(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


print("Google Ads API sur http://localhost:8001")
HTTPServer(("localhost", 8001), API).serve_forever()