from http.server import ThreadingHTTPServer as HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from faker import Faker
from datetime import date, timedelta
import json, random, os

MAX_DAYS = int(os.getenv("FAKE_API_MAX_DAYS", "2"))

fake = Faker()

# ═══════════════════════════════════════════
#  1. DONNÉES STATIQUES (campaigns/adsets/ads)
#     Générées une seule fois au démarrage
# ═══════════════════════════════════════════

'''campaigns = []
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
'''

campaigns = [
    {"campaign_id": "611111111", "name": "Promo Été Meta",    "status": "ACTIVE",  "objective": "CONVERSIONS", "start_date": "2026-01-01"},
    {"campaign_id": "622222222", "name": "Black Friday Meta", "status": "PAUSED",  "objective": "TRAFFIC",     "start_date": "2026-01-15"},
    {"campaign_id": "633333333", "name": "Noël 2026 Meta",    "status": "ACTIVE",  "objective": "AWARENESS",   "start_date": "2026-02-01"},
    {"campaign_id": "644444444", "name": "Rentrée Meta",      "status": "PAUSED",  "objective": "CONVERSIONS", "start_date": "2026-02-15"},
    {"campaign_id": "655555555", "name": "Soldes Hiver Meta", "status": "ACTIVE",  "objective": "TRAFFIC",     "start_date": "2026-03-01"},
]

adsets = [
    {"adset_id": "711111111", "campaign_id": "611111111", "name": "Adset Promo Été 1"},
    {"adset_id": "711111112", "campaign_id": "611111111", "name": "Adset Promo Été 2"},
    {"adset_id": "711111113", "campaign_id": "611111111", "name": "Adset Promo Été 3"},
    {"adset_id": "722222221", "campaign_id": "622222222", "name": "Adset Black Friday 1"},
    {"adset_id": "722222222", "campaign_id": "622222222", "name": "Adset Black Friday 2"},
    {"adset_id": "722222223", "campaign_id": "622222222", "name": "Adset Black Friday 3"},
    {"adset_id": "733333331", "campaign_id": "633333333", "name": "Adset Noël 1"},
    {"adset_id": "733333332", "campaign_id": "633333333", "name": "Adset Noël 2"},
    {"adset_id": "733333333", "campaign_id": "633333333", "name": "Adset Noël 3"},
    {"adset_id": "744444441", "campaign_id": "644444444", "name": "Adset Rentrée 1"},
    {"adset_id": "744444442", "campaign_id": "644444444", "name": "Adset Rentrée 2"},
    {"adset_id": "744444443", "campaign_id": "644444444", "name": "Adset Rentrée 3"},
    {"adset_id": "755555551", "campaign_id": "655555555", "name": "Adset Soldes 1"},
    {"adset_id": "755555552", "campaign_id": "655555555", "name": "Adset Soldes 2"},
    {"adset_id": "755555553", "campaign_id": "655555555", "name": "Adset Soldes 3"},
]

ads = [
    {"ad_id": "811111111", "adset_id": "711111111", "campaign_id": "611111111", "name": "Ad Promo Été 1-1"},
    {"ad_id": "811111112", "adset_id": "711111111", "campaign_id": "611111111", "name": "Ad Promo Été 1-2"},
    {"ad_id": "811111113", "adset_id": "711111112", "campaign_id": "611111111", "name": "Ad Promo Été 2-1"},
    {"ad_id": "811111114", "adset_id": "711111112", "campaign_id": "611111111", "name": "Ad Promo Été 2-2"},
    {"ad_id": "811111115", "adset_id": "711111113", "campaign_id": "611111111", "name": "Ad Promo Été 2-3"},
    {"ad_id": "811111116", "adset_id": "711111113", "campaign_id": "611111111", "name": "Ad Promo Été 3-1"},
    {"ad_id": "822222221", "adset_id": "722222221", "campaign_id": "622222222", "name": "Ad Black Friday 1-1"},
    {"ad_id": "822222222", "adset_id": "722222221", "campaign_id": "622222222", "name": "Ad Black Friday 1-2"},
    {"ad_id": "822222223", "adset_id": "722222222", "campaign_id": "622222222", "name": "Ad Black Friday 2-1"},
    {"ad_id": "822222224", "adset_id": "722222222", "campaign_id": "622222222", "name": "Ad Black Friday 2-2"},
    {"ad_id": "822222225", "adset_id": "722222223", "campaign_id": "622222222", "name": "Ad Black Friday 3-1"},
    {"ad_id": "822222226", "adset_id": "722222223", "campaign_id": "622222222", "name": "Ad Black Friday 3-2"},
    {"ad_id": "833333331", "adset_id": "733333331", "campaign_id": "633333333", "name": "Ad Noël 1-1"},
    {"ad_id": "833333332", "adset_id": "733333331", "campaign_id": "633333333", "name": "Ad Noël 1-2"},
    {"ad_id": "833333333", "adset_id": "733333332", "campaign_id": "633333333", "name": "Ad Noël 2-1"},
    {"ad_id": "833333334", "adset_id": "733333332", "campaign_id": "633333333", "name": "Ad Noël 2-2"},
    {"ad_id": "833333335", "adset_id": "733333333", "campaign_id": "633333333", "name": "Ad Noël 3-1"},
    {"ad_id": "833333336", "adset_id": "733333333", "campaign_id": "633333333", "name": "Ad Noël 3-2"},
    {"ad_id": "844444441", "adset_id": "744444441", "campaign_id": "644444444", "name": "Ad Rentrée 1-1"},
    {"ad_id": "844444442", "adset_id": "744444441", "campaign_id": "644444444", "name": "Ad Rentrée 1-2"},
    {"ad_id": "844444443", "adset_id": "744444442", "campaign_id": "644444444", "name": "Ad Rentrée 2-1"},
    {"ad_id": "844444444", "adset_id": "744444442", "campaign_id": "644444444", "name": "Ad Rentrée 2-2"},
    {"ad_id": "844444445", "adset_id": "744444443", "campaign_id": "644444444", "name": "Ad Rentrée 3-1"},
    {"ad_id": "844444446", "adset_id": "744444443", "campaign_id": "644444444", "name": "Ad Rentrée 3-2"},
    {"ad_id": "855555551", "adset_id": "755555551", "campaign_id": "655555555", "name": "Ad Soldes 1-1"},
    {"ad_id": "855555552", "adset_id": "755555551", "campaign_id": "655555555", "name": "Ad Soldes 1-2"},
    {"ad_id": "855555553", "adset_id": "755555552", "campaign_id": "655555555", "name": "Ad Soldes 2-1"},
    {"ad_id": "855555554", "adset_id": "755555552", "campaign_id": "655555555", "name": "Ad Soldes 2-2"},
    {"ad_id": "855555555", "adset_id": "755555553", "campaign_id": "655555555", "name": "Ad Soldes 3-1"},
    {"ad_id": "855555556", "adset_id": "755555553", "campaign_id": "655555555", "name": "Ad Soldes 3-2"},
]

# ═══════════════════════════════════════════
#  2. INSIGHTS DYNAMIQUES
#     Générés à chaque appel selon since=DATE
#     → nouvelles valeurs aléatoires à chaque fois
# ═══════════════════════════════════════════

def generate_insights(since: str) -> list:
    result  = []
    end     = date.today()
    start   = max(date.fromisoformat(since), end - timedelta(days=MAX_DAYS))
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


print("Meta Ads API sur http://localhost:8000")
HTTPServer(("localhost", 8000), API).serve_forever()