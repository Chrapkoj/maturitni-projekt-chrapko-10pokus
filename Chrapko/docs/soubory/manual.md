# Uživatelský manuál – Flappy Bird

## 1. Postup spuštění

1. **Vytvoření databáze** (stačí jednou):
   ```powershell
   .venv\Scripts\python.exe Chrapko/init_db.py
   ```
2. **Spuštění hry** (automaticky zapne i web na `http://localhost:5000`):
   ```powershell
   .venv\Scripts\python.exe Chrapko/src/main.py
   ```
3. **Spuštění testů**:
   ```powershell
   .venv\Scripts\python.exe -m unittest discover -s Chrapko/tests -v
   ```

---

## 2. Popis UI

### Hra
- **Login:** pole `USERNAME` a `PASSWORD` (přepínání přes `TAB` nebo myší), tlačítko `LOGIN`, tlačítko `REGISTER` (otevře web) a `HRAT BEZ PRIHLASENI`.
- **Hlavní menu:** `START` (spustí hru), `SETTINGS` (změna klávesy pro skok), `EXIT` (ukončí hru), `OTEVRIT WEB` a `ODHLASIT` / `PRIHLASIT SE`.
- **Hra:** skok zvolenou klávesou (výchozí šipka nahoru) nebo kliknutím myši. Nahoře se ukazuje skóre, vlevo jméno a čas. `ESC` vrací do menu.
- **Game Over:** ukazuje medaili (`MEDAL` za 20, 50, 60 a 100 trubek), `SCORE` a `CAS`. `SPACE` nebo klik spustí další hru.

### Web (`http://localhost:5000`)
- **Home:** popis projektu.
- **Diagramy:** ER diagram databáze, vývojové diagramy, screenshoty.
- **Leaderboard:** TOP 10 nejlepších her s časem a medailemi.
- **Pravidla:** pravidla hry a přehled medailí.
- **Login / Registrace:** přihlášení a vytvoření účtu.

---

## 3. Příklady použití

- **Nový hráč:** klikni na `REGISTER` → na webu vytvoř účet → ve hře se přihlas přes `LOGIN` → dej `START` → po konci hry se výsledek uloží do Leaderboardu.
- **Testovací účet:** můžeš se rovnou přihlásit jako `kuba` s heslem `kuba12`.
- **Změna ovládání:** v menu klikni na `SETTINGS` → `FLY UP` → zmáčkni jinou klávesu (přihlášenému hráči se uloží do databáze).

---

## 4. Chybové stavy

- **`ZADEJ JMENO I HESLO`** – nevyplněné jméno nebo heslo při přihlášení.
- **`SPATNE JMENO NEBO HESLO`** – špatné jméno nebo heslo.
- **`Toto jmeno je jiz obsazeno.`** – účet s tímto jménem už na webu existuje.
- **`SERVER NENI DOSTUPNY`** – Flask server na `localhost:5000` neběží (hra jde i tak hrát přes `HRAT BEZ PRIHLASENI`).
- **`Zatim zadne vysledky.`** – v databázi ještě nejsou žádné odehrané hry.
