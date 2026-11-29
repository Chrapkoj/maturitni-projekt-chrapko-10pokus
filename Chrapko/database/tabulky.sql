-- zapnuti cizich klicu v SQLite3
PRAGMA foreign_keys = ON;

-- tabulka user (id, jmeno, heslo)
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jmeno TEXT NOT NULL UNIQUE,
    heslo TEXT NOT NULL
);

-- tabulka pro nastaveni klaves (1:1 s user)
CREATE TABLE IF NOT EXISTS nastaveni (
    id INTEGER PRIMARY KEY,
    key_binds TEXT NOT NULL DEFAULT 'up',
    FOREIGN KEY (id) REFERENCES user(id)
);

-- tabulka pro odehrane hry (1:N s user)
CREATE TABLE IF NOT EXISTS hra (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    score INTEGER NOT NULL DEFAULT 0,
    cas INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES user(id)
);

-- tabulka tag (achievementy za 20, 50, 60 a 100 trubek)
CREATE TABLE IF NOT EXISTS tag (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev TEXT NOT NULL UNIQUE
);

-- spojovaci tabulka pro hru a achievementy (M:N)
CREATE TABLE IF NOT EXISTS hra_tag (
    hra_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    PRIMARY KEY (hra_id, tag_id),
    FOREIGN KEY (hra_id) REFERENCES hra(id),
    FOREIGN KEY (tag_id) REFERENCES tag(id)
);
