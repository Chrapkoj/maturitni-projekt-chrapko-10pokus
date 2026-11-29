# vytvoreni SQLite3 databaze flappy.db a vlozeni vzorovych dat
from pathlib import Path
import sqlite3

SLOZKA_DB = Path(__file__).resolve().parent / "database"
DB_CESTA = SLOZKA_DB / "flappy.db"

conn = sqlite3.connect(DB_CESTA)

# vytvoreni tabulek z tabulky.sql
conn.executescript((SLOZKA_DB / "tabulky.sql").read_text(encoding="utf-8"))

# vlozeni vzorovych dat a 4 achievementu z vzorova_data.sql
conn.executescript((SLOZKA_DB / "vzorova_data.sql").read_text(encoding="utf-8"))

conn.commit()
conn.close()
print("SQLite3 databaze je pripravena:", DB_CESTA)
