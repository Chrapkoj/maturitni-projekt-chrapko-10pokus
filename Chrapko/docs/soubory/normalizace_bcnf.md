# Ověření normalizace databáze (BCNF)

Všech 5 tabulek splňuje **Boyceho-Coddovu normální formu (BCNF)** každá tabulka řeší jen jednu věc, nic se v ní zbytečně neopakuje a každý sloupec, který určuje jiné sloupce (tzv. *determinant*), je klíčem té tabulky:

- **`user (id, jmeno, heslo)`** – `id` je primární klíč, `jmeno` je `UNIQUE` (unikátní klíč). Oba jednoznačně určují uživatele → **BCNF**.
- **`nastaveni (id, key_binds)`** – je oddělené od `user` (vazba `1:1` přes `id`), `id` je primární klíč a určuje jen `key_binds` → **BCNF**.
- **`hra (id, user_id, score, cas)`** – neukládá znovu jméno hráče jako text (to by porušovalo normalizaci a opakovalo data), ale jen odkaz `user_id` na `user.id`. Primární klíč `id` určuje celý řádek → **BCNF**.
- **`tag (id, nazev)`** – každý název achievementu je v databázi uložený jen jednou (`nazev` je `UNIQUE`), takže se texty neopakují → **BCNF**.
- **`hra_tag (hra_id, tag_id)`** – spojovací tabulka pro vazbu `M:N` mezi hrou a achievementy; složený primární klíč `(hra_id, tag_id)` tvoří všechny její sloupce → **BCNF**.
