# webova cast projektu Flappy Bird ve Flasku + SQLite3 databaze + API pro hru
import os
import secrets
import sqlite3
from flask import Flask, jsonify, redirect, render_template, request, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

# cesty ke slozkam webu, databaze, obrazku a diagramu
WEB_SLOZKA = os.path.dirname(os.path.abspath(__file__))
PROJEKT_SLOZKA = os.path.dirname(WEB_SLOZKA)
DB_CESTA = os.path.join(PROJEKT_SLOZKA, "database", "flappy.db")
OBRAZKY_SLOZKA = os.path.join(PROJEKT_SLOZKA, "src", "obrazky")
DIAGRAMY_SLOZKA = os.path.join(PROJEKT_SLOZKA, "docs", "diagramy")

# nastaveni Flask aplikace
app = Flask(__name__, template_folder=WEB_SLOZKA, static_folder=os.path.join(WEB_SLOZKA, "static"))
app.secret_key = "flappy_secret_2026_chrapko"

# slovnik tokenu prihlasenych hracu ze hry (token -> id hrace)
active_tokens = {}

# achievementy podle poctu projetych trubek
ACHIEVEMENTY = [
    (20, "20 trubek", "20.png"),
    (50, "50 trubek", "50.png"),
    (60, "60 trubek", "60.png"),
    (100, "100 trubek", "100.png"),
]

# prevod nazvu achievementu na nazev PNG souboru pro HTML sablonu
ACH_OBRAZKY = {
    "20 trubek": "20.png",
    "50 trubek": "50.png",
    "60 trubek": "60.png",
    "100 trubek": "100.png",
}


# overi zadane heslo proti heslu v databazi (umi hash z registrace i kratke testovaci heslo)
def over_heslo(ulozene, zadane):
    if ulozene.startswith("pbkdf2:") or ulozene.startswith("scrypt:"):
        return check_password_hash(ulozene, zadane)
    return ulozene == zadane


# otevre pripojeni k SQLite3 databazi flappy.db a zapne kontrolu cizich klicu
def get_db():
    conn = sqlite3.connect(DB_CESTA)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# vytvori vsechny tabulky a 4 zakladni achievementy pokud v databazi jeste nejsou
def _init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            jmeno TEXT NOT NULL UNIQUE,
            heslo TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nastaveni (
            id INTEGER PRIMARY KEY,
            key_binds TEXT NOT NULL DEFAULT 'up',
            FOREIGN KEY (id) REFERENCES user(id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hra (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            score INTEGER NOT NULL DEFAULT 0,
            cas INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES user(id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tag (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nazev TEXT NOT NULL UNIQUE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hra_tag (
            hra_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (hra_id, tag_id),
            FOREIGN KEY (hra_id) REFERENCES hra(id),
            FOREIGN KEY (tag_id) REFERENCES tag(id)
        )
    """)
    for _, nazev, _ in ACHIEVEMENTY:
        cursor.execute("INSERT OR IGNORE INTO tag (nazev) VALUES (?)", (nazev,))
    conn.commit()
    conn.close()


_init_db()


# zobrazi uvodni stranku webu
@app.route("/")
@app.route("/index.html")
def home():
    return render_template("index.html", hrac=session.get("username"))


# stranka pro registraci noveho hrace a vytvoreni vychoziho nastaveni klavesy
@app.route("/registrace", methods=["GET", "POST"])
@app.route("/register", methods=["GET", "POST"])
@app.route("/registrace.html", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            error = "Zadej jmeno i heslo."
        else:
            conn = get_db()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO user (jmeno, heslo) VALUES (?, ?)",
                    (username, generate_password_hash(password, method="pbkdf2:sha256")),
                )
                user_id = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO nastaveni (id, key_binds) VALUES (?, ?)",
                    (user_id, "up"),
                )
                conn.commit()
                return redirect("/login")
            except sqlite3.IntegrityError:
                error = "Toto jmeno je jiz obsazeno."
            finally:
                conn.close()
    return render_template("registrace.html", hrac=session.get("username"), error=error)


# stranka pro prihlaseni hrace na webu (ulozi uzivatele do session)
@app.route("/login", methods=["GET", "POST"])
@app.route("/login.html", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, heslo FROM user WHERE jmeno = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        if row and over_heslo(row[1], password):
            session["user_id"] = row[0]
            session["username"] = username
            return redirect("/")
        else:
            error = "Nespravne jmeno nebo heslo."
    return render_template("login.html", hrac=session.get("username"), error=error)


# odhlasi hrace z webu a smaze jeho session
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# zobrazi zebricek TOP 10 nejlepsich her vcetne ziskanych achievementu
@app.route("/leaderboard")
@app.route("/leaderboard.html")
def leaderboard():
    scores = []
    try:
        conn = get_db()
        cursor = conn.cursor()
        # JOIN spoji hru, hrace a jeho achievementy do jedne tabulky
        cursor.execute("""
            SELECT u.jmeno, h.score, h.cas,
                   GROUP_CONCAT(t.nazev, ', ') AS tagy
            FROM hra h
            JOIN user u ON h.user_id = u.id
            LEFT JOIN hra_tag ht ON h.id = ht.hra_id
            LEFT JOIN tag t ON ht.tag_id = t.id
            GROUP BY h.id, u.jmeno, h.score, h.cas
            ORDER BY h.score DESC, h.cas ASC
            LIMIT 10
        """)
        scores = cursor.fetchall()
        conn.close()
    except Exception:
        scores = []

    return render_template(
        "leaderboard.html",
        hrac=session.get("username"),
        scores=scores,
        ach_obrazky=ACH_OBRAZKY,
    )


# zobrazi stranku s pravidly hry a prehledem achievementu
@app.route("/pravidla")
@app.route("/pravidla.html")
def pravidla():
    return render_template("pravidla.html", hrac=session.get("username"))


# zobrazi stranku s ER diagramem databaze
@app.route("/diagramy")
@app.route("/diagramy.html")
def diagramy():
    return render_template("diagramy.html", hrac=session.get("username"))


# posle obrazek ER diagramu prohlizeci
@app.route("/er-diagram")
def er_diagram():
    return send_from_directory(DIAGRAMY_SLOZKA, "ER diagram.png")


# povolene obrazky ze slozky src/obrazky (medaile a screenshoty)
POVOLENE_OBRAZKY = (
    "20.png",
    "50.png",
    "60.png",
    "100.png",
    "screen_menu.png",
    "screen_settings.png",
    "screen_ready.png",
    "screen_hra.png",
    "screen_gameover.png",
)

# povolene vyvojove diagramy ze slozky docs/diagramy
POVOLENE_DIAGRAMY = (
    "diagram_herni_smycka.png",
    "diagram_prihlaseni_skore.png",
    "diagram_achievementy.png",
)


# posle PNG obrazek ze slozky src/obrazky (medaile nebo screenshoty)
@app.route("/obrazek/<nazev>")
def obrazek_achievementu(nazev):
    if nazev in POVOLENE_OBRAZKY:
        return send_from_directory(OBRAZKY_SLOZKA, nazev)
    return "Nenalezeno", 404


# posle vyvojovy diagram ze slozky docs/diagramy
@app.route("/diagram/<nazev>")
def vyvojovy_diagram(nazev):
    if nazev in POVOLENE_DIAGRAMY:
        return send_from_directory(DIAGRAMY_SLOZKA, nazev)
    return "Nenalezeno", 404


# API pro prihlaseni ze hry - overi heslo, vytvori token a vrati ulozenou klavesu
@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT u.id, u.heslo, n.key_binds "
        "FROM user u LEFT JOIN nastaveni n ON u.id = n.id "
        "WHERE u.jmeno = ?",
        (username,),
    )
    row = cursor.fetchone()
    conn.close()

    if row and over_heslo(row[1], password):
        token = secrets.token_hex(16)
        active_tokens[token] = row[0]
        key_binds = row[2] if row[2] else "up"
        return jsonify({
            "success": True,
            "token": token,
            "username": username,
            "key_binds": key_binds,
        })
    return jsonify({"success": False, "error": "Nespravne jmeno nebo heslo."})


# API pro ulozeni skore, casu a ziskanych achievementu po konci hry
@app.route("/api/score", methods=["POST"])
def api_score():
    data = request.get_json(silent=True) or {}
    token = data.get("token", "")
    score = int(data.get("score", 0))
    cas = int(data.get("cas", 1))
    user_id = active_tokens.get(token)
    if not user_id:
        return jsonify({"success": False, "error": "Neplatny token."})

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO hra (user_id, score, cas) VALUES (?, ?, ?)",
        (user_id, score, cas),
    )
    hra_id = cursor.lastrowid

    # zapise do databaze vsechny achievementy, na ktere hrac dosahl
    for limit, nazev, _ in ACHIEVEMENTY:
        if score >= limit:
            cursor.execute("INSERT OR IGNORE INTO tag (nazev) VALUES (?)", (nazev,))
            cursor.execute("SELECT id FROM tag WHERE nazev = ?", (nazev,))
            tag_row = cursor.fetchone()
            if tag_row:
                cursor.execute(
                    "INSERT OR IGNORE INTO hra_tag (hra_id, tag_id) VALUES (?, ?)",
                    (hra_id, tag_row[0]),
                )

    conn.commit()
    conn.close()
    return jsonify({"success": True})


# API pro ulozeni zmenene klavesy z menu Settings do tabulky nastaveni (UPDATE)
@app.route("/api/keybind", methods=["POST"])
def api_keybind():
    data = request.get_json(silent=True) or {}
    token = data.get("token", "")
    key_binds = str(data.get("key_binds", "up"))[:50]
    user_id = active_tokens.get(token)
    if not user_id:
        return jsonify({"success": False, "error": "Neplatny token."})

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE nastaveni SET key_binds = ? WHERE id = ?",
        (key_binds, user_id),
    )
    if cursor.rowcount == 0:
        cursor.execute(
            "INSERT INTO nastaveni (id, key_binds) VALUES (?, ?)",
            (user_id, key_binds),
        )
    conn.commit()
    conn.close()
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run()
