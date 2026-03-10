# ui.py
import duckdb

con = duckdb.connect(r'C:\Users\hp\Downloads\faker_API\ads_platform\ads_platform.duckdb')
con.execute("INSTALL ui")
con.execute("LOAD ui")
con.execute("CALL start_ui()")

# Garder le processus actif
import time
print("UI lancée sur http://localhost:4213")
print("Ctrl+C pour arrêter")
while True:
    time.sleep(1)