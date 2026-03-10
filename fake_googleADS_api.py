from http.server import HTTPServer, BaseHTTPRequestHandler
from faker import Faker
from datetime import date, timedelta
import json, random

fake = Faker()

# ═══════════════════════════════════════════
#  1. DONNÉES GOOGLE ADS
# ═══════════════════════════════════════════

campaigns = []
for _ in range(5):
    cid = str(random.randint(10**8, 10**9))
    campaigns.append({
        "campaign_id":   cid,
        "name":          fake.bs().title(),
        "status":        random.choice(["ENABLED", "PAUSED"]),        # Google dit ENABLED pas ACTIVE
        "channel_type":  random.choice(["SEARCH", "DISPLAY", "VIDEO", "SHOPPING"]),
        "budget":        round(random.uniform(10, 1000), 2),
    })

adgroups = []                                                          # Google dit "adgroup" pas "adset"
for campaign in campaigns:
    for _ in range(3):
        gid = str(random.randint(10**8, 10**9))
        adgroups.append({
            "adgroup_id":  gid,
            "campaign_id": campaign["campaign_id"],
            "name":        fake.catch_phrase(),
            "status":      random.choice(["ENABLED", "PAUSED"]),
            "cpc_bid":     round(random.uniform(0.5, 10.0), 2),
        })

ads = []
for adgroup in adgroups:
    for _ in range(2):
        ad_id = str(random.randint(10**8, 10**9))
        ads.append({
            "ad_id":       ad_id,
            "adgroup_id":  adgroup["adgroup_id"],
            "campaign_id": adgroup["campaign_id"],
            "headline":    fake.catch_phrase(),
            "description": fake.sentence(nb_words=10),
            "status":      random.choice(["ENABLED", "PAUSED"]),
        })

insights = []
for ad in ads:
    for day in range(30):
        impressions  = random.randint(500, 50_000)
        clicks       = int(impressions * random.uniform(0.01, 0.08))
        spend        = round(clicks * random.uniform(0.5, 8.0), 2)
        conversions  = int(clicks * random.uniform(0.02, 0.15))

        insights.append({
            "ad_id":                    ad["ad_id"],
            "campaign_id":              ad["campaign_id"],
            "date":                     (date.today() - timedelta(days=30 - day)).isoformat(),
            "impressions":              impressions,
            "clicks":                   clicks,
            "spend":                    spend,
            "conversions":              conversions,
            "quality_score":            random.randint(1, 10),         # ← spécifique à Google
            "search_impression_share":  round(random.uniform(0.1, 1.0), 2),  # ← spécifique à Google
        })

print(f"Google Ads : {len(campaigns)} campaigns / {len(adgroups)} adgroups / {len(ads)} ads / {len(insights)} insights")

# ═══════════════════════════════════════════
#  2. SERVEUR sur le PORT 8001
# ═══════════════════════════════════════════

ROUTES = {
    "/campaigns": campaigns,
    "/adgroups":  adgroups,
    "/ads":       ads,
    "/insights":  insights,
}

class API(BaseHTTPRequestHandler):
    def do_GET(self):
        data = ROUTES.get(self.path)
        if data:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        print(f"→ {self.path}")

# ═══════════════════════════════════════════
#  3. DÉMARRAGE sur 8001
# ═══════════════════════════════════════════

print("Fake Google Ads API sur http://localhost:8001")
HTTPServer(("localhost", 8001), API).serve_forever()