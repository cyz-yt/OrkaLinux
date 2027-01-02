#!/usr/bin/env python3
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka
import server
from orka import Gdk, GLib, Gtk

TEXTS = {
    "en": {
        "title": "Orka Drop", "subtitle": "Files between your phone and this computer, no app needed",
        "p_phone": "Phone", "p_in": "Received",
        "how": "Scan the code with your phone's camera",
        "how_d": "The phone has to be on the same Wi-Fi or network as this computer. A page opens in its browser, and you can send files both ways.",
        "wait": "Waiting for a phone", "on": "Phone connected",
        "safe": "Only someone with this code can connect, and only while this window is open. Use it at home, not on public Wi-Fi.",
        "copy": "Copy the address", "fresh": "New QR code", "fresh_d": "The old code stops working right away", "copied": "Copied",
        "no_net": "No network", "no_net_d": "Connect to Wi-Fi or plug in a cable, and the code will show up here.",
        "no_port": "Orka Drop couldn't start", "no_port_d": "Ports 47800-47809 are taken by another program.",
        "fw": "First, let your phone through the firewall", "fw_d": "Without it the page would keep loading on the phone. You do it once: it opens only for your home network and asks for your password. The QR code shows up right after.",
        "fw_skip": "Show the code anyway",
        "fw_btn": "Allow",
        "vm": "Running in a virtual machine", "vm_d": "If the page keeps loading on your phone, set this machine's network to Bridged instead of NAT, then scan the new code.",
        "to": "For the phone", "to_d": "Drop files here or add them with the button. They show up on the phone right away.",
        "add": "Add files", "add_pick": "Files for the phone", "remove": "Remove from the list", "taken": "Downloaded",
        "text_t": "Send a link or text", "text_d": "Type it or paste it here. It shows up on the page on your phone, where you can open the link or copy the text.",
        "text_hint": "For example a web address or a note", "text_btn": "Send", "text_ok": "On the phone now",
        "in_d": "Everything from the phone is saved in: {folder}",
        "open_dir": "Open the folder", "change_dir": "Change the folder", "pick_dir": "Where to save files from the phone",
        "in_empty": "Nothing here yet", "in_empty_d": "Files and text you send from the phone will show up here.",
        "open": "Open", "copy_text": "Copy", "text": "Text", "failed": "Interrupted", "nospace": "Not saved, check the free space and the folder",
        "got_file": "File from the phone", "got_text": "Text from the phone",
    },
    "pl": {
        "title": "Orka Drop", "subtitle": "Pliki między telefonem a komputerem, bez żadnej aplikacji",
        "p_phone": "Telefon", "p_in": "Odebrane",
        "how": "Zeskanuj kod aparatem w telefonie",
        "how_d": "Telefon musi być w tej samej sieci Wi-Fi co komputer. W przeglądarce otworzy się strona, przez którą wyślesz pliki w obie strony.",
        "wait": "Czeka na telefon", "on": "Telefon połączony",
        "safe": "Połączy się tylko ktoś, kto ma ten kod, i tylko gdy to okno jest otwarte. Używaj w domu, nie w publicznym Wi-Fi.",
        "copy": "Kopiuj adres", "fresh": "Nowy kod QR", "fresh_d": "Stary kod od razu przestaje działać", "copied": "Skopiowano",
        "no_net": "Brak sieci", "no_net_d": "Połącz się z Wi-Fi albo podłącz kabel, a kod się tu pojawi.",
        "no_port": "Orka Drop nie mógł wystartować", "no_port_d": "Porty 47800-47809 zajmuje inny program.",
        "fw": "Najpierw wpuść telefon przez zaporę", "fw_d": "Bez tego strona w telefonie ładowałaby się bez końca. Robisz to raz: otworzy się tylko dla sieci domowej i zapyta o hasło. Kod QR pojawi się zaraz potem.",
        "fw_skip": "Pokaż kod mimo to",
        "fw_btn": "Pozwól",
        "vm": "To maszyna wirtualna", "vm_d": "Jeśli strona w telefonie ładuje się bez końca, zmień sieć tej maszyny z NAT na Bridged (mostkowana) i zeskanuj nowy kod.",
        "to": "Dla telefonu", "to_d": "Upuść tu pliki albo dodaj je przyciskiem. Od razu widać je w telefonie.",
        "add": "Dodaj pliki", "add_pick": "Pliki dla telefonu", "remove": "Usuń z listy", "taken": "Pobrane",
        "text_t": "Wyślij link albo tekst", "text_d": "Wpisz go albo wklej. Pojawi się na stronie w telefonie, a tam otworzysz link albo skopiujesz tekst.",
        "text_hint": "Na przykład adres strony albo notatka", "text_btn": "Wyślij", "text_ok": "Jest już w telefonie",
        "in_d": "Wszystko z telefonu trafia do: {folder}",
        "open_dir": "Otwórz folder", "change_dir": "Zmień folder", "pick_dir": "Gdzie zapisywać pliki z telefonu",
        "in_empty": "Jeszcze nic tu nie ma", "in_empty_d": "Tu pojawią się pliki i teksty wysłane z telefonu.",
        "open": "Otwórz", "copy_text": "Kopiuj", "text": "Tekst", "failed": "Przerwane", "nospace": "Nie zapisano, sprawdź wolne miejsce i folder",
        "got_file": "Plik z telefonu", "got_text": "Tekst z telefonu",
    },
    "de": {
        "title": "Orka Drop", "subtitle": "Dateien zwischen Handy und Computer, ganz ohne App",
        "p_phone": "Handy", "p_in": "Empfangen",
        "how": "Scanne den Code mit der Handykamera",
        "how_d": "Das Handy muss im selben WLAN oder Netzwerk sein wie dieser Computer. Im Browser öffnet sich eine Seite, über die du Dateien in beide Richtungen schickst.",
        "wait": "Wartet auf ein Handy", "on": "Handy verbunden",
        "safe": "Nur wer diesen Code hat, kann sich verbinden, und nur solange dieses Fenster offen ist. Benutze es zu Hause, nicht im öffentlichen WLAN.",
        "copy": "Adresse kopieren", "fresh": "Neuer QR-Code", "fresh_d": "Der alte Code gilt sofort nicht mehr", "copied": "Kopiert",
        "no_net": "Kein Netzwerk", "no_net_d": "Verbinde dich mit dem WLAN oder stecke ein Kabel ein, dann erscheint hier der Code.",
        "no_port": "Orka Drop konnte nicht starten", "no_port_d": "Die Ports 47800-47809 sind von einem anderen Programm belegt.",
        "fw": "Lass dein Handy zuerst durch die Firewall", "fw_d": "Sonst würde die Seite auf dem Handy endlos laden. Das machst du nur einmal: Es gilt nur für dein Heimnetz und fragt nach dem Passwort. Der QR-Code erscheint gleich danach.",
        "fw_skip": "Code trotzdem zeigen",
        "fw_btn": "Erlauben",
        "vm": "Das ist eine virtuelle Maschine", "vm_d": "Lädt die Seite auf dem Handy endlos? Stell das Netzwerk dieser Maschine von NAT auf Bridged (Netzwerkbrücke) um und scanne den neuen Code.",
        "to": "Für das Handy", "to_d": "Zieh Dateien hierher oder füge sie mit dem Knopf hinzu. Auf dem Handy erscheinen sie sofort.",
        "add": "Dateien hinzufügen", "add_pick": "Dateien für das Handy", "remove": "Aus der Liste entfernen", "taken": "Heruntergeladen",
        "text_t": "Einen Link oder Text senden", "text_d": "Tippe ihn ein oder füge ihn ein. Er erscheint auf der Seite im Handy, und dort öffnest du den Link oder kopierst den Text.",
        "text_hint": "Zum Beispiel eine Webadresse oder eine Notiz", "text_btn": "Senden", "text_ok": "Ist jetzt auf dem Handy",
        "in_d": "Alles vom Handy landet in: {folder}",
        "open_dir": "Ordner öffnen", "change_dir": "Ordner ändern", "pick_dir": "Wohin mit den Dateien vom Handy",
        "in_empty": "Noch nichts da", "in_empty_d": "Hier erscheinen Dateien und Texte, die du vom Handy schickst.",
        "open": "Öffnen", "copy_text": "Kopieren", "text": "Text", "failed": "Abgebrochen", "nospace": "Nicht gespeichert, prüfe den freien Platz und den Ordner",
        "got_file": "Datei vom Handy", "got_text": "Text vom Handy",
    },
    "fr": {
        "title": "Orka Drop", "subtitle": "Des fichiers entre ton téléphone et l'ordinateur, sans appli",
        "p_phone": "Téléphone", "p_in": "Reçus",
        "how": "Scanne le code avec l'appareil photo du téléphone",
        "how_d": "Le téléphone doit être sur le même Wi-Fi ou réseau que cet ordinateur. Une page s'ouvre dans son navigateur et tu peux envoyer des fichiers dans les deux sens.",
        "wait": "En attente d'un téléphone", "on": "Téléphone connecté",
        "safe": "Seule une personne qui a ce code peut se connecter, et seulement tant que cette fenêtre est ouverte. À utiliser chez toi, pas sur un Wi-Fi public.",
        "copy": "Copier l'adresse", "fresh": "Nouveau code QR", "fresh_d": "L'ancien code cesse aussitôt de marcher", "copied": "Copié",
        "no_net": "Pas de réseau", "no_net_d": "Connecte-toi au Wi-Fi ou branche un câble, et le code s'affichera ici.",
        "no_port": "Orka Drop n'a pas pu démarrer", "no_port_d": "Les ports 47800-47809 sont pris par un autre programme.",
        "fw": "Laisse d'abord passer ton téléphone dans le pare-feu", "fw_d": "Sinon la page chargerait sans fin sur le téléphone. C'est à faire une seule fois : ouvert seulement pour ton réseau local, avec ton mot de passe. Le code QR apparaît juste après.",
        "fw_skip": "Afficher le code quand même",
        "fw_btn": "Autoriser",
        "vm": "C'est une machine virtuelle", "vm_d": "Si la page charge sans fin sur ton téléphone, passe le réseau de cette machine de NAT à Bridged (accès par pont), puis scanne le nouveau code.",
        "to": "Pour le téléphone", "to_d": "Dépose des fichiers ici ou ajoute-les avec le bouton. Ils apparaissent tout de suite sur le téléphone.",
        "add": "Ajouter des fichiers", "add_pick": "Fichiers pour le téléphone", "remove": "Retirer de la liste", "taken": "Téléchargé",
        "text_t": "Envoyer un lien ou du texte", "text_d": "Tape-le ou colle-le ici. Il apparaît sur la page du téléphone, où tu peux ouvrir le lien ou copier le texte.",
        "text_hint": "Par exemple une adresse web ou une note", "text_btn": "Envoyer", "text_ok": "C'est sur le téléphone",
        "in_d": "Tout ce qui vient du téléphone va dans : {folder}",
        "open_dir": "Ouvrir le dossier", "change_dir": "Changer de dossier", "pick_dir": "Où enregistrer les fichiers du téléphone",
        "in_empty": "Rien pour l'instant", "in_empty_d": "Les fichiers et textes envoyés depuis le téléphone apparaîtront ici.",
        "open": "Ouvrir", "copy_text": "Copier", "text": "Texte", "failed": "Interrompu", "nospace": "Pas enregistré, vérifie l'espace libre et le dossier",
        "got_file": "Fichier du téléphone", "got_text": "Texte du téléphone",
    },
}

PHONE = {
    "en": {"sub": "Connected to your computer", "send": "Send files", "send_d": "photos, videos, anything", "text": "Send text",
           "text_d": "A link or a note", "text_btn": "Send", "text_ok": "Sent and copied on the computer", "from": "From the computer", "get": "Get",
           "empty": "Nothing yet. Add files in Orka Drop on the computer.", "done": "Sent", "failed": "Didn't work, try again",
           "full": "Not enough space on the computer", "lost": "No connection. Is Orka Drop still open on the computer?",
           "photo": "Take a photo", "old": "This code no longer works. Scan the new one on the computer.", "copy": "Copy", "copied": "Copied", "open": "Open", "cancel": "Cancel", "retry": "Try again"},
    "pl": {"sub": "Połączono z komputerem", "send": "Wyślij pliki", "send_d": "zdjęcia, filmy, cokolwiek", "text": "Wyślij tekst",
           "text_d": "Link albo notatka", "text_btn": "Wyślij", "text_ok": "Wysłane i skopiowane w komputerze", "from": "Z komputera", "get": "Pobierz",
           "empty": "Jeszcze nic. Dodaj pliki w Orka Drop w komputerze.", "done": "Wysłane", "failed": "Nie udało się, spróbuj jeszcze raz",
           "full": "Za mało miejsca w komputerze", "lost": "Brak połączenia. Czy Orka Drop jest dalej otwarty w komputerze?",
           "photo": "Zrób zdjęcie", "old": "Ten kod już nie działa. Zeskanuj nowy z komputera.", "copy": "Kopiuj", "copied": "Skopiowano", "open": "Otwórz", "cancel": "Anuluj", "retry": "Spróbuj jeszcze raz"},
    "de": {"sub": "Mit deinem Computer verbunden", "send": "Dateien senden", "send_d": "Fotos, Videos, egal was", "text": "Text senden",
           "text_d": "Ein Link oder eine Notiz", "text_btn": "Senden", "text_ok": "Gesendet und am Computer kopiert", "from": "Vom Computer", "get": "Laden",
           "empty": "Noch nichts. Füge am Computer in Orka Drop Dateien hinzu.", "done": "Gesendet", "failed": "Hat nicht geklappt, versuch es noch mal",
           "full": "Zu wenig Platz auf dem Computer", "lost": "Keine Verbindung. Ist Orka Drop am Computer noch offen?",
           "photo": "Foto aufnehmen", "old": "Dieser Code gilt nicht mehr. Scanne den neuen am Computer.", "copy": "Kopieren", "copied": "Kopiert", "open": "Öffnen", "cancel": "Abbrechen", "retry": "Noch mal versuchen"},
    "fr": {"sub": "Connecté à ton ordinateur", "send": "Envoyer des fichiers", "send_d": "photos, vidéos, ce que tu veux", "text": "Envoyer du texte",
           "text_d": "Un lien ou une note", "text_btn": "Envoyer", "text_ok": "Envoyé et copié sur l'ordinateur", "from": "De l'ordinateur", "get": "Obtenir",
           "empty": "Rien pour l'instant. Ajoute des fichiers dans Orka Drop sur l'ordinateur.", "done": "Envoyé", "failed": "Ça n'a pas marché, réessaie",
           "full": "Pas assez de place sur l'ordinateur", "lost": "Pas de connexion. Orka Drop est-il toujours ouvert sur l'ordinateur ?",
           "photo": "Prendre une photo", "old": "Ce code ne marche plus. Scanne le nouveau sur l'ordinateur.", "copy": "Copier", "copied": "Copié", "open": "Ouvrir", "cancel": "Annuler", "retry": "Réessayer"},
    "es": {"sub": "Conectado a tu ordenador", "send": "Enviar archivos", "send_d": "fotos, vídeos, lo que sea", "text": "Enviar texto",
           "text_d": "Un enlace o una nota", "text_btn": "Enviar", "text_ok": "Enviado y copiado en el ordenador", "from": "Del ordenador", "get": "Bajar",
           "empty": "Nada todavía. Añade archivos en Orka Drop en el ordenador.", "done": "Enviado", "failed": "No ha funcionado, inténtalo otra vez",
           "full": "No hay espacio en el ordenador", "lost": "Sin conexión. ¿Sigue abierto Orka Drop en el ordenador?",
           "photo": "Hacer una foto", "old": "Este código ya no funciona. Escanea el nuevo en el ordenador.", "copy": "Copiar", "copied": "Copiado", "open": "Abrir", "cancel": "Cancelar", "retry": "Intentar otra vez"},
    "it": {"sub": "Connesso al tuo computer", "send": "Invia file", "send_d": "foto, video, quello che vuoi", "text": "Invia testo",
           "text_d": "Un link o una nota", "text_btn": "Invia", "text_ok": "Inviato e copiato sul computer", "from": "Dal computer", "get": "Scarica",
           "empty": "Ancora niente. Aggiungi file in Orka Drop sul computer.", "done": "Inviato", "failed": "Non ha funzionato, riprova",
           "full": "Spazio insufficiente sul computer", "lost": "Nessuna connessione. Orka Drop è ancora aperto sul computer?",
           "photo": "Scatta una foto", "old": "Questo codice non funziona più. Scansiona quello nuovo sul computer.", "copy": "Copia", "copied": "Copiato", "open": "Apri", "cancel": "Annulla", "retry": "Riprova"},
    "pt": {"sub": "Conectado ao seu computador", "send": "Enviar arquivos", "send_d": "fotos, vídeos, o que quiser", "text": "Enviar texto",
           "text_d": "Um link ou uma nota", "text_btn": "Enviar", "text_ok": "Enviado e copiado no computador", "from": "Do computador", "get": "Baixar",
           "empty": "Nada ainda. Adicione arquivos no Orka Drop no computador.", "done": "Enviado", "failed": "Não funcionou, tente de novo",
           "full": "Sem espaço no computador", "lost": "Sem conexão. O Orka Drop ainda está aberto no computador?",
           "photo": "Tirar uma foto", "old": "Este código não funciona mais. Escaneie o novo no computador.", "copy": "Copiar", "copied": "Copiado", "open": "Abrir", "cancel": "Cancelar", "retry": "Tentar de novo"},
    "uk": {"sub": "З'єднано з комп'ютером", "send": "Надіслати файли", "send_d": "фото, відео, що завгодно", "text": "Надіслати текст",
           "text_d": "Посилання або нотатка", "text_btn": "Надіслати", "text_ok": "Надіслано і скопійовано на комп'ютері", "from": "З комп'ютера", "get": "Взяти",
           "empty": "Поки нічого. Додайте файли в Orka Drop на комп'ютері.", "done": "Надіслано", "failed": "Не вдалося, спробуйте ще раз",
           "full": "Замало місця на комп'ютері", "lost": "Немає з'єднання. Чи Orka Drop ще відкритий на комп'ютері?",
           "photo": "Зробити фото", "old": "Цей код більше не діє. Скануйте новий на комп'ютері.", "copy": "Копіювати", "copied": "Скопійовано", "open": "Відкрити", "cancel": "Скасувати", "retry": "Спробувати ще раз"},
}

HELPER = "/usr/sbin/orka-centrum-helper"
CONFIG = os.path.expanduser("~/.config/orkalinux/drop.json")
FIREWALL_DONE = "/var/lib/orkalinux/drop-port"
FIREWALL_READY = "/var/lib/orkalinux/firewall-done"
ICON = "/usr/share/icons/hicolor/scalable/apps/orka-drop.svg"
SOCKET = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "orka-drop.sock")


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000:
            return ("%.1f %s" if unit != "B" and n < 100 else "%.0f %s") % (n, unit)
        n /= 1000
    return "%.1f TB" % n


def download_dir():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            folder = json.load(f).get("folder")
        if folder and os.path.isdir(folder):
            return folder
    except (OSError, ValueError, AttributeError):
        pass
    return GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD) or os.path.expanduser("~")


def firewall_blocks():
    if os.path.exists(FIREWALL_DONE):
        return False
    if not os.path.exists(FIREWALL_READY) and os.path.exists("/usr/sbin/orkalinux-firewall"):
        return True
    try:
        with open("/etc/ufw/ufw.conf", encoding="utf-8") as f:
            return "ENABLED=yes" in f.read()
    except OSError:
        return False


def in_vm():
    try:
        return subprocess.run(["systemd-detect-virt", "--vm", "--quiet"], timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


class QrCode(Gtk.DrawingArea):

    def __init__(self, size=236):
        super().__init__()
        self.set_size_request(size, size)
        self.matrix = []
        self.connect("draw", self.on_draw)

    def set_text(self, text):
        self.matrix = []
        if text:
            try:
                import qrcode
                code = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
                code.add_data(text)
                code.make(fit=True)
                self.matrix = code.get_matrix()
            except ImportError:
                pass
        self.queue_draw()

    def on_draw(self, widget, cr):
        size = min(self.get_allocated_width(), self.get_allocated_height())
        r = 18
        cr.new_sub_path()
        for n, (x, y) in enumerate(((size - r, r), (size - r, size - r), (r, size - r), (r, r))):
            cr.arc(x, y, r, (n - 1) * 1.570796, n * 1.570796)
        cr.close_path()
        cr.set_source_rgb(1, 1, 1)
        cr.fill()
        if not self.matrix:
            return False
        count = len(self.matrix)
        step = max((size - 32) // count, 1)
        off = (size - step * count) // 2
        cr.set_source_rgb(0.03, 0.04, 0.16)
        for y, line in enumerate(self.matrix):
            for x, dark in enumerate(line):
                if dark:
                    cr.rectangle(off + x * step, off + y * step, step, step)
        cr.fill()
        return False


class OrkaDrop(orka.PagedWindow):
    def __init__(self, files):
        self.t = t = orka.Texts(TEXTS)
        super().__init__("orka-drop", t["title"], t["subtitle"], "orka-drop", height=700)
        self.progress = {}
        self.incoming = {}
        self.outgoing = {}
        self.seen = -60.0
        self.address = None
        self.drop = server.Drop(download_dir(), self.from_server)
        self.drop.texts = PHONE
        with open(os.path.join(HERE, "phone.html"), encoding="utf-8") as f:
            self.drop.page = f.read()
        try:
            with open(ICON, "rb") as f:
                self.drop.logo = f.read()
        except OSError:
            pass
        self.running = self.drop.start()

        self.add_page("phone", t["p_phone"], "phone", self.page_phone())
        self.add_page("in", t["p_in"], "inbox", self.page_received())
        self.accept_files(self)
        self.show_all()
        self.refresh()
        GLib.timeout_add(1000, self.refresh)
        GLib.timeout_add(150, self.show_progress)
        self.connect("destroy", lambda *_: self.drop.stop())
        self.add_paths(files)


    def page_phone(self):
        t = self.t
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        self.skip_firewall = False
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(orka.label(t["fw"], "page-title", wrap=True), False, False, 0)
        box.pack_start(orka.label(t["fw_d"], "text", wrap=True), False, False, 0)
        line = Gtk.Box(spacing=10)
        line.pack_start(orka.button(t["fw_btn"], "primary", self.allow_firewall), False, False, 0)
        line.pack_start(orka.button(t["fw_skip"], "ghost", self.show_anyway), False, False, 0)
        box.pack_start(line, False, False, 6)
        self.fw_card = orka.card(box)
        self.fw_card.show_all()
        self.fw_card.set_no_show_all(True)
        page.pack_start(self.fw_card, False, False, 0)

        self.vm = in_vm()
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.pack_start(orka.label(t["vm"], "warn"), False, False, 0)
        texts.pack_start(orka.label(t["vm_d"], "dim", wrap=True), False, False, 0)
        self.vm_card = orka.card(texts)
        self.vm_card.show_all()
        self.vm_card.set_no_show_all(True)
        page.pack_start(self.vm_card, False, False, 0)

        row = Gtk.Box(spacing=24)
        self.qr = QrCode()
        self.qr.set_valign(Gtk.Align.CENTER)
        row.pack_start(self.qr, False, False, 0)
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        side.set_valign(Gtk.Align.CENTER)
        self.how = orka.label("", "page-title", wrap=True)
        self.how_text = orka.label("", "text", wrap=True)
        self.status = orka.label("", "warn")
        self.link = orka.label("", "mono", selectable=True)
        self.copy = orka.button(t["copy"], "ghost", self.copy_address)
        self.fresh = orka.button(t["fresh"], "ghost", self.new_code)
        self.fresh.set_tooltip_text(t["fresh_d"])
        self.buttons = Gtk.Box(spacing=10)
        self.buttons.pack_start(self.copy, False, False, 0)
        self.buttons.pack_start(self.fresh, False, False, 0)
        for w in (self.how, self.how_text, self.status, self.link, self.buttons):
            side.pack_start(w, False, False, 0)
        side.pack_start(orka.label(t["safe"], "dim", wrap=True), False, False, 4)
        row.pack_start(side, True, True, 0)
        self.qr_card = orka.card(row)
        self.qr_card.show_all()
        self.qr_card.set_no_show_all(True)
        page.pack_start(self.qr_card, False, False, 0)

        page.pack_start(orka.label(t["to"], "section"), False, False, 2)
        self.out_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        page.pack_start(self.out_box, False, False, 0)
        line = Gtk.Box(spacing=14)
        line.pack_start(orka.label(t["to_d"], "dim", wrap=True), True, True, 0)
        line.pack_end(orka.button(t["add"], "primary", self.pick_files), False, False, 0)
        page.pack_start(orka.card(line), False, False, 0)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.pack_start(orka.label(t["text_t"], "big"), False, False, 0)
        box.pack_start(orka.label(t["text_d"], "dim", wrap=True), False, False, 0)
        line = Gtk.Box(spacing=10)
        self.text = Gtk.Entry()
        self.text.set_placeholder_text(t["text_hint"])
        self.text.connect("activate", lambda *_: self.show_text())
        line.pack_start(self.text, True, True, 0)
        self.text_btn = orka.button(t["text_btn"], "ghost", self.show_text)
        line.pack_end(self.text_btn, False, False, 0)
        box.pack_start(line, False, False, 6)
        page.pack_start(orka.card(box), False, False, 0)
        return page

    def refresh(self):
        t = self.t
        found = server.addresses() if self.running else []
        address = self.drop.url(found[0]) if found else None
        if address != self.address or not self.how.get_text():
            self.address = address
            self.qr.set_text(address)
            self.link.set_text(address or "")
            if not self.running:
                title, text = t["no_port"], t["no_port_d"]
            elif not address:
                title, text = t["no_net"], t["no_net_d"]
            else:
                title, text = t["how"], t["how_d"]
            self.how.set_text(title)
            self.how_text.set_text(text)
            for w in (self.qr, self.link, self.buttons, self.status):
                w.set_visible(bool(address))
        connected = time.monotonic() - self.seen < 7
        self.status.set_text(t["on"] if connected else t["wait"])
        style = self.status.get_style_context()
        style.add_class("ok" if connected else "warn")
        style.remove_class("warn" if connected else "ok")
        blocked = bool(address) and not connected and not self.skip_firewall and firewall_blocks()
        self.fw_card.set_visible(blocked)
        self.qr_card.set_visible(not blocked)
        if connected:
            self.vm = False
        self.vm_card.set_visible(self.vm and bool(address) and not blocked)
        return True

    def copy_address(self):
        self.to_clipboard(self.address or "")
        self.copy.set_label(self.t["copied"])
        GLib.timeout_add(1500, lambda: self.copy.set_label(self.t["copy"]))

    def new_code(self):
        self.drop.new_code()
        self.seen = -60.0
        self.refresh()

    def show_anyway(self):
        self.skip_firewall = True
        self.refresh()

    def allow_firewall(self):
        orka.run_in_terminal(self, ["sudo", HELPER, "dropport"], self.t, self.refresh)


    def accept_files(self, widget):
        widget.drag_dest_set(Gtk.DestDefaults.ALL, [], Gdk.DragAction.COPY)
        widget.drag_dest_add_uri_targets()
        widget.connect("drag-data-received", self.on_dropped)

    def on_dropped(self, _w, _ctx, _x, _y, data, _info, _time):
        paths = [urllib.parse.unquote(urllib.parse.urlsplit(u).path) for u in data.get_uris() if u.startswith("file:")]
        self.add_paths(paths)

    def pick_files(self):
        dialog = Gtk.FileChooserNative.new(self.t["add_pick"], self, Gtk.FileChooserAction.OPEN, None, None)
        dialog.set_select_multiple(True)
        paths = dialog.get_filenames() if dialog.run() == Gtk.ResponseType.ACCEPT else []
        dialog.destroy()
        self.add_paths(paths)

    def add_paths(self, paths):
        for path in paths:
            path = os.path.abspath(path)
            key = self.drop.share(path) if os.path.isfile(path) else None
            if key is None:
                continue
            row, state = self.file_row(os.path.basename(path), human(os.path.getsize(path)))
            remove = orka.button("", "ghost", self.remove_path, key)
            remove.set_image(Gtk.Image.new_from_icon_name("edit-delete-symbolic", Gtk.IconSize.BUTTON))
            remove.set_tooltip_text(self.t["remove"])
            remove.set_valign(Gtk.Align.CENTER)
            row.pack_end(remove, False, False, 0)
            box = orka.card(row)
            self.outgoing[key] = (box, state)
            self.out_box.pack_start(box, False, False, 0)
            box.show_all()
        if paths:
            self.show_page("phone")

    def remove_path(self, key):
        self.drop.unshare(key)
        box, _state = self.outgoing.pop(key)
        self.out_box.remove(box)

    def show_text(self):
        self.drop.text = self.text.get_text().strip()
        if self.drop.text:
            self.text_btn.set_label(self.t["text_ok"] if time.monotonic() - self.seen < 7 else self.t["wait"])
            GLib.timeout_add(2500, lambda: self.text_btn.set_label(self.t["text_btn"]))


    def page_received(self):
        t = self.t
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        line = Gtk.Box(spacing=10)
        self.folder = orka.label("", "text", wrap=True)
        line.pack_start(self.folder, True, True, 0)
        line.pack_end(orka.button(t["open_dir"], "primary", lambda: self.open_path(self.drop.folder)), False, False, 0)
        line.pack_end(orka.button(t["change_dir"], "ghost", self.change_folder), False, False, 0)
        page.pack_start(orka.card(line), False, False, 0)
        self.in_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        empty = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        empty.pack_start(orka.label(t["in_empty"], "big"), False, False, 0)
        empty.pack_start(orka.label(t["in_empty_d"], "dim", wrap=True), False, False, 0)
        self.empty = orka.card(empty)
        self.in_box.pack_start(self.empty, False, False, 0)
        page.pack_start(self.in_box, False, False, 0)
        self.show_folder()
        return page

    def show_folder(self):
        home = os.path.expanduser("~")
        folder = self.drop.folder
        if folder == home or folder.startswith(home + "/"):
            folder = "~" + folder[len(home):]
        self.folder.set_text(self.t["in_d"].format(folder=folder))

    def change_folder(self):
        dialog = Gtk.FileChooserNative.new(self.t["pick_dir"], self, Gtk.FileChooserAction.SELECT_FOLDER, None, None)
        dialog.set_current_folder(self.drop.folder)
        folder = dialog.get_filename() if dialog.run() == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        if folder:
            self.drop.folder = folder
            os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
            with open(CONFIG, "w", encoding="utf-8") as f:
                json.dump({"folder": folder}, f, ensure_ascii=False)
            self.show_folder()

    def file_row(self, name, info):
        row = Gtk.Box(spacing=14)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.set_valign(Gtk.Align.CENTER)
        title = orka.label(name, "big")
        title.set_ellipsize(2)
        title.set_max_width_chars(60)
        state = orka.label(info, "dim")
        texts.pack_start(title, False, False, 0)
        texts.pack_start(state, False, False, 0)
        row.pack_start(texts, True, True, 0)
        return row, state

    def add_received(self, row):
        self.empty.hide()
        box = orka.card(row)
        box.show_all()
        self.in_box.pack_start(box, False, False, 0)
        self.in_box.reorder_child(box, 0)
        self.show_page("in")


    def from_server(self, name, data):
        if name == "progress":
            self.progress[data[0]] = data[1]
        elif name == "phone":
            self.seen = time.monotonic()
        else:
            GLib.idle_add(self.on_event, name, data)

    def on_event(self, name, data):
        t = self.t
        if name == "begin":
            key, file_name, size = data
            row, state = self.file_row(file_name, human(size))
            bar = Gtk.LevelBar()
            state.get_parent().pack_start(bar, False, False, 4)
            self.incoming[key] = (row, state, bar, size)
            self.add_received(row)
        elif name == "done":
            key, path = data
            row, state, bar, size = self.finish(key)
            state.set_text(human(size))
            texts = state.get_parent()
            texts.get_children()[0].set_text(os.path.basename(path))
            button = orka.button(t["open"], "ghost", self.open_path, path)
            button.set_valign(Gtk.Align.CENTER)
            row.pack_end(button, False, False, 0)
            row.show_all()
            self.notify(t["got_file"], os.path.basename(path))
        elif name == "failed":
            self.finish(data)[1].set_text(t["failed"])
        elif name == "nospace":
            self.add_received(self.file_row(data, t["nospace"])[0])
        elif name == "text":
            self.to_clipboard(data)
            row, _state = self.file_row(" ".join(data.split())[:300], t["text"])
            button = orka.button(t["copy_text"], "ghost", self.to_clipboard, data)
            button.set_valign(Gtk.Align.CENTER)
            row.pack_end(button, False, False, 0)
            self.add_received(row)
            self.notify(t["got_text"], data[:120])
        elif name == "sent" and data in self.outgoing:
            state = self.outgoing[data][1]
            if t["taken"] not in state.get_text():
                state.set_text(state.get_text() + " · " + t["taken"])
        return False

    def finish(self, key):
        self.progress.pop(key, None)
        entry = self.incoming.pop(key)
        entry[2].destroy()
        return entry

    def show_progress(self):
        for key, (_row, state, bar, size) in self.incoming.items():
            done = self.progress.get(key, 0)
            bar.set_value(done / size if size else 1)
            state.set_text("%s / %s" % (human(done), human(size)))
        return True


    def to_clipboard(self, text):
        Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(text, -1)

    def open_path(self, path):
        subprocess.Popen(["xdg-open", path], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)

    def notify(self, title, text):
        if self.is_active():
            return
        try:
            subprocess.Popen(["notify-send", "-a", "Orka Drop", "-i", "orka-drop", title, GLib.markup_escape_text(text)])
        except OSError:
            pass


def hand_over(files):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(2)
            s.connect(SOCKET)
            s.sendall(json.dumps([os.path.abspath(f) for f in files]).encode("utf-8"))
        return True
    except OSError:
        return False


def listen(window):
    try:
        if os.path.exists(SOCKET):
            os.remove(SOCKET)
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.bind(SOCKET)
        os.chmod(SOCKET, 0o600)
        s.listen(5)
    except OSError:
        return

    def loop():
        while True:
            conn, _ = s.accept()
            with conn:
                conn.settimeout(2)
                data = b""
                try:
                    while chunk := conn.recv(65536):
                        data += chunk
                    files = [f for f in json.loads(data) if isinstance(f, str)]
                except (OSError, ValueError, TypeError):
                    continue
            GLib.idle_add(lambda f=files: (window.add_paths(f), window.present()) and False)
    threading.Thread(target=loop, daemon=True).start()


if __name__ == "__main__":
    paths = [urllib.parse.unquote(urllib.parse.urlsplit(p).path) if p.startswith("file:") else p for p in sys.argv[1:]]
    if hand_over(paths):
        sys.exit(0)
    win = OrkaDrop(paths)
    listen(win)
    orka.run()
