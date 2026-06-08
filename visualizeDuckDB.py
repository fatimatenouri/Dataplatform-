import duckdb

import os
con = duckdb.connect(os.getenv("DATA_PATH", "C:/Users/hp/Downloads/dataplatform") + "/warehouse_dev.duckdb")

# Voir toutes les tables créées
print(con.sql("SHOW TABLES").df())

# Voir le résultat Silver Meta
print(con.sql("SELECT * FROM silver_meta_insights LIMIT 10").df())

# Voir le résultat Silver Google
print(con.sql("SELECT * FROM silver_google_insights LIMIT 10").df())
