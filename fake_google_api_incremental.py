from http.server import ThreadingHTTPServer as HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import date, timedelta
import json, random, os

MAX_DAYS = int(os.getenv("FAKE_API_MAX_DAYS", "2"))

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
    {"campaign_id": "111111111", "name": "Promo Été",    "status": "ENABLED", "channel_type": "SEARCH",   "budget": 500.00, "start_date": "2026-01-01"},
    {"campaign_id": "222222222", "name": "Black Friday", "status": "ENABLED", "channel_type": "DISPLAY",  "budget": 300.00, "start_date": "2026-01-15"},
    {"campaign_id": "333333333", "name": "Noël 2026",    "status": "ENABLED", "channel_type": "VIDEO",    "budget": 800.00, "start_date": "2026-02-01"},
    {"campaign_id": "444444444", "name": "Rentrée",      "status": "PAUSED",  "channel_type": "SHOPPING", "budget": 200.00, "start_date": "2026-02-15"},
    {"campaign_id": "555555555", "name": "Soldes Hiver", "status": "ENABLED", "channel_type": "SEARCH",   "budget": 650.00, "start_date": "2026-03-01"},
]

# Trouver et modifier la campagne 
'''for c in campaigns:
    if c["campaign_id"] == "111111111":
        c["status"] = "ENABLED"
        c["budget"] = 1200.00'''

adgroups = [
    {"adgroup_id": "911111111", "campaign_id": "111111111", "name": "Adgroup Promo Été 1",    "status": "ENABLED", "cpc_bid": 1.50},
    {"adgroup_id": "911111112", "campaign_id": "111111111", "name": "Adgroup Promo Été 2",    "status": "ENABLED", "cpc_bid": 2.00},
    {"adgroup_id": "911111113", "campaign_id": "111111111", "name": "Adgroup Promo Été 3",    "status": "PAUSED",  "cpc_bid": 1.20},
    {"adgroup_id": "912222221", "campaign_id": "222222222", "name": "Adgroup Black Friday 1", "status": "ENABLED", "cpc_bid": 3.50},
    {"adgroup_id": "912222222", "campaign_id": "222222222", "name": "Adgroup Black Friday 2", "status": "ENABLED", "cpc_bid": 4.00},
    {"adgroup_id": "912222223", "campaign_id": "222222222", "name": "Adgroup Black Friday 3", "status": "PAUSED",  "cpc_bid": 2.80},
    {"adgroup_id": "913333331", "campaign_id": "333333333", "name": "Adgroup Noël 1",         "status": "ENABLED", "cpc_bid": 5.00},
    {"adgroup_id": "913333332", "campaign_id": "333333333", "name": "Adgroup Noël 2",         "status": "ENABLED", "cpc_bid": 4.50},
    {"adgroup_id": "913333333", "campaign_id": "333333333", "name": "Adgroup Noël 3",         "status": "ENABLED", "cpc_bid": 6.00},
    {"adgroup_id": "914444441", "campaign_id": "444444444", "name": "Adgroup Rentrée 1",      "status": "PAUSED",  "cpc_bid": 1.80},
    {"adgroup_id": "914444442", "campaign_id": "444444444", "name": "Adgroup Rentrée 2",      "status": "PAUSED",  "cpc_bid": 2.20},
    {"adgroup_id": "914444443", "campaign_id": "444444444", "name": "Adgroup Rentrée 3",      "status": "PAUSED",  "cpc_bid": 1.60},
    {"adgroup_id": "915555551", "campaign_id": "555555555", "name": "Adgroup Soldes Hiver 1", "status": "ENABLED", "cpc_bid": 3.00},
    {"adgroup_id": "915555552", "campaign_id": "555555555", "name": "Adgroup Soldes Hiver 2", "status": "ENABLED", "cpc_bid": 2.50},
    {"adgroup_id": "915555553", "campaign_id": "555555555", "name": "Adgroup Soldes Hiver 3", "status": "ENABLED", "cpc_bid": 3.80},
]

ads = [
    {"ad_id": "921111111", "adgroup_id": "911111111", "campaign_id": "111111111", "headline": "Profitez de l'été",       "description": "Découvrez nos offres spéciales été avec des remises exceptionnelles.", "status": "ENABLED"},
    {"ad_id": "921111112", "adgroup_id": "911111111", "campaign_id": "111111111", "headline": "Soldes d'été en cours",   "description": "Les meilleures promotions de la saison estivale sont disponibles.",    "status": "ENABLED"},
    {"ad_id": "921111113", "adgroup_id": "911111112", "campaign_id": "111111111", "headline": "Offre été limitée",       "description": "Ne manquez pas nos offres d'été à durée limitée.",                    "status": "ENABLED"},
    {"ad_id": "921111114", "adgroup_id": "911111112", "campaign_id": "111111111", "headline": "Promo estivale",          "description": "Profitez des promotions estivales sur tous nos produits.",            "status": "PAUSED"},
    {"ad_id": "921111115", "adgroup_id": "911111113", "campaign_id": "111111111", "headline": "Été pas cher",            "description": "Les meilleurs prix de l'été sont chez nous.",                        "status": "PAUSED"},
    {"ad_id": "921111116", "adgroup_id": "911111113", "campaign_id": "111111111", "headline": "Vente d'été flash",       "description": "Vente flash d'été avec jusqu'à 50% de réduction.",                   "status": "ENABLED"},
    {"ad_id": "922222221", "adgroup_id": "912222221", "campaign_id": "222222222", "headline": "Black Friday is here",    "description": "Le Black Friday est arrivé avec des offres incroyables.",             "status": "ENABLED"},
    {"ad_id": "922222222", "adgroup_id": "912222221", "campaign_id": "222222222", "headline": "Deals Black Friday",      "description": "Les meilleures offres du Black Friday vous attendent.",               "status": "ENABLED"},
    {"ad_id": "922222223", "adgroup_id": "912222222", "campaign_id": "222222222", "headline": "Black Friday deals",      "description": "Profitez des deals exclusifs du Black Friday.",                      "status": "ENABLED"},
    {"ad_id": "922222224", "adgroup_id": "912222222", "campaign_id": "222222222", "headline": "Mega Black Friday",       "description": "Mega promotions pour le Black Friday sur tout le site.",             "status": "ENABLED"},
    {"ad_id": "922222225", "adgroup_id": "912222223", "campaign_id": "222222222", "headline": "BF offres exclusives",    "description": "Offres exclusives Black Friday disponibles en ligne.",                "status": "PAUSED"},
    {"ad_id": "922222226", "adgroup_id": "912222223", "campaign_id": "222222222", "headline": "Black Friday promo",      "description": "Promotions Black Friday sur une large sélection de produits.",       "status": "ENABLED"},
    {"ad_id": "923333331", "adgroup_id": "913333331", "campaign_id": "333333333", "headline": "Cadeaux de Noël",         "description": "Trouvez le cadeau de Noël parfait dans notre catalogue.",            "status": "ENABLED"},
    {"ad_id": "923333332", "adgroup_id": "913333331", "campaign_id": "333333333", "headline": "Noël en avance",          "description": "Préparez Noël en avance avec nos offres spéciales.",                 "status": "ENABLED"},
    {"ad_id": "923333333", "adgroup_id": "913333332", "campaign_id": "333333333", "headline": "Idées cadeaux Noël",      "description": "Des idées cadeaux pour toute la famille pour Noël.",                 "status": "ENABLED"},
    {"ad_id": "923333334", "adgroup_id": "913333332", "campaign_id": "333333333", "headline": "Noël 2026 promo",         "description": "Les meilleures offres de Noël 2026 sont disponibles.",               "status": "ENABLED"},
    {"ad_id": "923333335", "adgroup_id": "913333333", "campaign_id": "333333333", "headline": "Fêtes de fin d'année",    "description": "Célébrez les fêtes de fin d'année avec nos promotions spéciales.",  "status": "ENABLED"},
    {"ad_id": "923333336", "adgroup_id": "913333333", "campaign_id": "333333333", "headline": "Shopping de Noël",        "description": "Faites votre shopping de Noël en ligne avec livraison rapide.",     "status": "ENABLED"},
    {"ad_id": "924444441", "adgroup_id": "914444441", "campaign_id": "444444444", "headline": "Prêt pour la rentrée",    "description": "Préparez la rentrée scolaire avec nos offres spéciales.",            "status": "PAUSED"},
    {"ad_id": "924444442", "adgroup_id": "914444441", "campaign_id": "444444444", "headline": "Rentrée scolaire",        "description": "Tout ce qu'il faut pour la rentrée scolaire à prix réduit.",         "status": "PAUSED"},
    {"ad_id": "924444443", "adgroup_id": "914444442", "campaign_id": "444444444", "headline": "Fournitures rentrée",     "description": "Toutes les fournitures scolaires pour la rentrée.",                  "status": "PAUSED"},
    {"ad_id": "924444444", "adgroup_id": "914444442", "campaign_id": "444444444", "headline": "Offres rentrée",          "description": "Les meilleures offres pour bien commencer la rentrée.",              "status": "PAUSED"},
    {"ad_id": "924444445", "adgroup_id": "914444443", "campaign_id": "444444444", "headline": "Back to school",          "description": "Back to school avec des prix imbattables sur tout.",                 "status": "PAUSED"},
    {"ad_id": "924444446", "adgroup_id": "914444443", "campaign_id": "444444444", "headline": "Kit rentrée complet",     "description": "Le kit rentrée complet pour les élèves et étudiants.",               "status": "PAUSED"},
    {"ad_id": "925555551", "adgroup_id": "915555551", "campaign_id": "555555555", "headline": "Soldes d'hiver",          "description": "Les soldes d'hiver sont lancés avec des remises jusqu'à 60%.",       "status": "ENABLED"},
    {"ad_id": "925555552", "adgroup_id": "915555551", "campaign_id": "555555555", "headline": "Hiver pas cher",          "description": "Profitez des meilleurs prix de l'hiver sur notre site.",            "status": "ENABLED"},
    {"ad_id": "925555553", "adgroup_id": "915555552", "campaign_id": "555555555", "headline": "Promo hiver",             "description": "Promotions hivernales sur toute la collection.",                     "status": "ENABLED"},
    {"ad_id": "925555554", "adgroup_id": "915555552", "campaign_id": "555555555", "headline": "Vente hiver flash",       "description": "Vente flash hivernale avec des prix réduits sur tout.",             "status": "ENABLED"},
    {"ad_id": "925555555", "adgroup_id": "915555553", "campaign_id": "555555555", "headline": "Collection hiver soldes", "description": "Toute la collection hiver est en solde maintenant.",                 "status": "ENABLED"},
    {"ad_id": "925555556", "adgroup_id": "915555553", "campaign_id": "555555555", "headline": "Deals hiver exclusifs",   "description": "Deals exclusifs sur la collection hiver du moment.",                "status": "ENABLED"},
]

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