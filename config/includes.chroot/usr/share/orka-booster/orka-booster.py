#!/usr/bin/env python3
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine

if "--daemon" in sys.argv:
    engine.run_daemon()
    sys.exit(0)

sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka
from orka import GLib, Gtk

TEXTS = {
    "en": {
        "title": "Orka Game Booster", "subtitle": "Turns on with your game and puts everything back after",
        "p_games": "Games", "p_settings": "Settings",
        "p_games_sub": "Games from Steam, Lutris and Heroic show up here by themselves. Changes work from the next start of the game.",
        "st_off": "Game Booster is off", "st_off_d": "Turn it on and it will start together with your next game.",
        "st_wait": "Ready", "st_wait_d": "Waiting for a game. You don't have to do anything.",
        "st_on": "Boosting: {game}", "st_none": "Nothing could be turned on for this game.",
        "st_dead": "Not running", "st_dead_d": "The background part is not running.", "st_start": "Start",
        "a_power": "performance mode", "a_gamemode": "GameMode", "a_dnd": "do not disturb",
        "col_boost": "Boost", "col_fps": "FPS",
        "empty": "No games found yet", "empty_d": "Install something from Steam, Lutris or Heroic, or add a program yourself.",
        "add": "Add a program", "add_pick": "Pick a game or a program", "refresh": "Refresh", "remove": "Remove from the list",
        "g_boost": "When a game is running", "g_overlay": "On the screen",
        "s_power": "Performance mode", "s_power_d": "The processor runs at full speed. Your normal power mode comes back after the game.",
        "s_power_no": "This computer has no performance mode, so there is nothing to change here.",
        "s_gamemode": "GameMode", "s_gamemode_d": "The game gets faster access to the disk and the screen doesn't turn off.",
        "s_prio": "Higher priority for games", "s_prio_d": "The game gets priority over other programs. Asks for your password once and works after you log in again.",
        "s_dnd": "Do not disturb", "s_dnd_d": "Notifications wait until you finish playing.",
        "s_overlay": "Show FPS in every game", "s_overlay_d": "Works in Vulkan games and in Windows games through Proton. After you turn it on for the first time, log out and log in again. You can also turn it on only for some games.",
        "s_level": "What to show", "l_fps": "Only FPS", "l_temps": "FPS, usage and temperatures", "l_full": "Everything",
        "s_pos": "Where", "pos_tl": "Top left", "pos_tr": "Top right", "pos_bl": "Bottom left", "pos_br": "Bottom right",
        "s_flat": "FPS in Steam, Lutris and Heroic from Flathub", "s_flat_d": "Apps from Flathub need their own add-on to show FPS. Found: {apps}.",
        "s_flat_btn": "Install the add-on",
        "fl_q": "Download the FPS add-on?", "fl_q2": "Apps from Flathub ({apps}) need their own small add-on to show FPS.",
        "fl_yes": "Download", "fl_no": "Not now", "fl_ok": "The add-on is ready",
        "fl_ok2": "Close {apps} completely and open it again. After that, FPS shows up in games.", "s_flat_ok": "Installed",
        "relog": "Log out and log in again", "relog_d": "The FPS overlay starts working after that.",
    },
    "pl": {
        "title": "Orka Game Booster", "subtitle": "Włącza się razem z grą, a potem wszystko wraca do normy",
        "p_games": "Gry", "p_settings": "Ustawienia",
        "p_games_sub": "Gry ze Steama, Lutrisa i Heroica pojawiają się tu same. Zmiany działają od następnego uruchomienia gry.",
        "st_off": "Game Booster jest wyłączony", "st_off_d": "Włącz go, a ruszy razem z następną grą.",
        "st_wait": "Gotowy", "st_wait_d": "Czeka na grę. Nie musisz nic robić.",
        "st_on": "Przyspiesza: {game}", "st_none": "Dla tej gry nie udało się nic włączyć.",
        "st_dead": "Nie działa", "st_dead_d": "Część działająca w tle nie jest uruchomiona.", "st_start": "Uruchom",
        "a_power": "tryb wydajności", "a_gamemode": "GameMode", "a_dnd": "nie przeszkadzać",
        "col_boost": "Boost", "col_fps": "FPS",
        "empty": "Nie ma jeszcze żadnych gier", "empty_d": "Zainstaluj coś ze Steama, Lutrisa albo Heroica, albo dodaj program ręcznie.",
        "add": "Dodaj program", "add_pick": "Wybierz grę albo program", "refresh": "Odśwież", "remove": "Usuń z listy",
        "g_boost": "Kiedy działa gra", "g_overlay": "Na ekranie",
        "s_power": "Tryb wydajności", "s_power_d": "Procesor działa z pełną prędkością. Po grze wraca twój zwykły tryb zasilania.",
        "s_power_no": "Ten komputer nie ma trybu wydajności, więc nie ma tu czego zmieniać.",
        "s_gamemode": "GameMode", "s_gamemode_d": "Gra szybciej dostaje się do dysku, a ekran się nie wygasza.",
        "s_prio": "Wyższy priorytet gier", "s_prio_d": "Gra ma pierwszeństwo przed innymi programami. Raz zapyta o hasło, a zadziała po ponownym zalogowaniu.",
        "s_dnd": "Nie przeszkadzać", "s_dnd_d": "Powiadomienia czekają, aż skończysz grać.",
        "s_overlay": "Pokazuj FPS w każdej grze", "s_overlay_d": "Działa w grach na Vulkanie i w grach z Windowsa przez Protona. Po pierwszym włączeniu wyloguj się i zaloguj. Możesz też włączyć to tylko w wybranych grach.",
        "s_level": "Co pokazywać", "l_fps": "Tylko FPS", "l_temps": "FPS, użycie i temperatury", "l_full": "Wszystko",
        "s_pos": "Gdzie", "pos_tl": "Lewy górny róg", "pos_tr": "Prawy górny róg", "pos_bl": "Lewy dolny róg", "pos_br": "Prawy dolny róg",
        "s_flat": "FPS w Steamie, Lutrisie i Heroicu z Flathuba", "s_flat_d": "Programy z Flathuba potrzebują do FPS własnego dodatku. Znalezione: {apps}.",
        "s_flat_btn": "Zainstaluj dodatek",
        "fl_q": "Pobrać dodatek do FPS?", "fl_q2": "Programy z Flathuba ({apps}) potrzebują do FPS własnego małego dodatku.",
        "fl_yes": "Pobierz", "fl_no": "Nie teraz", "fl_ok": "Dodatek gotowy",
        "fl_ok2": "Zamknij całkiem {apps} i otwórz od nowa. Potem w grach będzie widać FPS.", "s_flat_ok": "Zainstalowany",
        "relog": "Wyloguj się i zaloguj ponownie", "relog_d": "Dopiero wtedy FPS zacznie się pokazywać.",
    },
    "de": {
        "title": "Orka Game Booster", "subtitle": "Startet mit deinem Spiel und stellt danach alles zurück",
        "p_games": "Spiele", "p_settings": "Einstellungen",
        "p_games_sub": "Spiele aus Steam, Lutris und Heroic erscheinen hier von selbst. Änderungen gelten ab dem nächsten Start des Spiels.",
        "st_off": "Game Booster ist aus", "st_off_d": "Schalte ihn ein, dann startet er mit deinem nächsten Spiel.",
        "st_wait": "Bereit", "st_wait_d": "Wartet auf ein Spiel. Du musst nichts tun.",
        "st_on": "Beschleunigt: {game}", "st_none": "Für dieses Spiel konnte nichts eingeschaltet werden.",
        "st_dead": "Läuft nicht", "st_dead_d": "Der Hintergrunddienst läuft nicht.", "st_start": "Starten",
        "a_power": "Leistungsmodus", "a_gamemode": "GameMode", "a_dnd": "nicht stören",
        "col_boost": "Boost", "col_fps": "FPS",
        "empty": "Noch keine Spiele gefunden", "empty_d": "Installiere etwas aus Steam, Lutris oder Heroic oder füge selbst ein Programm hinzu.",
        "add": "Programm hinzufügen", "add_pick": "Spiel oder Programm auswählen", "refresh": "Aktualisieren", "remove": "Aus der Liste entfernen",
        "g_boost": "Während ein Spiel läuft", "g_overlay": "Auf dem Bildschirm",
        "s_power": "Leistungsmodus", "s_power_d": "Der Prozessor läuft mit voller Geschwindigkeit. Nach dem Spiel gilt wieder dein normaler Energiemodus.",
        "s_power_no": "Dieser Computer hat keinen Leistungsmodus, hier gibt es nichts zu ändern.",
        "s_gamemode": "GameMode", "s_gamemode_d": "Das Spiel kommt schneller an die Festplatte und der Bildschirm geht nicht aus.",
        "s_prio": "Höhere Priorität für Spiele", "s_prio_d": "Das Spiel kommt vor anderen Programmen. Fragt einmal nach dem Passwort und gilt nach dem nächsten Anmelden.",
        "s_dnd": "Nicht stören", "s_dnd_d": "Benachrichtigungen warten, bis du fertig gespielt hast.",
        "s_overlay": "FPS in jedem Spiel anzeigen", "s_overlay_d": "Geht in Vulkan-Spielen und in Windows-Spielen über Proton. Melde dich nach dem ersten Einschalten ab und wieder an. Du kannst es auch nur für einzelne Spiele einschalten.",
        "s_level": "Was anzeigen", "l_fps": "Nur FPS", "l_temps": "FPS, Auslastung und Temperaturen", "l_full": "Alles",
        "s_pos": "Wo", "pos_tl": "Oben links", "pos_tr": "Oben rechts", "pos_bl": "Unten links", "pos_br": "Unten rechts",
        "s_flat": "FPS in Steam, Lutris und Heroic von Flathub", "s_flat_d": "Apps von Flathub brauchen dafür ein eigenes Add-on. Gefunden: {apps}.",
        "s_flat_btn": "Add-on installieren",
        "fl_q": "FPS-Add-on herunterladen?", "fl_q2": "Apps von Flathub ({apps}) brauchen ein eigenes kleines Add-on, um FPS zu zeigen.",
        "fl_yes": "Herunterladen", "fl_no": "Nicht jetzt", "fl_ok": "Das Add-on ist bereit",
        "fl_ok2": "Beende {apps} ganz und öffne es neu. Danach siehst du die FPS in Spielen.", "s_flat_ok": "Installiert",
        "relog": "Melde dich ab und wieder an", "relog_d": "Erst danach werden die FPS angezeigt.",
    },
    "fr": {
        "title": "Orka Game Booster", "subtitle": "S'active avec ton jeu et remet tout en place après",
        "p_games": "Jeux", "p_settings": "Réglages",
        "p_games_sub": "Les jeux de Steam, Lutris et Heroic apparaissent ici tout seuls. Les changements comptent au prochain lancement du jeu.",
        "st_off": "Game Booster est désactivé", "st_off_d": "Active-le et il démarrera avec ton prochain jeu.",
        "st_wait": "Prêt", "st_wait_d": "Il attend un jeu. Tu n'as rien à faire.",
        "st_on": "Accélère : {game}", "st_none": "Rien n'a pu être activé pour ce jeu.",
        "st_dead": "Arrêté", "st_dead_d": "Le service en arrière-plan ne tourne pas.", "st_start": "Démarrer",
        "a_power": "mode performance", "a_gamemode": "GameMode", "a_dnd": "ne pas déranger",
        "col_boost": "Boost", "col_fps": "FPS",
        "empty": "Pas encore de jeux", "empty_d": "Installe quelque chose avec Steam, Lutris ou Heroic, ou ajoute un programme toi-même.",
        "add": "Ajouter un programme", "add_pick": "Choisis un jeu ou un programme", "refresh": "Actualiser", "remove": "Retirer de la liste",
        "g_boost": "Quand un jeu tourne", "g_overlay": "À l'écran",
        "s_power": "Mode performance", "s_power_d": "Le processeur tourne à pleine vitesse. Ton mode habituel revient après le jeu.",
        "s_power_no": "Cet ordinateur n'a pas de mode performance, il n'y a rien à changer ici.",
        "s_gamemode": "GameMode", "s_gamemode_d": "Le jeu accède plus vite au disque et l'écran ne s'éteint pas.",
        "s_prio": "Priorité plus haute pour les jeux", "s_prio_d": "Le jeu passe avant les autres programmes. Demande ton mot de passe une fois et marche après la prochaine connexion.",
        "s_dnd": "Ne pas déranger", "s_dnd_d": "Les notifications attendent la fin de la partie.",
        "s_overlay": "Afficher les FPS dans tous les jeux", "s_overlay_d": "Marche dans les jeux Vulkan et les jeux Windows avec Proton. Après la première activation, déconnecte-toi puis reconnecte-toi. Tu peux aussi l'activer seulement pour certains jeux.",
        "s_level": "Quoi afficher", "l_fps": "Seulement les FPS", "l_temps": "FPS, utilisation et températures", "l_full": "Tout",
        "s_pos": "Où", "pos_tl": "En haut à gauche", "pos_tr": "En haut à droite", "pos_bl": "En bas à gauche", "pos_br": "En bas à droite",
        "s_flat": "FPS dans Steam, Lutris et Heroic de Flathub", "s_flat_d": "Les applis de Flathub ont besoin de leur propre module. Trouvé : {apps}.",
        "s_flat_btn": "Installer le module",
        "fl_q": "Télécharger le module FPS ?", "fl_q2": "Les applis de Flathub ({apps}) ont besoin de leur propre petit module pour afficher les FPS.",
        "fl_yes": "Télécharger", "fl_no": "Pas maintenant", "fl_ok": "Le module est prêt",
        "fl_ok2": "Ferme complètement {apps} et rouvre-le. Ensuite, les FPS s'affichent dans les jeux.", "s_flat_ok": "Installé",
        "relog": "Déconnecte-toi puis reconnecte-toi", "relog_d": "Les FPS s'afficheront seulement après.",
    },
}

HELPER = "/usr/sbin/orka-centrum-helper"
FLATPAK_NAMES = {"com.valvesoftware.Steam": "Steam", "net.lutris.Lutris": "Lutris",
                 "com.heroicgameslauncher.hgl": "Heroic"}


def prio_on():
    return engine.ours(engine.GAMEMODE_INI) and "renice=10" in engine.read_text(engine.GAMEMODE_INI)


class OrkaBooster(orka.PagedWindow):
    def __init__(self):
        t = orka.Texts(TEXTS)
        super().__init__("orka-booster", t["title"], t["subtitle"], "orka-booster")
        self.t = t
        self.cfg = engine.load_config()
        self.lock = False
        self.flat_btn = None
        self.add_page("games", t["p_games"], "games", self.page_games(), t["p_games_sub"])
        self.add_page("settings", t["p_settings"], "settings", self.page_settings())
        self.show_all()
        self.refresh_status()
        GLib.timeout_add_seconds(2, self.refresh_status)


    def save(self, key=None, value=None):
        if key is not None:
            self.cfg[key] = value
        engine.save_config(self.cfg)

    def switch(self, state, callback, *args):
        sw = Gtk.Switch()
        sw.set_valign(Gtk.Align.CENTER)
        sw.set_active(state)

        def changed(s, _param):
            if not self.lock:
                GLib.idle_add(lambda: callback(s, *args) and False)
        sw.connect("notify::active", changed)
        return sw

    def row(self, title, text, widget):
        box = Gtk.Box(spacing=14)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.pack_start(orka.label(title, "big"), False, False, 0)
        texts.pack_start(orka.label(text, "dim", wrap=True), False, False, 0)
        box.pack_start(texts, True, True, 0)
        if widget is not None:
            box.pack_end(widget, False, False, 0)
        return orka.card(box)


    def page_games(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        status = Gtk.Box(spacing=16)
        icon = Gtk.Image.new_from_icon_name("orka-booster", Gtk.IconSize.DIALOG)
        icon.set_pixel_size(48)
        status.pack_start(icon, False, False, 0)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.set_valign(Gtk.Align.CENTER)
        self.st_title = orka.label("", "big")
        self.st_text = orka.label("", "dim", wrap=True)
        texts.pack_start(self.st_title, False, False, 0)
        texts.pack_start(self.st_text, False, False, 0)
        status.pack_start(texts, True, True, 0)
        self.main_switch = self.switch(self.cfg["enabled"], self.on_enabled)
        status.pack_end(self.main_switch, False, False, 0)
        self.st_start = orka.button(self.t["st_start"], "primary", self.start_daemon)
        self.st_start.set_valign(Gtk.Align.CENTER)
        self.st_start.set_no_show_all(True)
        status.pack_end(self.st_start, False, False, 0)
        page.pack_start(orka.card(status), False, False, 0)

        self.games_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        page.pack_start(self.games_box, False, False, 0)
        self.fill_games()

        buttons = Gtk.Box(spacing=10)
        buttons.pack_start(orka.button(self.t["add"], "ghost", self.add_program), False, False, 0)
        buttons.pack_start(orka.button(self.t["refresh"], "ghost", self.fill_games), False, False, 0)
        page.pack_start(buttons, False, False, 4)
        return page

    def fill_games(self):
        for child in self.games_box.get_children():
            self.games_box.remove(child)
        games = engine.all_games(self.cfg)
        if not games:
            self.games_box.pack_start(self.row(self.t["empty"], self.t["empty_d"], None), False, False, 0)
        for game in games:
            self.games_box.pack_start(self.game_row(game), False, False, 0)
        self.games_box.show_all()

    def game_row(self, game):
        box = Gtk.Box(spacing=18)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.set_valign(Gtk.Align.CENTER)
        name = orka.label(game["name"], "big")
        name.set_max_width_chars(44)
        name.set_ellipsize(3)
        texts.pack_start(name, False, False, 0)
        texts.pack_start(orka.label(game["source"] or game["exe"], "dim"), False, False, 0)
        box.pack_start(texts, True, True, 0)
        if game["id"].startswith("custom:"):
            remove = orka.button("", "ghost", self.remove_program, game)
            remove.set_image(Gtk.Image.new_from_icon_name("edit-delete-symbolic", Gtk.IconSize.BUTTON))
            remove.set_tooltip_text(self.t["remove"])
            remove.set_valign(Gtk.Align.CENTER)
            box.pack_end(remove, False, False, 0)
        for key, text in (("overlay", "col_fps"), ("boost", "col_boost")):
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            col.set_valign(Gtk.Align.CENTER)
            col.pack_start(orka.label(self.t[text], "dim", xalign=0.5), False, False, 0)
            col.pack_start(self.switch(engine.game_option(self.cfg, game["id"], key), self.on_game, game, key),
                           False, False, 0)
            box.pack_end(col, False, False, 0)
        return orka.card(box)

    def on_game(self, sw, game, key):
        self.cfg["games"].setdefault(game["id"], {})[key] = sw.get_active()
        self.save()
        if key == "overlay":
            self.overlay_changed(sw.get_active(), game["source"])

    def add_program(self):
        dialog = Gtk.FileChooserNative.new(self.t["add_pick"], self, Gtk.FileChooserAction.OPEN, None, None)
        answer = dialog.run()
        path = dialog.get_filename() if answer == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if path and all(g.get("path") != path for g in self.cfg["custom"]):
            name = os.path.splitext(os.path.basename(path))[0]
            self.cfg["custom"].append({"name": name, "path": path})
            self.save()
            self.fill_games()

    def remove_program(self, game):
        self.cfg["custom"] = [g for g in self.cfg["custom"] if g.get("path") != game["exe"]]
        self.cfg["games"].pop(game["id"], None)
        self.save()
        self.fill_games()


    def on_enabled(self, sw):
        self.save("enabled", sw.get_active())
        if sw.get_active() and engine.daemon_running() is None:
            self.start_daemon()
        self.refresh_status()

    def start_daemon(self):
        subprocess.Popen([sys.executable, os.path.abspath(__file__), "--daemon"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def refresh_status(self):
        status = engine.daemon_running()
        self.st_start.set_visible(self.cfg["enabled"] and status is None)
        if not self.cfg["enabled"]:
            title, text = self.t["st_off"], self.t["st_off_d"]
        elif status is None:
            title, text = self.t["st_dead"], self.t["st_dead_d"]
        elif status.get("game"):
            title = self.t["st_on"].format(game=status["game"])
            active = [self.t["a_" + a] for a in status.get("active", [])]
            text = ", ".join(active) if active else self.t["st_none"]
        else:
            title, text = self.t["st_wait"], self.t["st_wait_d"]
        self.st_title.set_text(title)
        self.st_text.set_text(text)
        return True


    def page_settings(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        page.pack_start(orka.label(self.t["g_boost"], "section"), False, False, 0)
        has_power = "performance" in orka.output(["powerprofilesctl", "list"], 5)
        for key in ("power", "gamemode", "dnd"):
            missing = key == "power" and not has_power
            sw = self.switch(self.cfg[key] and not missing, lambda s, k: self.save(k, s.get_active()), key)
            sw.set_sensitive(not missing)
            text = self.t["s_power_no" if missing else "s_%s_d" % key]
            page.pack_start(self.row(self.t["s_" + key], text, sw), False, False, 0)
        prio = self.switch(prio_on(), self.on_prio)
        prio.set_sensitive(not orka.IS_LIVE and (engine.ours(engine.GAMEMODE_INI)
                                                 or not os.path.exists(engine.GAMEMODE_INI)))
        page.pack_start(self.row(self.t["s_prio"], self.t["s_prio_d"], prio), False, False, 0)

        page.pack_start(orka.label(self.t["g_overlay"], "section"), False, False, 6)
        page.pack_start(self.row(self.t["s_overlay"], self.t["s_overlay_d"],
                                 self.switch(self.cfg["overlay"], self.on_overlay)), False, False, 0)
        grid = Gtk.Grid(column_spacing=18, row_spacing=10)
        for i, (key, text, options) in enumerate((
                ("overlay_level", "s_level", (("fps", "l_fps"), ("temps", "l_temps"), ("full", "l_full"))),
                ("overlay_pos", "s_pos", (("top-left", "pos_tl"), ("top-right", "pos_tr"),
                                          ("bottom-left", "pos_bl"), ("bottom-right", "pos_br"))))):
            name = orka.label(self.t[text], "text")
            name.set_hexpand(True)
            combo = Gtk.ComboBoxText()
            for value, label in options:
                combo.append(value, self.t[label])
            combo.set_active_id(self.cfg[key])
            combo.connect("changed", lambda c, k: self.save(k, c.get_active_id()), key)
            grid.attach(name, 0, i, 1, 1)
            grid.attach(combo, 1, i, 1, 1)
        page.pack_start(orka.card(grid), False, False, 0)

        launchers = engine.flatpak_launchers(orka.output)
        if launchers:
            self.flat_btn = orka.button(self.t["s_flat_btn"], "ghost", self.install_addon, launchers)
            self.flat_btn.set_valign(Gtk.Align.CENTER)
            page.pack_start(self.row(self.t["s_flat"], self.t["s_flat_d"].format(apps=self.names(launchers)), self.flat_btn),
                            False, False, 0)
            self.mark_addon(engine.flatpak_missing(orka.output, launchers))
        return page

    @staticmethod
    def names(launchers):
        return ", ".join(FLATPAK_NAMES[a] for a, _v in launchers)

    def mark_addon(self, missing):
        if self.flat_btn is not None:
            self.flat_btn.set_label(self.t["s_flat_btn" if missing else "s_flat_ok"])
            self.flat_btn.set_sensitive(bool(missing))

    def on_overlay(self, sw):
        self.save("overlay", sw.get_active())
        self.overlay_changed(sw.get_active())
        self.fill_games()

    def overlay_changed(self, on, source=None):
        launchers = [] if orka.IS_LIVE else [x for x in engine.flatpak_launchers(orka.output)
                                             if source in (None, FLATPAK_NAMES[x[0]])]
        native = source is None or not launchers
        if on and native and not orka.IS_LIVE and not shutil.which("mangohud"):
            orka.run_in_terminal(self, ["sudo", "sh", "-c", orka.APT_UPDATE + "; " + orka.APT + " install -y mangohud"], self.t,
                                 lambda: shutil.which("mangohud") and self.set_overlay(True, native, launchers) and False)
            return
        self.set_overlay(on, native, launchers)

    def set_overlay(self, on, native, launchers):
        first = on and native and not os.path.exists(engine.MANGO_ENV)
        if not (engine.daemon_running() or {}).get("game"):
            engine.apply_overlay(self.cfg)
        engine.flatpak_switch(self.cfg, orka.output)
        missing = engine.flatpak_missing(orka.output, launchers) if on and launchers else []
        if missing and self.confirm(self.t["fl_q"], self.t["fl_q2"].format(apps=self.names(missing)),
                                    self.t["fl_yes"], self.t["fl_no"]):
            self.install_addon(missing, first)
        elif first:
            self.message(self.t["relog"], self.t["relog_d"])

    def install_addon(self, launchers, relog=False):
        def done():
            missing = engine.flatpak_missing(orka.output, launchers)
            self.mark_addon(missing)
            if relog:
                self.message(self.t["relog"], self.t["relog_d"])
            elif not missing:
                self.message(self.t["fl_ok"], self.t["fl_ok2"].format(apps=self.names(launchers)))
            return False
        orka.run_in_terminal(self, ["sh", "-c", engine.flatpak_overlay_script(launchers, self.cfg)], self.t, done)

    def on_prio(self, sw):
        if not sw.get_active():
            if engine.ours(engine.GAMEMODE_INI):
                os.remove(engine.GAMEMODE_INI)
            return

        def done():
            if "gamemode" in orka.output(["id", "-Gn", str(os.getuid())], 5).split():
                engine.write_file(engine.GAMEMODE_INI, engine.MARK + "\n[general]\nrenice=10\n")
            self.lock = True
            sw.set_active(prio_on())
            self.lock = False
        orka.run_in_terminal(self, ["sudo", HELPER, "gamegroup"], self.t, done)


if __name__ == "__main__":
    OrkaBooster()
    orka.run()
