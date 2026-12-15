-- UPDATE a DELETE prikazy pro databazi
PRAGMA foreign_keys = ON;

-- 1. UPDATE: zmena ovladaci klavesy hrace s id = 1
UPDATE nastaveni
SET key_binds = 'space'
WHERE id = 1;

-- 2. UPDATE: oprava skore u konkretni hry
UPDATE hra
SET score = 25
WHERE id = 1;

-- 3. DELETE: odebrani vazby achievementu ze spojovaci tabulky hra_tag
DELETE FROM hra_tag
WHERE hra_id = 6 AND tag_id = 1;

-- 4. DELETE: smazani hry s id = 6 (nejdriv musi byt smazany vazby v hra_tag)
DELETE FROM hra
WHERE id = 6;
