# hlavni menu, prihlaseni, nastaveni klaves a automaticke spusteni webu
import json
import os
import subprocess
import sys
import urllib.request
import webbrowser
import pygame
from game import SERVER_URL, spust_hru

# cesty ke slozkam projektu
SLOZKA_SRC = os.path.dirname(os.path.abspath(__file__))
SLOZKA_PROJEKT = os.path.dirname(SLOZKA_SRC)
SLOZKA_OBRAZKY = os.path.join(SLOZKA_SRC, "obrazky")


# spusti Flask webovy server na pozadi, aby fungovalo prihlasovani a ukladani skore
def spust_web_server():
    web_cesta = os.path.join(SLOZKA_PROJEKT, "web", "app.py")
    if not os.path.exists(web_cesta):
        print("CHYBA: web/app.py nenalezen")
        return None, None

    # zapisuje vystup Flasku do souboru flask.log
    log_cesta = os.path.join(SLOZKA_PROJEKT, "flask.log")
    log_soubor = open(log_cesta, "w")
    proces = subprocess.Popen([sys.executable, web_cesta], stdout=log_soubor, stderr=log_soubor)
    return proces, log_soubor


# posle data jako JSON na zadanou adresu Flask serveru a vrati odpoved
def posli_json(url, data):
    telo = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=telo, headers={"Content-Type": "application/json"})
    odpoved = urllib.request.urlopen(req, timeout=3)
    return json.loads(odpoved.read().decode("utf-8"))


# hlavni funkce pro okno menu (login -> hlavni menu -> settings / hra)
def spust_menu():
    # zapnuti pygame a vytvoreni okna 800x600
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Flappy Bird")
    clock = pygame.time.Clock()

    # spusti web server na pozadi hned pri otevreni hry
    web_proces, flask_log = spust_web_server()

    # nacteni pozadi a obrazku tlacitek
    pozadi = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "background-night.png")).convert()
    pozadi = pygame.transform.smoothscale(pozadi, (800, 600))

    start_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "start.png")).convert_alpha()
    start_obr = pygame.transform.smoothscale(start_obr, (260, 82))

    settings_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "settings.jpg")).convert_alpha()
    settings_obr = pygame.transform.smoothscale(settings_obr, (260, 85))

    exit_obr = pygame.image.load(os.path.join(SLOZKA_OBRAZKY, "exit.png")).convert_alpha()
    exit_obr = pygame.transform.smoothscale(exit_obr, (260, 89))

    # nastaveni polohy tlacitek na obrazovce
    start_tlacitko = start_obr.get_rect(center=(400, 235))
    settings_tlacitko = settings_obr.get_rect(center=(400, 335))
    exit_tlacitko = exit_obr.get_rect(center=(400, 435))
    settings_nadpis = settings_obr.get_rect(center=(400, 130))

    # nacteni vlastniho pixeloveho fontu v ruznych velikostech
    font_cesta = os.path.join(SLOZKA_OBRAZKY, "flappy-font.ttf")
    title_font = pygame.font.Font(font_cesta, 52)
    title = title_font.render("FLAPPY BIRD", True, (255, 255, 255))
    settings_font = pygame.font.Font(font_cesta, 32)
    back_font = pygame.font.Font(font_cesta, 34)
    small_font = pygame.font.Font(font_cesta, 20)

    back_text = back_font.render("BACK (ESC)", True, (255, 255, 255))
    back_tlacitko = back_text.get_rect(center=(400, 515))

    # vychozi klavesa pro skok a stav prihlaseni hrace
    fly_up_key = pygame.K_UP
    ceka_na_klavesu = False
    auth_token = None
    jmeno_hrace = "HOST"

    # textova pole a tlacitka pro prihlasovaci obrazovku
    login_jmeno = ""
    login_heslo = ""
    vybrane_pole = "jmeno"
    login_zprava = ""

    box_jmeno = pygame.Rect(220, 215, 360, 45)
    box_heslo = pygame.Rect(220, 305, 360, 45)
    btn_login = pygame.Rect(220, 385, 170, 48)
    btn_reg = pygame.Rect(410, 385, 170, 48)

    # zacina se na login obrazovce (stavy jsou: "login", "menu", "settings")
    stav = "login"
    run = True

    # hlavni smycka menu
    while run:
        clock.tick(60)

        # priprava textu podle toho, jestli se ceka na stisk nove klavesy
        if ceka_na_klavesu:
            bind_label = "FLY UP = PRESS ANY KEY..."
            bind_color = (255, 220, 0)
        else:
            key_name = pygame.key.name(fly_up_key).upper()
            bind_label = "FLY UP = " + key_name
            bind_color = (255, 255, 255)

        bind_text = settings_font.render(bind_label, True, bind_color)
        bind_tlacitko = bind_text.get_rect(center=(400, 300))

        # spodni textova tlacitka v hlavnim menu a na loginu
        web_surf = small_font.render("OTEVRIT WEB", True, (130, 210, 255))
        web_rect = web_surf.get_rect(center=(280, 535))

        if auth_token:
            auth_txt = "ODHLASIT (" + jmeno_hrace.upper() + ")"
        else:
            auth_txt = "PRIHLASIT SE"
        auth_surf = small_font.render(auth_txt, True, (255, 220, 0))
        auth_rect = auth_surf.get_rect(center=(520, 535))

        skip_surf = small_font.render("HRAT BEZ PRIHLASENI", True, (190, 200, 220))
        skip_rect = skip_surf.get_rect(center=(400, 520))

        # zpracovani vstupu z klavesnice a mysi
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.KEYDOWN:
                # psani jmena/hesla a potvrzeni Enterem na login obrazovce
                if stav == "login":
                    if event.key == pygame.K_TAB:
                        if vybrane_pole == "jmeno":
                            vybrane_pole = "heslo"
                        else:
                            vybrane_pole = "jmeno"
                    elif event.key == pygame.K_RETURN:
                        if login_jmeno.strip() == "" or login_heslo == "":
                            login_zprava = "ZADEJ JMENO I HESLO"
                        else:
                            try:
                                data = posli_json(
                                    SERVER_URL + "/api/login",
                                    {"username": login_jmeno.strip(), "password": login_heslo},
                                )
                                if data.get("success"):
                                    auth_token = data["token"]
                                    jmeno_hrace = data.get("username", login_jmeno.strip())
                                    try:
                                        fly_up_key = pygame.key.key_code(data.get("key_binds", "up"))
                                    except ValueError:
                                        fly_up_key = pygame.K_UP
                                    login_heslo = ""
                                    login_zprava = ""
                                    stav = "menu"
                                else:
                                    login_zprava = "SPATNE JMENO NEBO HESLO"
                            except Exception:
                                login_zprava = "SERVER NENI DOSTUPNY"
                    elif event.key == pygame.K_BACKSPACE:
                        if vybrane_pole == "jmeno":
                            login_jmeno = login_jmeno[:-1]
                        else:
                            login_heslo = login_heslo[:-1]
                    elif event.unicode and event.unicode.isprintable():
                        if vybrane_pole == "jmeno" and len(login_jmeno) < 30:
                            login_jmeno += event.unicode
                        elif vybrane_pole == "heslo" and len(login_heslo) < 50:
                            login_heslo += event.unicode

                # zmena klavesy pro skok nebo navrat z nastaveni
                elif stav == "settings":
                    if ceka_na_klavesu:
                        if event.key != pygame.K_ESCAPE:
                            fly_up_key = event.key
                            if auth_token:
                                try:
                                    posli_json(
                                        SERVER_URL + "/api/keybind",
                                        {"token": auth_token, "key_binds": pygame.key.name(fly_up_key)},
                                    )
                                except Exception:
                                    pass
                        ceka_na_klavesu = False
                    elif event.key == pygame.K_ESCAPE:
                        stav = "menu"

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # klikani na tlacitka a policka v loginu
                if stav == "login":
                    if box_jmeno.collidepoint(event.pos):
                        vybrane_pole = "jmeno"
                    elif box_heslo.collidepoint(event.pos):
                        vybrane_pole = "heslo"
                    elif btn_login.collidepoint(event.pos):
                        if login_jmeno.strip() == "" or login_heslo == "":
                            login_zprava = "ZADEJ JMENO I HESLO"
                        else:
                            try:
                                data = posli_json(
                                    SERVER_URL + "/api/login",
                                    {"username": login_jmeno.strip(), "password": login_heslo},
                                )
                                if data.get("success"):
                                    auth_token = data["token"]
                                    jmeno_hrace = data.get("username", login_jmeno.strip())
                                    try:
                                        fly_up_key = pygame.key.key_code(data.get("key_binds", "up"))
                                    except ValueError:
                                        fly_up_key = pygame.K_UP
                                    login_heslo = ""
                                    login_zprava = ""
                                    stav = "menu"
                                else:
                                    login_zprava = "SPATNE JMENO NEBO HESLO"
                            except Exception:
                                login_zprava = "SERVER NENI DOSTUPNY"
                    elif btn_reg.collidepoint(event.pos):
                        webbrowser.open(SERVER_URL + "/registrace")
                    elif skip_rect.collidepoint(event.pos):
                        auth_token = None
                        jmeno_hrace = "HOST"
                        stav = "menu"

                # klikani na tlacitka v hlavnim menu
                elif stav == "menu":
                    if start_tlacitko.collidepoint(event.pos):
                        vysledek = spust_hru(screen, fly_up_key, auth_token, jmeno_hrace)
                        if vysledek == "quit":
                            run = False
                    elif settings_tlacitko.collidepoint(event.pos):
                        stav = "settings"
                    elif exit_tlacitko.collidepoint(event.pos):
                        run = False
                    elif web_rect.collidepoint(event.pos):
                        webbrowser.open(SERVER_URL)
                    elif auth_rect.collidepoint(event.pos):
                        auth_token = None
                        jmeno_hrace = "HOST"
                        fly_up_key = pygame.K_UP
                        login_zprava = ""
                        stav = "login"

                # klikani na tlacitka v nastaveni
                elif stav == "settings":
                    if bind_tlacitko.collidepoint(event.pos):
                        ceka_na_klavesu = True
                    elif back_tlacitko.collidepoint(event.pos):
                        ceka_na_klavesu = False
                        stav = "menu"

        # vykresleni pozadi a aktualni obrazovky
        screen.blit(pozadi, (0, 0))

        if stav == "login":
            screen.blit(title, title.get_rect(center=(400, 105)))

            screen.blit(small_font.render("USERNAME:", True, (255, 255, 255)), (220, 188))
            screen.blit(small_font.render("PASSWORD:", True, (255, 255, 255)), (220, 278))

            # jen cerne obdelniky bez zvyrazneni okraje
            pygame.draw.rect(screen, (0, 0, 0), box_jmeno)
            pygame.draw.rect(screen, (0, 0, 0), box_heslo)

            screen.blit(small_font.render(login_jmeno, True, (255, 255, 255)), (230, 227))
            screen.blit(small_font.render("*" * len(login_heslo), True, (255, 255, 255)), (230, 317))

            pygame.draw.rect(screen, (45, 145, 75), btn_login)
            pygame.draw.rect(screen, (50, 95, 165), btn_reg)
            t_log = small_font.render("LOGIN", True, (255, 255, 255))
            t_reg = small_font.render("REGISTER", True, (255, 255, 255))
            screen.blit(t_log, t_log.get_rect(center=btn_login.center))
            screen.blit(t_reg, t_reg.get_rect(center=btn_reg.center))

            if login_zprava != "":
                msg = small_font.render(login_zprava, True, (255, 110, 110))
                screen.blit(msg, msg.get_rect(center=(400, 468)))

            screen.blit(skip_surf, skip_rect)

        elif stav == "menu":
            screen.blit(title, title.get_rect(center=(400, 120)))
            screen.blit(start_obr, start_tlacitko)
            screen.blit(settings_obr, settings_tlacitko)
            screen.blit(exit_obr, exit_tlacitko)
            screen.blit(web_surf, web_rect)
            screen.blit(auth_surf, auth_rect)

        elif stav == "settings":
            screen.blit(settings_obr, settings_nadpis)
            screen.blit(bind_text, bind_tlacitko)
            screen.blit(back_text, back_tlacitko)

        pygame.display.flip()

    # po zavreni hry vypne i webovy server na pozadi
    if web_proces is not None and web_proces.poll() is None:
        web_proces.terminate()
    if flask_log is not None:
        flask_log.close()
    pygame.quit()


if __name__ == "__main__":
    spust_menu()
