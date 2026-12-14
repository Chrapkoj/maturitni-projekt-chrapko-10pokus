# vytvoreni SQLite3 databaze flappy.db a vlozeni vzorovych dat
import os
import sqlite3

SLOZKA_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database")
DB_CESTA = os.path.join(SLOZKA_DB, "flappy.db")

conn = sqlite3.connect(DB_CESTA)

# vytvoreni tabulek z tabulky.sql
f_tabulky = open(os.path.join(SLOZKA_DB, "tabulky.sql"), "r", encoding="utf-8")
conn.executescript(f_tabulky.read())
f_tabulky.close()

# vlozeni vzorovych dat z vzorova_data.sql
f_data = open(os.path.join(SLOZKA_DB, "vzorova_data.sql"), "r", encoding="utf-8")
conn.executescript(f_data.read())
f_data.close()

conn.commit()
conn.close()
print("SQLite3 databaze je pripravena:", DB_CESTA)
