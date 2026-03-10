from http.server import HTTPServer, BaseHTTPRequestHandler
from faker import Faker
from datetime import date, timedelta
import json, random

fake = Faker()

# ═══════════════════════════════════════════
#  1. ON CRÉE LES DONNÉES (une seule fois)
# ═══════════════════════════════════════════

campaigns = []
for _ in range(5):
    campaigns.append({
        "campaign_id":  str(random.randint(10**8, 10**9)),
        "name":         fake.bs().title(),
        "status":       random.choice(["ACTIVE", "PAUSED"]),
        "objective":    random.choice(["CONVERSIONS", "TRAFFIC", "AWARENESS"]),
    })

adsets = []
for campaign in campaigns:
    for _ in range(3):  # 3 adsets par campaign
        adsets.append({
            "adset_id":    str(random.randint(10**8, 10**9)),
            "campaign_id": campaign["campaign_id"],  # lié à la campaign parente
            "name":        fake.catch_phrase(),
        })

ads = []
for adset in adsets:
    for _ in range(2):  # 2 ads par adset
        ads.append({
            "ad_id":       str(random.randint(10**8, 10**9)),
            "adset_id":    adset["adset_id"],        # lié à l'adset parent
            "campaign_id": adset["campaign_id"],
            "name":        fake.catch_phrase(),
        })

insights = []
for ad in ads:
    for day in range(30):  # 30 jours de métriques par ad
        impressions = random.randint(500, 50_000)
        clicks      = int(impressions * random.uniform(0.005, 0.06)) #dérivé de impressions (entre 0.5% et 6% des clicks from impressions)
        spend       = round(clicks * random.uniform(0.3, 4.0), 2) #dérivé de clicks entre chaque clic coûte entre 0.30€ et 4€
        conversions = int(clicks * random.uniform(0.02, 0.15)) #dérivé de clicks entre 0.2% et 15% convertissent
        # les dérivés pour que les random results soient cohérents

        insights.append({
            "ad_id":       ad["ad_id"],
            "campaign_id": ad["campaign_id"],
            "date":        (date.today() - timedelta(days=30 - day)).isoformat(),
            "impressions": impressions,
            "clicks":      clicks,
            "spend":       spend,
            "conversions": conversions,
        })

print(f" {len(campaigns)} campaigns / {len(adsets)} adsets / {len(ads)} ads / {len(insights)} insights")


# ═══════════════════════════════════════════
#  2. ON SERT LES DONNÉES via HTTP
# ═══════════════════════════════════════════

# Toutes les routes disponibles
ROUTES = {
    "/campaigns": campaigns, # si on demande /campaigns → on renvoie la liste campaigns
    "/adsets":    adsets,    # si on demande /adsets    → on renvoie la liste adsets
    "/ads":       ads,
    "/insights":  insights,
}

class API(BaseHTTPRequestHandler):

    def do_GET(self):
        # On cherche la route dans le dictionnaire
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
        print(f"→ {self.path}")  # affiche l'URL appelée dans le terminal


# ═══════════════════════════════════════════
#  3. ON DÉMARRE LE SERVEUR
# ═══════════════════════════════════════════

print("API disponible sur http://localhost:8000")
HTTPServer(("localhost", 8000), API).serve_forever()