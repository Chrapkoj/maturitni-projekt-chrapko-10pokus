# hlavni logika hry Flappy Bird a ukladani skore na Flask API
import json
import os
import random
import urllib.request
import pygame

# zakladni nastaveni okna a fyziky hry
SIRKA = 800
VYSKA = 600
ZEM_Y = 505
GRAVITACE = 0.45
SKOK = -8.5
ZAKLADNI_RYCHLOST = 4.0
MAX_RYCHLOST = 8.0
ZRYCHLENI = 0.001
MEZERA = 165
SERVER_URL = "http://localhost:5000"

SLOZKA_OBRAZKY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "obrazky")

# 4 achievementy podle poctu projetych trubek (limit, nazev v DB, obrazek)
ACHIEVEMENTY = [
    (20, "20 trubek", "20.png"),
    (50, "50 trubek", "50.png"),
    (60, "60 trubek", "60.png"),
    (100, "100 trubek", "100.png"),
]


# vrati seznam achievementu, ktere hrac ziskal za dane skore
def zjisti_achievementy(score):
    ziskane = []
    for limit, nazev, soubor in ACHIEVEMENTY:
        if score >= limit:
            ziskane.append((nazev, soubor))
    return ziskane


# pricte 1 bod kdyz ptak preleti stred trubky (kazda trubka jen jednou)
def aktualizuj_skore(skore, trubka, bird_x):
    if not trubka["projeta"] and trubka["x"] < bird_x:
        trubka["projeta"] = True
        return skore + 1
    return skore


# posle skore a cas odehraneho kola na Flask server, ktery je zapise do databaze
def odesli_skore(token, score, cas):
    if not token:
        return
    try:
        telo = json.dumps({"token": token, "score": score, "cas": cas}).encode("utf-8")
        req = urllib.request.Request(
            SERVER_URL + "/api/score",
            data=telo,
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req, timeout=3).close()
    except Exception:
        pass


# spusti jedno okno hry; vraci "menu" pro navrat do menu nebo "quit" pri zavreni okna
def spust_hru(screen, fly_up_key=pygame.K_UP, auth_token=None, jmeno_hrace="HOST"):
    clock = pygame.time.Clock()

    # nacteni obrazku hry a jejich uprava na spravnou velikost
    pozadi = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "background-night.png")).convert()
    pozadi = pygame.transform.smoothscale(pozadi, (SIRKA, VYSKA))

    zem_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "base.png")).convert()
    zem_obr = pygame.transform.smoothscale(zem_obr, (340, VYSKA - ZEM_Y))

    trubka_dole = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "pipe-green.png")).convert_alpha()
    trubka_dole = pygame.transform.smoothscale(trubka_dole, (70, 450))
    trubka_nahore = pygame.transform.flip(trubka_dole, False, True)

    ptak_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "redbird-upflap.png")).convert_alpha()
    ptak_obr = pygame.transform.smoothscale(ptak_obr, (50, 35))

    # nacteni obrazku cislic 0-9 pro skore nahore uprostred
    cisla = {}
    for i in range(10):
        obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, str(i) + ".png")).convert_alpha()
        cisla[str(i)] = pygame.transform.smoothscale(obr, (32, 48))

    gameover_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "gameover.png")).convert_alpha()
    gameover_obr = pygame.transform.smoothscale(gameover_obr, (300, 66))

    gameover_panel_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "gameover_panel.png")).convert()
    gameover_panel_obr = pygame.transform.smoothscale(gameover_panel_obr, (480, 236))

    # nacteni PNG medaili pro achievementy
    ach_obrazky = {}
    for _, nazev, soubor in ACHIEVEMENTY:
        obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, soubor)).convert_alpha()
        ach_obrazky[nazev] = pygame.transform.smoothscale(obr, (92, 92))

    # nacteni fontu pro texty
    font_velky = pygame.font.Font(os.path.join(SLOZKA_OBRAZKY, "flappy-font.ttf"), 30)
    font_maly = pygame.font.Font(os.path.join(SLOZKA_OBRAZKY, "flappy-font.ttf"), 19)

    # vychozi hodnoty pro zacatek kola
    bird_x = 200
    bird_y = 250.0
    rychlost = 0.0
    zem_x = 0.0

    trubky = []
    rychlost_trubek = ZAKLADNI_RYCHLOST
    vzdalenost_trubek = 200.0
    skore = 0
    pocet_snimku = 0
    hra_zacala = False
    game_over = False
    ulozene = False
    ziskane_ach = []

    # hlavni herni smycka (60 snimku za sekundu)
    while True:
        clock.tick(60)

        # zpracovani klavesnice a klikani mysi
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                elif game_over and event.key in (pygame.K_SPACE, pygame.K_r, pygame.K_RETURN):
                    # restart kola po prohre pomoci klavesy
                    bird_y = 250.0
                    rychlost = 0.0
                    trubky = []
                    rychlost_trubek = ZAKLADNI_RYCHLOST
                    vzdalenost_trubek = 200.0
                    skore = 0
                    pocet_snimku = 0
                    hra_zacala = False
                    game_over = False
                    ulozene = False
                    ziskane_ach = []
                elif not game_over and event.key == fly_up_key:
                    hra_zacala = True
                    rychlost = SKOK

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_over:
                    # restart kola po prohre kliknutim mysi
                    bird_y = 250.0
                    rychlost = 0.0
                    trubky = []
                    rychlost_trubek = ZAKLADNI_RYCHLOST
                    vzdalenost_trubek = 200.0
                    skore = 0
                    pocet_snimku = 0
                    hra_zacala = False
                    game_over = False
                    ulozene = False
                    ziskane_ach = []
                else:
                    hra_zacala = True
                    rychlost = SKOK

        # plynule posouvani podlahy doleva
        if not game_over:
            zem_x -= rychlost_trubek
            if zem_x <= -340:
                zem_x = 0.0

        # fyzika ptaka, pohyb trubek a kontrola kolizi behem letu
        if hra_zacala and not game_over:
            pocet_snimku += 1

            # trubky postupne zrychluji az do maximalni rychlosti
            if rychlost_trubek < MAX_RYCHLOST:
                rychlost_trubek += ZRYCHLENI

            # gravitace stahuje ptaka dolu
            rychlost += GRAVITACE
            if rychlost > 10:
                rychlost = 10
            bird_y += rychlost

            # ptak nesmi vyletet nad horni okraj okna
            if bird_y < 20:
                bird_y = 20
                rychlost = 0

            # po ujeti urcite vzdalenosti se vytvori nova dvojice trubek
            vzdalenost_trubek += rychlost_trubek
            if vzdalenost_trubek >= 380:
                vzdalenost_trubek = 0.0
                mezera_y = random.randint(135, ZEM_Y - 135)
                trubky.append({"x": float(SIRKA + 50), "mezera_y": mezera_y, "projeta": False})

            # zmenseny hitbox ptaka pro ferove kolize
            ptak_rect = ptak_obr.get_rect(center=(bird_x, int(bird_y)))
            ptak_hitbox = ptak_rect.inflate(-10, -8)

            # kontrola padu na zem
            if ptak_hitbox.bottom >= ZEM_Y:
                bird_y = ZEM_Y - 18
                game_over = True

            # posun vsech trubek, zapocitani bodu a kolize s trubkou
            nove_trubky = []
            for t in trubky:
                t["x"] -= rychlost_trubek
                horni_rect = trubka_nahore.get_rect(midbottom=(int(t["x"]), t["mezera_y"] - MEZERA // 2))
                dolni_rect = trubka_dole.get_rect(midtop=(int(t["x"]), t["mezera_y"] + MEZERA // 2))

                skore = aktualizuj_skore(skore, t, bird_x)

                if ptak_hitbox.colliderect(horni_rect) or ptak_hitbox.colliderect(dolni_rect):
                    game_over = True

                # necha v seznamu jen trubky, ktere jsou jeste na obrazovce
                if t["x"] > -80:
                    nove_trubky.append(t)
            trubky = nove_trubky

            # pri narazu jednou zjisti medaile a posle skore do databaze
            if game_over and not ulozene:
                ulozene = True
                ziskane_ach = zjisti_achievementy(skore)
                cas_s = max(1, pocet_snimku // 60)
                odesli_skore(auth_token, skore, cas_s)

        # vykresleni pozadi, trubek, podlahy a ptaka
        screen.blit(pozadi, (0, 0))
        for t in trubky:
            horni_rect = trubka_nahore.get_rect(midbottom=(int(t["x"]), t["mezera_y"] - MEZERA // 2))
            dolni_rect = trubka_dole.get_rect(midtop=(int(t["x"]), t["mezera_y"] + MEZERA // 2))
            screen.blit(trubka_nahore, horni_rect)
            screen.blit(trubka_dole, dolni_rect)

        for gx in range(int(zem_x), SIRKA + 340, 340):
            screen.blit(zem_obr, (gx, ZEM_Y))

        screen.blit(ptak_obr, ptak_obr.get_rect(center=(bird_x, int(bird_y))))

        # vykresleni skore a casu pri hre
        if not game_over:
            skore_text = str(skore)
            start_x = (SIRKA - len(skore_text) * 35) // 2
            pozice_x = start_x
            for znak in skore_text:
                screen.blit(cisla[znak], (pozice_x, 25))
                pozice_x += 35

            screen.blit(font_maly.render("HRAC: " + jmeno_hrace.upper(), True, (255, 255, 255)), (15, 15))
            screen.blit(font_maly.render("CAS: " + str(pocet_snimku // 60), True, (255, 255, 255)), (15, 40))

        # uvodni vyzva pred prvnim skokem
        if not hra_zacala and not game_over:
            klavesa_txt = pygame.key.name(fly_up_key).upper()
            info = font_velky.render("PRESS " + klavesa_txt + " TO FLY", True, (255, 230, 0))
            screen.blit(info, info.get_rect(center=(SIRKA // 2, 165)))

        # vykresleni obrazovky Game Over
        if game_over:
            # ztmaveni pozadi pod tabulkou vysledku
            tmave = pygame.Surface((SIRKA, VYSKA), pygame.SRCALPHA)
            tmave.fill((0, 0, 0, 120))
            screen.blit(tmave, (0, 0))

            screen.blit(gameover_obr, gameover_obr.get_rect(center=(SIRKA // 2, 125)))

            panel_rect = gameover_panel_obr.get_rect(center=(SIRKA // 2, 305))
            screen.blit(gameover_panel_obr, panel_rect)

            # leva strana panelu - text MEDAL a nejvyssi ziskana medaile
            medal_txt = font_maly.render("MEDAL", True, (255, 230, 90))
            screen.blit(medal_txt, medal_txt.get_rect(center=(panel_rect.left + 125, panel_rect.top + 45)))
            if len(ziskane_ach) > 0:
                nejvyssi_nazev = ziskane_ach[-1][0]
                obr_ach = ach_obrazky[nejvyssi_nazev]
                screen.blit(obr_ach, obr_ach.get_rect(center=(panel_rect.left + 125, panel_rect.top + 138)))

            # prava strana panelu - SCORE a CAS
            prav_x = panel_rect.right - 125
            lbl_score = font_maly.render("SCORE", True, (255, 230, 90))
            val_score = font_velky.render(str(skore), True, (255, 255, 255))
            lbl_cas = font_maly.render("CAS", True, (255, 230, 90))
            val_cas = font_velky.render(str(max(1, pocet_snimku // 60)), True, (255, 255, 255))

            screen.blit(lbl_score, lbl_score.get_rect(center=(prav_x, panel_rect.top + 45)))
            screen.blit(val_score, val_score.get_rect(center=(prav_x, panel_rect.top + 86)))
            screen.blit(lbl_cas, lbl_cas.get_rect(center=(prav_x, panel_rect.top + 140)))
            screen.blit(val_cas, val_cas.get_rect(center=(prav_x, panel_rect.top + 181)))

            znovu = font_maly.render("SPACE / KLIK = ZNOVU   |   ESC = MENU", True, (255, 255, 255))
            screen.blit(znovu, znovu.get_rect(center=(SIRKA // 2, 470)))

        pygame.display.flip()
