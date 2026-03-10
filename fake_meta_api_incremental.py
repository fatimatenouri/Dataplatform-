from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from faker import Faker
from datetime import date, timedelta
import json, random

fake = Faker()

# ═══════════════════════════════════════════
#  1. DONNÉES STATIQUES (campaigns/adsets/ads)
#     Générées une seule fois au démarrage
# ═══════════════════════════════════════════

campaigns = []
for _ in range(5):
    campaigns.append({
        "campaign_id": str(random.randint(10**8, 10**9)),
        "name":        fake.bs().title(),
        "status":      random.choice(["ACTIVE", "PAUSED"]),
        "objective":   random.choice(["CONVERSIONS", "TRAFFIC", "AWARENESS"]),
    })

adsets = []
for campaign in campaigns:
    for _ in range(3):
        adsets.append({
            "adset_id":    str(random.randint(10**8, 10**9)),
            "campaign_id": campaign["campaign_id"],
            "name":        fake.catch_phrase(),
        })

ads = []
for adset in adsets:
    for _ in range(2):
        ads.append({
            "ad_id":       str(random.randint(10**8, 10**9)),
            "adset_id":    adset["adset_id"],
            "campaign_id": adset["campaign_id"],
            "name":        fake.catch_phrase(),
        })

print(f"Meta Ads : {len(campaigns)} campaigns / {len(adsets)} adsets / {len(ads)} ads")


# ═══════════════════════════════════════════
#  2. INSIGHTS DYNAMIQUES
#     Générés à chaque appel selon ?since=DATE
#     → nouvelles valeurs aléatoires à chaque fois
# ═══════════════════════════════════════════

def generate_insights(since: str) -> list:
    result  = []
    start   = date.fromisoformat(since)
    end     = date.today()
    current = start

    while current <= end:
        for ad in ads:
            impressions = random.randint(500, 50_000)
            clicks      = int(impressions * random.uniform(0.005, 0.06))
            result.append({
                "ad_id":       ad["ad_id"],
                "campaign_id": ad["campaign_id"],
                "date":        current.isoformat(),
                "impressions": impressions,
                "clicks":      clicks,
                "spend":       round(clicks * random.uniform(0.3, 4.0), 2),
                "conversions": int(clicks * random.uniform(0.02, 0.15)),
            })
        current += timedelta(days=1)

    return result


# ═══════════════════════════════════════════
#  3. SERVEUR HTTP
# ═══════════════════════════════════════════

STATIC_ROUTES = {
    "/campaigns": campaigns,
    "/adsets":    adsets,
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
            # Par défaut : les 30 derniers jours si pas de ?since=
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


print("Meta Ads API sur http://localhost:8000")
HTTPServer(("localhost", 8000), API).serve_forever()