#!/usr/bin/env python3
import json
import math
import os
import shlex
import shutil
import subprocess
import sys
import time

import gi
from gi.repository import GLib
GLib.set_prgname("orkalinux-hello")
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GdkPixbuf, Gdk

sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka
import orkatheme
from orka import Trench, file_image, icon_image, screen_room

DISCORD_URL = "@ORKA_DISCORD@"
SITE_URL = "@ORKA_URL@"
LOGO_WHITE = "/usr/share/pixmaps/orkalinux/orkalinux-logo-white.png"
AUTOSTART_FILE = os.path.expanduser("~/.config/autostart/orkalinux-hello.desktop")
LOOK_DARK = orkatheme.look("trench", True)
IS_LIVE = os.path.exists("/run/live/medium")

TRANSLATIONS = {
    "pl": {
        "key_title": "Klucz do dysku wymaga naprawy",
        "key_text": "Otwórz Centrum OrkaLinux i kliknij Napraw.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Szybsze gry, FPS na ekranie",
        "btn_drop": "Orka Drop",
        "desc_drop": "Pliki z telefonu i na telefon",
        "look_title": "Chcesz nowy wygląd B4?",
        "look_text": "Tapeta Trench, ekran logowania z dużym zegarem i nowy ekran startowy. Pasek i pliki zostają bez zmian, a wszystko cofniesz w Wyglądzie OrkaLinux.",
        "look_yes": "Chcę nowy wygląd",
        "look_no": "Zostaw mój",
        "new_title": "OrkaLinux {ver} jest gotowy",
        "new_text": "Zainstalujesz go w Centrum OrkaLinux > Ustawienia > Aktualizuj teraz.",
        "low_space": "Na dysku zostało tylko {free}. Programy z Flathuba potrzebują sporo miejsca (często 1-3 GB razem z bibliotekami), więc instalacja może się nie udać. Zwolnij trochę miejsca (np. Centrum > Sprzątanie albo usuń stary punkt przywracania) albo spróbuj mimo to.",
        "try_anyway": "Spróbuj mimo to",
        "title": "Witaj w OrkaLinux!",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "welcome_text_live": "Dzięki za wybranie OrkaLinux! To system oparty na Debianie 13 (Trixie) z pulpitem KDE Plasma. Możesz go wypróbować bez instalacji albo od razu zainstalować na dysku.",
        "welcome_text_installed": "Dzięki za zainstalowanie OrkaLinux! Fajnie, że jesteś w społeczności, mam nadzieję, że zostaniesz na dłużej. _inc0gnit0",
        "btn_readme": "Readme", "desc_readme": "Co jest w systemie",
        "btn_release": "Info o wydaniu", "desc_release": "Co nowego w @ORKA_VERSION@",
        "btn_site": "Strona projektu", "desc_site": "Pobieranie i aktualności",
        "btn_discord": "Discord", "desc_discord": "Pogadaj ze społecznością",
        "btn_apps": "Aplikacje", "desc_apps": "Sklep z programami",
        "btn_extras": "Dodatkowe programy", "desc_extras": "Steam, OBS, GIMP i inne",
        "btn_nvidia": "Sterowniki NVIDIA", "desc_nvidia": "Pełna moc karty graficznej",
        "btn_walls": "Tapety", "desc_walls": "Starsze i dodatkowe do pobrania",
        "btn_look": "Wygląd systemu OrkaLinux", "desc_look": "Układ, kolory, tapeta, efekty",
        "btn_center": "Centrum OrkaLinux", "desc_center": "Sterowniki, jądro, sprzątanie",
        "btn_backup": "Kopia zapasowa OrkaLinux", "desc_backup": "Punkty przywracania",
        "extras_count": "Zaznaczone: {n}",
        "btn_install": "Zainstaluj OrkaLinux",
        "autostart": "Uruchamiaj przy starcie",
        "dark_mode": "Ciemny motyw",
        "close": "Zamknij",
        "cancel": "Anuluj",
        "extras_title": "Dodatkowe programy",
        "extras_intro": "Zaznacz programy, które chcesz zainstalować. Pobiorą się z Flathuba i będą się same aktualizować razem z resztą systemu (Discover).",
        "extras_install": "Zainstaluj zaznaczone",
        "installed": "zainstalowane",
        "cat_games": "Gry", "cat_create": "Tworzenie", "cat_internet": "Internet i muzyka", "cat_dev": "Praca i inne", "cat_ai": "AI",
        "term_done": "Gotowe! Okno zaraz się zamknie.",
        "term_failed": "Coś poszło nie tak. Zrób zrzut tego okna i wyślij mi go na Discordzie OrkaLinux. Enter zamyka okno.",
        "no_terminal": "Nie udało się otworzyć terminala.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux to dystrybucja Linuksa oparta na Debianie 13 (Trixie)\nz pulpitem KDE Plasma, stworzona przez _inc0gnit0.\n\nCo jest w systemie:\n- Firefox - przeglądarka (prosto od Mozilli)\n- Discord - komunikator (aktualizuje się sam)\n- VLC - odtwarzacz multimediów\n- LibreOffice - pakiet biurowy\n- Discover + Flathub - tysiące programów do zainstalowania\n- Drukowanie - drukarki dodasz w Ustawieniach systemowych\n- Fastfetch - informacje o systemie\n- Calamares - instalator systemu\n\nPrywatność i szybkość:\n- Bez telemetrii: system nic o tobie nie wysyła i nie ma konta do zakładania\n- Firefox ma wyłączoną telemetrię i badania Mozilli\n- Zapora włączona od pierwszego startu\n- Poprawki bezpieczeństwa Debiana instalują się same (wyłączysz w Centrum)\n- zram zamiast wolnego swapu na dysku, więc słabszy komputer mniej się zacina\n- Żadnych reklam, kont ani zbędnych usług w tle\n\nOrkaLinux robi jedna osoba, _inc0gnit0. Jak coś nie działa albo masz pomysł,\nnapisz do mnie na Discordzie, chętnie pogadam.\n\nStrona projektu:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nPoprawka 4201 (styczeń 2027):\n\nSorki za tyle aktualizacji pod rząd i za błędy, które w nich były. Ta jest jedna, większa i po przejrzeniu całego systemu:\n\n- sterownik NVIDIA znowu instaluje się jednym przyciskiem, także do RTX 50 i do starszych kart, od GTX 750. Jak instalacja się nie uda, wszystko wraca do stanu sprzed niej\n- Steam uruchamia się bez błędu o uprawnieniach i widzi pady\n- Orka Game Booster nie zawiesza się, gdy włączysz FPS w trakcie gry\n- LibreOffice wygląda jak reszta systemu, a nie jak program sprzed 30 lat\n- ekrany logowania i ładowania zmieniają się razem z motywem, a ekran startowy, jeśli chcesz. Możesz też zostawić zwykłe przyciski okien\n- Kopia zapasowa pilnuje wolnego miejsca, więc nie zapcha dysku\n- przed resetem komputera masz 3 sekundy, żeby się wycofać\n- pliki .exe otwierają się w Bottles. Jak go nie masz, zainstalujesz i przygotujesz go jednym kliknięciem\n- muzyka i filmy otwierają się w VLC, a e-booki w Okularze\n\nB4.2, motywy (styczeń 2027):\n\n- Wygląd > Motywy: Trench, Lagoon, Coral i Basalt. Jeden klik zmienia kolory, tapetę, przyciski okien i programy Orka, a układ paska zostaje. Każdy motyw jest ciemny i jasny\n- Wygląd > Kolory: twój kolor akcentu nie znika po zmianie ciemny/jasny, a Z motywu przywraca kolor motywu\n- Recovery łączy się z Wi-Fi, kiedy naprawa potrzebuje internetu\n- instalacja obok Windowsa jest prostsza: instalator sam wybiera Windowsa, a miejsce dzielisz jednym suwakiem\n- Centrum > Ustawienia: Sprawdź aktualizacje od razu pyta serwery o nowe wersje. Wcześniej nowa wersja mogła się pokazać dopiero następnego dnia\n- gdy aktualizacja potrzebuje restartu, dostaniesz powiadomienie, a w Centrum jest przycisk Uruchom ponownie\n- ekran logowania Terminal pyta o hasło w twoim języku\n- system sam ustawia godzinę z internetu, a obok Windowsa zegar już się nie rozjeżdża\n\nB4.1, mała aktualizacja (styczeń 2027):\n\n- starsze i dodatkowe tapety pobierzesz jednym kliknięciem: Wygląd > Tapeta > Więcej tapet. Prowadzi tam też przycisk Tapety w Hello\n- Centrum > Jądro Linuksa: Usuń stare jądra naprawdę je usuwa, razem z wpisem w menu startowym, a lista od razu się odświeża\n- instalator: pokazuje, czemu nie da się zainstalować obok Windowsa i co z tym zrobić, nie rusza zahibernowanego Windowsa, a przed startem sam pobiera nowszą wersję\n- Anuluj w instalatorze nie uruchamia już komputera ponownie\n\nSiema! B4 to największa aktualizacja do tej pory. Co nowego:\n\n- nowy domyślny wygląd: tapeta Trench, ekran logowania z dużym zegarem i ekran ładowania, na którym logo napełnia się wodą\n- 4 nowe tapety (Trench, Tide, Aurora, Silk), każda ciemna i jasna\n- 4 nowe ekrany logowania i 6 układów paska w Wyglądzie\n- przy jasnym wyglądzie ekran logowania i ekran ładowania też są jasne\n- 2 animowane ekrany uruchamiania: Napełnianie i Wynurzenie\n- Wygląd: klikasz, oglądasz podgląd, a zmienia się dopiero po Zastosuj\n- instalator od nowa: każdy krok w stylu OrkaLinux, więcej slajdów i szybszy start z pendrive'a\n- pierwsze uruchomienie: wybierasz ciemny albo jasny wygląd, ekran logowania i ekran startowy\n- zaszyfrowany dysk: normalne pole na hasło przy starcie. Jak masz systemd-boot, zajrzyj do Centrum > Ustawienia, bo może tam czekać poprawka\n- Orka Game Booster: włącza się razem z grą, może pokazywać FPS, a potem wszystko wraca do normy\n- Orka Drop: pliki między telefonem a komputerem, wystarczy zeskanować kod\n- Centrum: zbieranie logów do zgłoszenia błędu, automatyczne poprawki OrkaLinux, a na laptopie też tryb zasilania\n- Recovery startuje nawet bez /sbin/init i samo go naprawia\n- Recovery na pendrivie: naprawa zainstalowanego systemu albo instalacja od nowa z zachowaniem plików, w 8 językach\n- reset przed oddaniem komputera, a Recovery pyta o hasło, zanim otworzy terminal albo zmieni hasło. W Centrum > Ustawienia wybierzesz, co ma działać bez niego\n- punkt przywracania przed każdą dużą aktualizacją (jeśli używasz Kopii zapasowej)\n\nStarsze tapety (też Karmelek i EC-2) nie są już w systemie. Pobierzesz je w Wyglądzie, prowadzi tam przycisk Tapety w Hello. Jak masz którąś ustawioną, to zostaje.\n\nTo dalej beta, więc coś może się wysypać. Jak coś nie działa, pisz na Discordzie:\n@ORKA_DISCORD@\n\nDzięki, że testujesz!",
    },
    "en": {
        "key_title": "Your disk key needs a fix",
        "key_text": "Open OrkaLinux Center and click Fix it.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Faster games, FPS on screen",
        "btn_drop": "Orka Drop",
        "desc_drop": "Files to and from your phone",
        "look_title": "Want the new B4 look?",
        "look_text": "The Trench wallpaper, the login screen with a big clock and the new startup screen. Your panel and files stay as they are, and you can change it back in OrkaLinux Appearance.",
        "look_yes": "Use the new look",
        "look_no": "Keep mine",
        "new_title": "OrkaLinux {ver} is ready",
        "new_text": "Install it in OrkaLinux Center > Settings > Update now.",
        "low_space": "Only {free} is left on the disk. Flathub apps need quite a lot of space (often 1-3 GB with their libraries), so the install may fail. Free up some space (for example Center > Cleanup, or delete an old restore point) or try anyway.",
        "try_anyway": "Try anyway",
        "title": "Welcome to OrkaLinux!",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "welcome_text_live": "Thanks for choosing OrkaLinux! It is based on Debian 13 (Trixie) with the KDE Plasma desktop. Try it without installing, or install it to your disk right away.",
        "welcome_text_installed": "Thanks for installing OrkaLinux! Great to have you in the community, I hope you stick around. _inc0gnit0",
        "btn_readme": "Read me", "desc_readme": "What is included",
        "btn_release": "Release info", "desc_release": "What's new in @ORKA_VERSION@",
        "btn_site": "Project website", "desc_site": "Downloads and news",
        "btn_discord": "Discord", "desc_discord": "Chat with the community",
        "btn_apps": "Applications", "desc_apps": "Software store",
        "btn_extras": "More software", "desc_extras": "Steam, OBS, GIMP and more",
        "btn_nvidia": "NVIDIA drivers", "desc_nvidia": "Full graphics card power",
        "btn_walls": "Wallpapers", "desc_walls": "Older and extra ones to download",
        "btn_look": "OrkaLinux Appearance", "desc_look": "Layout, colours, wallpaper, effects",
        "btn_center": "OrkaLinux Center", "desc_center": "Drivers, kernel, cleanup",
        "btn_backup": "OrkaLinux Backup", "desc_backup": "Restore points",
        "extras_count": "Selected: {n}",
        "btn_install": "Install OrkaLinux",
        "autostart": "Launch at startup",
        "dark_mode": "Dark mode",
        "close": "Close",
        "cancel": "Cancel",
        "extras_title": "More software",
        "extras_intro": "Tick the programs you want. They come from Flathub and update together with the rest of the system (Discover).",
        "extras_install": "Install selected",
        "installed": "installed",
        "cat_games": "Games", "cat_create": "Create", "cat_internet": "Internet and music", "cat_dev": "Work and more", "cat_ai": "AI",
        "term_done": "Done! This window will close in a moment.",
        "term_failed": "Something went wrong. Take a screenshot of this window and send it to me on the OrkaLinux Discord. Press Enter to close.",
        "no_terminal": "Could not open the terminal.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux is a Linux distribution based on Debian 13 (Trixie)\nwith the KDE Plasma desktop, created by _inc0gnit0.\n\nWhat is included:\n- Firefox - web browser (straight from Mozilla)\n- Discord - messenger (updates itself)\n- VLC - media player\n- LibreOffice - office suite\n- Discover + Flathub - thousands of apps to install\n- Printing - add printers in System Settings\n- Fastfetch - system information\n- Calamares - system installer\n\nPrivacy and speed:\n- No telemetry: the system sends nothing about you and there is no account to make\n- Firefox has telemetry and Mozilla studies turned off\n- The firewall is on from the first start\n- Debian security fixes install by themselves (turn it off in the Center)\n- zram instead of slow swap on disk, so older computers stutter less\n- No ads, no accounts, nothing extra running in the background\n\nOrkaLinux is made by one person, _inc0gnit0. If something doesn't work or you\nhave an idea, message me on Discord, happy to chat.\n\nProject website:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nFix 4201 (January 2027):\n\nSorry for so many updates in a row, and for the bugs in them. This is one bigger update, made after going through the whole system:\n\n- the NVIDIA driver installs with one button again, also for RTX 50 and for older cards from GTX 750 up. If the installation fails, everything goes back to how it was\n- Steam starts without the permissions error and sees gamepads\n- Orka Game Booster doesn't freeze when you turn on FPS during a game\n- LibreOffice looks like the rest of the system, not like a program from 30 years ago\n- the login and loading screens change together with the theme, and the boot screen too, if you want. You can also keep the standard window buttons\n- OrkaLinux Backup watches the free space, so it won't fill up the disk\n- before a reset you have 3 seconds to change your mind\n- .exe files open in Bottles. If you don't have it, one click installs it and gets it ready\n- music and films open in VLC, and e-books in Okular\n\nB4.2, themes (January 2027):\n\n- Appearance > Themes: Trench, Lagoon, Coral and Basalt. One click changes the colours, wallpaper, window buttons and the Orka apps, and your panel stays as it is. Every theme comes in dark and light\n- Appearance > Colours: your own accent colour stays when you switch between dark and light, and From theme brings the theme's colour back\n- Recovery connects to Wi-Fi when a repair needs the internet\n- installing next to Windows is simpler: the installer picks Windows for you, and you split the space with one slider\n- Center > Settings: Check for updates asks the servers right away. Before, a new version could show up only the next day\n- when an update needs a restart, you get a notification, and OrkaLinux Center has a Restart button\n- the Terminal login screen asks for the password in your language\n- the system sets the time from the internet by itself, and next to Windows the clock stays right\n\nB4.1, a small update (January 2027):\n\n- older and extra wallpapers download in one click: Appearance > Wallpaper > More wallpapers. The Wallpapers button in Hello takes you there too\n- Center > Linux kernel: Remove old kernels really removes them, together with their boot menu entry, and the list refreshes right away\n- installer: it tells you why it can't install next to Windows and what to do about it, leaves a hibernated Windows alone and gets a newer version of itself before it starts\n- Cancel in the installer no longer restarts the computer\n\nHey! B4 is the biggest update so far. What's new:\n\n- new default look: the Trench wallpaper, a new login screen with a big clock and a loading screen where the logo fills up with water\n- 4 new wallpapers (Trench, Tide, Aurora, Silk), each one dark and light\n- 4 new login screens and 6 taskbar layouts in OrkaLinux Appearance\n- with the light look, the login and loading screens are light too\n- 2 animated boot screens: Fill and Surfacing\n- OrkaLinux Appearance: click, look at the preview, and nothing changes until you press Apply\n- the installer is new: every step in the OrkaLinux look, more slides and a faster start from the USB drive\n- first start: you pick the dark or light look, the login screen and the boot screen\n- encrypted disk: a proper password field at startup. If you use systemd-boot, look in Center > Settings, a fix may be waiting there\n- Orka Game Booster: turns on with your game, can show FPS, and puts everything back after\n- Orka Drop: files between your phone and computer, just scan a code\n- OrkaLinux Center: collecting logs for bug reports, automatic OrkaLinux fixes, and a power mode on laptops\n- Recovery starts even without /sbin/init and repairs it\n- Recovery on the USB drive: repair an installed system or install it again and keep your files, in 8 languages\n- reset before you give the computer away, and Recovery asks for a password before it opens a terminal or changes a password. In Center > Settings you choose what works without it\n- a restore point before every big update (if you use OrkaLinux Backup)\n\nThe older wallpapers (Karmelek and EC-2 too) are not in the system anymore. You can download them in Appearance, the Wallpapers button in Hello takes you there. If you use one of them, it stays.\n\nIt's still a beta, so something may break. If it does, write to me on Discord:\n@ORKA_DISCORD@\n\nThanks for testing!",
    },
    "de": {
        "key_title": "Dein Laufwerksschlüssel braucht eine Reparatur",
        "key_text": "Öffne das OrkaLinux Zentrum und klick auf Reparieren.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Schnellere Spiele, FPS-Anzeige",
        "btn_drop": "Orka Drop",
        "desc_drop": "Dateien vom und zum Handy",
        "look_title": "Möchtest du den neuen B4-Look?",
        "look_text": "Hintergrund Trench, Anmeldebildschirm mit großer Uhr und neuer Startbildschirm. Leiste und Dateien bleiben, und im OrkaLinux Aussehen kannst du alles zurückstellen.",
        "look_yes": "Neuer Look",
        "look_no": "Meinen behalten",
        "new_title": "OrkaLinux {ver} ist da",
        "new_text": "Installiere es im OrkaLinux Zentrum > Einstellungen > Jetzt aktualisieren.",
        "low_space": "Auf der Festplatte sind nur noch {free} frei. Flathub-Programme brauchen viel Platz (oft 1-3 GB mit Bibliotheken), die Installation kann also fehlschlagen. Mach etwas Platz frei (z. B. Zentrum > Aufräumen oder einen alten Wiederherstellungspunkt löschen) oder versuch es trotzdem.",
        "try_anyway": "Trotzdem versuchen",
        "title": "Willkommen bei OrkaLinux!",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "welcome_text_live": "Danke, dass du OrkaLinux gewählt hast! Es basiert auf Debian 13 (Trixie) mit dem KDE Plasma Desktop. Du kannst es ohne Installation testen oder direkt installieren.",
        "welcome_text_installed": "Danke für die Installation von OrkaLinux! Schön, dass du dabei bist. Ich hoffe, du bleibst lange. _inc0gnit0",
        "btn_readme": "Readme", "desc_readme": "Was enthalten ist",
        "btn_release": "Versionshinweise", "desc_release": "Neu in @ORKA_VERSION@",
        "btn_site": "Projektseite", "desc_site": "Downloads und News",
        "btn_discord": "Discord", "desc_discord": "Mit der Community chatten",
        "btn_apps": "Anwendungen", "desc_apps": "Software-Store",
        "btn_extras": "Weitere Programme", "desc_extras": "Steam, OBS, GIMP und mehr",
        "btn_nvidia": "NVIDIA-Treiber", "desc_nvidia": "Volle Grafikleistung",
        "btn_walls": "Hintergründe", "desc_walls": "Ältere und weitere zum Laden",
        "btn_look": "OrkaLinux Aussehen", "desc_look": "Layout, Farben, Hintergrund, Effekte",
        "btn_center": "OrkaLinux Zentrum", "desc_center": "Treiber, Kernel, Aufräumen",
        "btn_backup": "OrkaLinux Sicherung", "desc_backup": "Wiederherstellungspunkte",
        "extras_count": "Ausgewählt: {n}",
        "btn_install": "OrkaLinux installieren",
        "autostart": "Beim Start ausführen",
        "dark_mode": "Dunkler Modus",
        "close": "Schließen",
        "cancel": "Abbrechen",
        "extras_title": "Weitere Programme",
        "extras_intro": "Wähle die Programme aus, die du installieren möchtest. Sie kommen von Flathub und werden mit dem restlichen System aktualisiert (Discover).",
        "extras_install": "Auswahl installieren",
        "installed": "installiert",
        "cat_games": "Spiele", "cat_create": "Kreativ", "cat_internet": "Internet und Musik", "cat_dev": "Arbeit und mehr", "cat_ai": "KI",
        "term_done": "Fertig! Das Fenster schließt sich gleich.",
        "term_failed": "Etwas ist schiefgelaufen. Mach einen Screenshot und schick ihn mir im OrkaLinux-Discord. Enter schließt das Fenster.",
        "no_terminal": "Das Terminal konnte nicht geöffnet werden.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux ist eine Linux-Distribution basierend auf Debian 13\nmit dem KDE Plasma Desktop.\n\nWas enthalten ist:\n- Firefox - Browser (direkt von Mozilla)\n- Discord - Messenger (aktualisiert sich selbst)\n- VLC - Mediaplayer\n- LibreOffice - Büropaket\n- Discover + Flathub - Tausende Programme zum Installieren\n- Drucken - Drucker fügst du in den Systemeinstellungen hinzu\n- Fastfetch - Systeminformationen\n- Calamares - Installationsprogramm\n\nPrivatsphäre und Tempo:\n- Keine Telemetrie: Das System sendet nichts über dich, und es gibt kein Konto anzulegen\n- In Firefox sind Telemetrie und Mozilla-Studien aus\n- Die Firewall ist ab dem ersten Start an\n- Debian-Sicherheitskorrekturen installieren sich selbst (abschaltbar im OrkaLinux Zentrum)\n- zram statt langsamem Swap auf der Platte, ältere Rechner ruckeln weniger\n- Keine Werbung, keine Konten, nichts Überflüssiges im Hintergrund\n\nOrkaLinux wird von einer Person gemacht: _inc0gnit0. Wenn etwas nicht klappt\noder du eine Idee hast, schreib mir auf Discord.\n\nProjektseite:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nKorrektur 4201 (Januar 2027):\n\nEntschuldigung für so viele Updates hintereinander und für die Fehler darin. Das hier ist ein größeres, nach einer Runde durch das ganze System:\n\n- der NVIDIA-Treiber lässt sich wieder mit einem Knopf installieren, auch für RTX 50 und ältere Karten ab GTX 750. Klappt die Installation nicht, ist danach alles wie vorher\n- Steam startet ohne den Fehler mit den Berechtigungen und erkennt Gamepads\n- Orka Game Booster friert nicht mehr ein, wenn du FPS während des Spiels einschaltest\n- LibreOffice sieht aus wie der Rest des Systems und nicht wie ein Programm von vor 30 Jahren\n- Anmelde- und Ladebildschirm wechseln mit dem Design, und wenn du willst, auch der Startbildschirm. Die normalen Fensterknöpfe kannst du auch behalten\n- OrkaLinux Sicherung achtet auf den freien Platz und macht die Festplatte nicht mehr voll\n- vor dem Zurücksetzen hast du 3 Sekunden, um es dir anders zu überlegen\n- .exe-Dateien öffnen sich in Bottles. Fehlt es, installiert und richtet ein Klick es ein\n- Musik und Filme öffnen sich in VLC, E-Books in Okular\n\nB4.2, Designs (Januar 2027):\n\n- Aussehen > Designs: Trench, Lagoon, Coral und Basalt. Ein Klick ändert Farben, Hintergrund, Fensterknöpfe und die Orka-Programme, deine Leiste bleibt, wie sie ist. Jedes Design gibt es dunkel und hell\n- Aussehen > Farben: deine eigene Akzentfarbe bleibt beim Wechsel zwischen dunkel und hell, und Aus dem Design holt die Farbe des Designs zurück\n- Recovery verbindet sich mit dem WLAN, wenn eine Reparatur Internet braucht\n- die Installation neben Windows ist einfacher: der Installer wählt Windows selbst aus, und du teilst den Platz mit einem Regler\n- Zentrum > Einstellungen: Nach Updates suchen fragt sofort bei den Servern nach. Vorher konnte eine neue Version erst am nächsten Tag auftauchen\n- wenn ein Update einen Neustart braucht, bekommst du eine Benachrichtigung, und im OrkaLinux Zentrum gibt es den Knopf Neu starten\n- der Anmeldebildschirm Terminal fragt in deiner Sprache nach dem Passwort\n- das System holt sich die Uhrzeit selbst aus dem Internet, und neben Windows geht die Uhr jetzt richtig\n\nB4.1, ein kleines Update (Januar 2027):\n\n- ältere und weitere Hintergründe lädst du mit einem Klick: Aussehen > Hintergrund > Mehr Hintergründe. Der Knopf Hintergründe in Hello bringt dich auch hin\n- Zentrum > Linux-Kernel: Alte Kernel entfernen entfernt sie jetzt wirklich, samt Eintrag im Startmenü, und die Liste aktualisiert sich sofort\n- Installer: er zeigt, warum eine Installation neben Windows nicht geht und was hilft, lässt ein Windows im Ruhezustand in Ruhe und holt sich vor dem Start selbst eine neuere Version\n- Abbrechen im Installer startet den Computer nicht mehr neu\n\nHi! B4 ist das bisher größte Update. Neu ist:\n\n- neuer Standard-Look: Hintergrund Trench, Anmeldebildschirm mit großer Uhr und ein Ladebildschirm, auf dem sich das Logo mit Wasser füllt\n- 4 neue Hintergründe (Trench, Tide, Aurora, Silk), jeweils dunkel und hell\n- 4 neue Anmeldebildschirme und 6 Leisten-Layouts im OrkaLinux Aussehen\n- im hellen Look sind jetzt auch Anmelde- und Ladebildschirm hell\n- 2 animierte Startbildschirme: Füllen und Auftauchen\n- OrkaLinux Aussehen: klicken, Vorschau ansehen, und erst Anwenden ändert etwas\n- neuer Installer: jeder Schritt im OrkaLinux-Stil, mehr Folien und schnellerer Start vom USB-Stick\n- erster Start: Du wählst dunkel oder hell, den Anmeldebildschirm und den Startbildschirm\n- verschlüsselte Festplatte: ein richtiges Passwortfeld beim Start. Mit systemd-boot schau in Zentrum > Einstellungen, dort wartet vielleicht eine Korrektur\n- Orka Game Booster: startet mit deinem Spiel, kann FPS anzeigen und stellt danach alles zurück\n- Orka Drop: Dateien zwischen Handy und Computer, einfach Code scannen\n- OrkaLinux Zentrum: Logs für Fehlermeldungen, automatische OrkaLinux-Korrekturen, auf Laptops auch ein Energiemodus\n- Recovery startet auch ohne /sbin/init und repariert es\n- Recovery auf dem USB-Stick: installiertes System reparieren oder neu installieren und Dateien behalten, in 8 Sprachen\n- Zurücksetzen, bevor du den Computer weitergibst, und Recovery fragt nach dem Passwort, bevor es ein Terminal öffnet oder ein Passwort ändert. In Zentrum > Einstellungen wählst du, was ohne geht\n- ein Wiederherstellungspunkt vor jedem großen Update (wenn du OrkaLinux Sicherung nutzt)\n\nDie älteren Hintergründe (auch Karmelek und EC-2) sind nicht mehr im System. Du kannst sie im Aussehen herunterladen, der Knopf Hintergründe in Hello bringt dich hin. Wenn du einen davon benutzt, bleibt er.\n\nEs ist noch eine Beta, also kann etwas kaputtgehen. Dann schreib mir auf Discord:\n@ORKA_DISCORD@\n\nDanke fürs Testen!",
    },
    "fr": {
        "key_title": "La clé de ton disque a besoin d'une réparation",
        "key_text": "Ouvre le Centre OrkaLinux et clique sur Réparer.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Jeux plus rapides, FPS à l'écran",
        "btn_drop": "Orka Drop",
        "desc_drop": "Fichiers avec ton téléphone",
        "look_title": "Tu veux le nouveau look de B4 ?",
        "look_text": "Le fond Trench, l'écran de connexion avec une grande horloge et le nouvel écran de démarrage. Ta barre et tes fichiers ne changent pas, et tu peux revenir en arrière dans Apparence OrkaLinux.",
        "look_yes": "Nouveau look",
        "look_no": "Garder le mien",
        "new_title": "OrkaLinux {ver} est prêt",
        "new_text": "Installe-le dans Centre OrkaLinux > Réglages > Mettre à jour.",
        "low_space": "Il ne reste que {free} sur le disque. Les applis Flathub prennent beaucoup de place (souvent 1-3 Go avec leurs bibliothèques), l'installation peut donc échouer. Libère de la place (par exemple Centre > Nettoyage, ou supprime un ancien point de restauration) ou essaie quand même.",
        "try_anyway": "Essayer quand même",
        "title": "Bienvenue sur OrkaLinux !",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "welcome_text_live": "Merci d'avoir choisi OrkaLinux ! Il est basé sur Debian 13 (Trixie) avec le bureau KDE Plasma. Essaie-le sans l'installer ou installe-le tout de suite.",
        "welcome_text_installed": "Merci d'avoir installé OrkaLinux ! Content de te compter dans la communauté, j'espère que tu resteras longtemps. _inc0gnit0",
        "btn_readme": "Lis-moi", "desc_readme": "Ce qui est inclus",
        "btn_release": "Notes de version", "desc_release": "Nouveautés de @ORKA_VERSION@",
        "btn_site": "Site du projet", "desc_site": "Téléchargements et actus",
        "btn_discord": "Discord", "desc_discord": "Discuter avec la communauté",
        "btn_apps": "Applications", "desc_apps": "Logithèque",
        "btn_extras": "Plus de logiciels", "desc_extras": "Steam, OBS, GIMP et plus",
        "btn_nvidia": "Pilotes NVIDIA", "desc_nvidia": "Toute la puissance graphique",
        "btn_walls": "Fonds d'écran", "desc_walls": "Anciens et bonus à télécharger",
        "btn_look": "Apparence OrkaLinux", "desc_look": "Disposition, couleurs, fond, effets",
        "btn_center": "Centre OrkaLinux", "desc_center": "Pilotes, noyau, nettoyage",
        "btn_backup": "Sauvegarde OrkaLinux", "desc_backup": "Points de restauration",
        "extras_count": "Sélection : {n}",
        "btn_install": "Installer OrkaLinux",
        "autostart": "Lancer au démarrage",
        "dark_mode": "Mode sombre",
        "close": "Fermer",
        "cancel": "Annuler",
        "extras_title": "Plus de logiciels",
        "extras_intro": "Coche les logiciels à installer. Ils viennent de Flathub et se mettent à jour avec le reste du système (Discover).",
        "extras_install": "Installer la sélection",
        "installed": "installé",
        "cat_games": "Jeux", "cat_create": "Création", "cat_internet": "Internet et musique", "cat_dev": "Travail et plus", "cat_ai": "IA",
        "term_done": "Terminé ! La fenêtre va se fermer.",
        "term_failed": "Une erreur s'est produite. Fais une capture de cette fenêtre et envoie-la-moi sur le Discord OrkaLinux. Entrée ferme la fenêtre.",
        "no_terminal": "Impossible d'ouvrir le terminal.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux est une distribution Linux basée sur Debian 13\navec le bureau KDE Plasma.\n\nCe qui est inclus :\n- Firefox - navigateur (directement de Mozilla)\n- Discord - messagerie (se met à jour tout seul)\n- VLC - lecteur multimédia\n- LibreOffice - suite bureautique\n- Discover + Flathub - des milliers d'applis à installer\n- Impression - ajoute tes imprimantes dans la Configuration du système\n- Fastfetch - infos sur le système\n- Calamares - programme d'installation\n\nVie privée et vitesse :\n- Pas de télémétrie : le système n'envoie rien sur toi et il n'y a aucun compte à créer\n- Firefox a la télémétrie et les études Mozilla désactivées\n- Le pare-feu est actif dès le premier démarrage\n- Les correctifs de sécurité Debian s'installent seuls (désactivable dans le Centre)\n- zram au lieu d'un swap lent sur disque, les vieux PC rament moins\n- Pas de pubs, pas de comptes, rien de superflu en arrière-plan\n\nOrkaLinux est fait par une seule personne, _inc0gnit0. Si quelque chose ne marche\npas ou si tu as une idée, écris-moi sur Discord.\n\nSite du projet :\n@ORKA_URL@\n\nDiscord :\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nCorrectif 4201 (janvier 2027) :\n\nDésolé pour toutes ces mises à jour à la suite, et pour leurs bugs. Celle-ci est plus grosse, faite après un tour complet du système :\n\n- le pilote NVIDIA s'installe de nouveau avec un seul bouton, aussi pour les RTX 50 et les cartes plus anciennes à partir de la GTX 750. Si l'installation échoue, tout redevient comme avant\n- Steam démarre sans l'erreur de permissions et reconnaît les manettes\n- Orka Game Booster ne se fige plus quand tu actives les FPS pendant un jeu\n- LibreOffice ressemble au reste du système, et plus à un programme d'il y a 30 ans\n- les écrans de connexion et de chargement changent avec le thème, et l'écran de démarrage aussi si tu veux. Tu peux aussi garder les boutons de fenêtre habituels\n- Sauvegarde OrkaLinux surveille l'espace libre et ne remplit plus le disque\n- avant une réinitialisation, tu as 3 secondes pour changer d'avis\n- les fichiers .exe s'ouvrent dans Bottles. S'il n'est pas là, un clic l'installe et le prépare\n- la musique et les films s'ouvrent dans VLC, les e-books dans Okular\n\nB4.2, thèmes (janvier 2027) :\n\n- Apparence > Thèmes : Trench, Lagoon, Coral et Basalt. Un clic change les couleurs, le fond d'écran, les boutons des fenêtres et les applis Orka, et ta barre reste comme elle est. Chaque thème existe en sombre et en clair\n- Apparence > Couleurs : ta propre couleur d'accent reste quand tu passes du sombre au clair, et Depuis le thème remet la couleur du thème\n- Recovery se connecte au Wi-Fi quand une réparation a besoin d'internet\n- l'installation à côté de Windows est plus simple : l'installateur choisit Windows lui-même et tu partages l'espace avec un seul curseur\n- Centre > Réglages : Rechercher interroge les serveurs tout de suite. Avant, une nouvelle version pouvait n'apparaître que le lendemain\n- quand une mise à jour a besoin d'un redémarrage, tu reçois une notification, et le Centre OrkaLinux a un bouton Redémarrer\n- l'écran de connexion Terminal demande le mot de passe dans ta langue\n- le système règle l'heure tout seul par internet, et à côté de Windows l'horloge reste juste\n\nB4.1, petite mise à jour (janvier 2027) :\n\n- les anciens fonds et les bonus se téléchargent en un clic : Apparence > Fond d'écran > Plus de fonds d'écran. Le bouton Fonds d'écran de Hello t'y emmène aussi\n- Centre > Noyau Linux : Supprimer les anciens noyaux les supprime vraiment, avec leur entrée dans le menu de démarrage, et la liste se met à jour aussitôt\n- installateur : il explique pourquoi l'installation à côté de Windows est impossible et quoi faire, ne touche pas à un Windows en veille prolongée et récupère lui-même une version plus récente avant de démarrer\n- Annuler dans l'installateur ne redémarre plus l'ordinateur\n\nSalut ! B4 est la plus grosse mise à jour jusqu'ici. Nouveautés :\n\n- nouveau look par défaut : le fond Trench, un écran de connexion avec une grande horloge et un écran de chargement où le logo se remplit d'eau\n- 4 nouveaux fonds d'écran (Trench, Tide, Aurora, Silk), sombres et clairs\n- 4 nouveaux écrans de connexion et 6 dispositions de barre dans Apparence OrkaLinux\n- avec le look clair, les écrans de connexion et de chargement sont clairs aussi\n- 2 écrans de démarrage animés : Remplissage et Émergence\n- Apparence OrkaLinux : tu cliques, tu regardes l'aperçu, et rien ne change avant Appliquer\n- nouvel installateur : chaque étape au style OrkaLinux, plus de diapos et un démarrage plus rapide depuis la clé USB\n- premier démarrage : tu choisis l'apparence sombre ou claire, l'écran de connexion et l'écran de démarrage\n- disque chiffré : un vrai champ de mot de passe au démarrage. Avec systemd-boot, regarde dans Centre > Réglages, une correction t'attend peut-être\n- Orka Game Booster : s'active avec ton jeu, peut afficher les FPS et remet tout en place après\n- Orka Drop : des fichiers entre ton téléphone et l'ordinateur, il suffit de scanner un code\n- Centre OrkaLinux : logs pour signaler un bug, corrections OrkaLinux automatiques, et un mode d'énergie sur les portables\n- Recovery démarre même sans /sbin/init et le répare\n- Recovery sur la clé USB : réparer un système installé ou le réinstaller en gardant tes fichiers, en 8 langues\n- réinitialisation avant de donner l'ordinateur, et Recovery demande un mot de passe avant d'ouvrir un terminal ou de changer un mot de passe. Dans Centre > Réglages, tu choisis ce qui marche sans\n- un point de restauration avant chaque grosse mise à jour (si tu utilises Sauvegarde OrkaLinux)\n\nLes anciens fonds (Karmelek et EC-2 aussi) ne sont plus dans le système. Tu peux les télécharger dans Apparence, le bouton Fonds d'écran de Hello t'y emmène. Si tu en utilises un, il reste.\n\nC'est encore une bêta, quelque chose peut casser. Dans ce cas, écris-moi sur Discord :\n@ORKA_DISCORD@\n\nMerci de tester !",
    },
    "es": {
        "key_title": "La clave de tu disco necesita una reparación",
        "key_text": "Abre OrkaLinux Center y haz clic en Fix it.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Juegos más rápidos, FPS en pantalla",
        "btn_drop": "Orka Drop",
        "desc_drop": "Archivos con tu teléfono",
        "look_title": "¿Quieres el nuevo aspecto de B4?",
        "look_text": "El fondo Trench, la pantalla de inicio de sesión con un reloj grande y la nueva pantalla de arranque. Tu panel y tus archivos no cambian, y puedes volver atrás en OrkaLinux Appearance.",
        "look_yes": "Usar el nuevo",
        "look_no": "Dejar el mío",
        "new_title": "OrkaLinux {ver} está listo",
        "new_text": "Instálalo en OrkaLinux Center > Settings > Update now.",
        "low_space": "Solo quedan {free} en el disco. Las aplicaciones de Flathub ocupan bastante (a menudo 1-3 GB con sus bibliotecas), así que la instalación puede fallar. Libera algo de espacio (por ejemplo Center > Cleanup, o borra un punto de restauración antiguo) o inténtalo de todos modos.",
        "try_anyway": "Intentar igualmente",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "title": "¡Bienvenido a OrkaLinux!",
        "welcome_text_live": "¡Gracias por elegir OrkaLinux! Está basado en Debian 13 (Trixie) con el escritorio KDE Plasma. Pruébalo sin instalar o instálalo en tu disco ahora mismo.",
        "welcome_text_installed": "¡Gracias por instalar OrkaLinux! Me alegra tenerte en la comunidad, espero que te quedes. _inc0gnit0",
        "btn_readme": "Léeme",
        "desc_readme": "Qué incluye",
        "btn_release": "Notas de la versión",
        "desc_release": "Novedades de @ORKA_VERSION@",
        "btn_site": "Web del proyecto",
        "desc_site": "Descargas y noticias",
        "btn_discord": "Discord",
        "desc_discord": "Habla con la comunidad",
        "btn_apps": "Aplicaciones",
        "desc_apps": "Tienda de software",
        "btn_extras": "Más programas",
        "desc_extras": "Steam, OBS, GIMP y más",
        "btn_nvidia": "Drivers NVIDIA",
        "desc_nvidia": "Toda la potencia de la gráfica",
        "btn_walls": "Fondos de pantalla", "desc_walls": "Antiguos y extra para descargar",
        "btn_look": "OrkaLinux Appearance",
        "desc_look": "Diseño, colores, fondo, efectos",
        "btn_center": "OrkaLinux Center",
        "desc_center": "Drivers, kernel, limpieza",
        "btn_backup": "OrkaLinux Backup",
        "desc_backup": "Puntos de restauración",
        "extras_count": "Seleccionados: {n}",
        "btn_install": "Instalar OrkaLinux",
        "autostart": "Abrir al iniciar",
        "dark_mode": "Modo oscuro",
        "close": "Cerrar",
        "cancel": "Cancelar",
        "extras_title": "Más programas",
        "extras_intro": "Marca los programas que quieras. Vienen de Flathub y se actualizan junto con el resto del sistema (Discover).",
        "extras_install": "Instalar seleccionados",
        "installed": "instalado",
        "cat_games": "Juegos",
        "cat_create": "Crear",
        "cat_internet": "Internet y música",
        "cat_dev": "Trabajo y más",
        "cat_ai": "IA",
        "term_done": "¡Listo! Esta ventana se cerrará en un momento.",
        "term_failed": "Algo salió mal. Haz una captura de esta ventana y envíamela por el Discord de OrkaLinux. Pulsa Enter para cerrar.",
        "no_terminal": "No se pudo abrir la terminal.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux es una distribución de Linux basada en Debian 13 (Trixie)\ncon el escritorio KDE Plasma, creada por _inc0gnit0.\n\nQué incluye:\n- Firefox - navegador (directo de Mozilla)\n- Discord - mensajería (se actualiza solo)\n- VLC - reproductor multimedia\n- LibreOffice - ofimática\n- Discover + Flathub - miles de aplicaciones para instalar\n- Impresión - añade impresoras en la Configuración del sistema\n- Fastfetch - información del sistema\n- Calamares - instalador del sistema\n\nPrivacidad y velocidad:\n- Sin telemetría: el sistema no envía nada sobre ti y no hay que crear ninguna cuenta\n- Firefox tiene la telemetría y los estudios de Mozilla desactivados\n- El cortafuegos está activo desde el primer arranque\n- Los parches de seguridad de Debian se instalan solos (se desactiva en OrkaLinux Center)\n- zram en lugar de swap lento en disco, así los ordenadores viejos van más fluidos\n- Sin anuncios, sin cuentas, nada de más en segundo plano\n\nOrkaLinux lo hace una sola persona, _inc0gnit0. Si algo no funciona o tienes\nuna idea, escríbeme por Discord, encantado de hablar.\n\nWeb del proyecto:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nCorrección 4201 (enero de 2027):\n\nPerdón por tantas actualizaciones seguidas y por sus errores. Esta es una más grande, hecha después de repasar todo el sistema:\n\n- el driver de NVIDIA se instala otra vez con un botón, también para las RTX 50 y las gráficas más antiguas desde la GTX 750. Si la instalación falla, todo vuelve a como estaba\n- Steam arranca sin el error de permisos y detecta los mandos\n- Orka Game Booster ya no se congela al activar los FPS durante un juego\n- LibreOffice se ve como el resto del sistema, no como un programa de hace 30 años\n- las pantallas de inicio de sesión y de carga cambian con el tema, y la de arranque también si quieres. Puedes dejar los botones de ventana normales\n- OrkaLinux Backup vigila el espacio libre y ya no llena el disco\n- antes de restablecer el ordenador tienes 3 segundos para arrepentirte\n- los archivos .exe se abren en Bottles. Si no lo tienes, un clic lo instala y lo prepara\n- la música y las películas se abren en VLC, y los libros electrónicos en Okular\n\nB4.2, temas (enero de 2027):\n\n- Appearance > Themes: Trench, Lagoon, Coral y Basalt. Un clic cambia los colores, el fondo, los botones de las ventanas y las aplicaciones Orka, y tu panel se queda como está. Cada tema tiene versión oscura y clara\n- Appearance > Colours: tu propio color de acento se mantiene al cambiar entre oscuro y claro, y From theme recupera el color del tema\n- Recovery se conecta al Wi-Fi cuando una reparación necesita internet\n- instalar junto a Windows es más sencillo: el instalador elige Windows por ti y repartes el espacio con un solo control\n- Center > Settings: Check for updates pregunta a los servidores al momento. Antes, una versión nueva podía aparecer solo al día siguiente\n- cuando una actualización necesita reiniciar, recibes una notificación, y OrkaLinux Center tiene el botón Restart\n- la pantalla de inicio de sesión Terminal pide la contraseña en tu idioma\n- el sistema toma la hora de internet por sí solo, y junto a Windows el reloj ya no se desajusta\n\nB4.1, pequeña actualización (enero de 2027):\n\n- los fondos antiguos y extra se descargan con un clic: Appearance > Wallpaper > More wallpapers. El botón Fondos de pantalla de Hello también te lleva allí\n- Center > Linux kernel: Remove old kernels ahora los elimina de verdad, junto con su entrada en el menú de arranque, y la lista se actualiza al momento\n- instalador: te dice por qué no se puede instalar junto a Windows y qué hacer, no toca un Windows hibernado y descarga una versión más nueva antes de empezar\n- Cancelar en el instalador ya no reinicia el ordenador\n\n¡Hola! B4 es la mayor actualización hasta ahora. Novedades:\n\n- nuevo aspecto: el fondo Trench, una pantalla de inicio de sesión con un reloj grande y una pantalla de carga donde el logo se llena de agua\n- 4 fondos nuevos (Trench, Tide, Aurora, Silk), en oscuro y claro\n- 4 pantallas de inicio de sesión nuevas y 6 diseños de panel en OrkaLinux Appearance\n- con el aspecto claro, las pantallas de inicio de sesión y de carga también son claras\n- 2 pantallas de arranque animadas: Llenado y Emersión\n- OrkaLinux Appearance: haces clic, miras la vista previa y nada cambia hasta pulsar Apply\n- instalador nuevo: cada paso con el estilo OrkaLinux, más diapositivas y un arranque más rápido desde el USB\n- primer arranque: eliges el aspecto oscuro o claro, la pantalla de inicio de sesión y la de arranque\n- disco cifrado: un campo de contraseña de verdad al arrancar. Si usas systemd-boot, mira en Center > Settings, puede haber una corrección esperando\n- Orka Game Booster: se activa con tu juego, puede mostrar los FPS y luego lo deja todo como estaba\n- Orka Drop: archivos entre el teléfono y el ordenador, solo hay que escanear un código\n- OrkaLinux Center: registros para informar de errores, correcciones automáticas de OrkaLinux y, en portátiles, modo de energía\n- Recovery arranca incluso sin /sbin/init y lo repara\n- Recovery en el USB: repara un sistema instalado o lo reinstala conservando tus archivos, en 8 idiomas\n- restablecer el ordenador antes de dárselo a alguien, y Recovery pide la contraseña antes de abrir un terminal o cambiar una contraseña. En Center > Settings eliges qué funciona sin ella\n- un punto de restauración antes de cada gran actualización (si usas OrkaLinux Backup)\n\nLos fondos antiguos (también Karmelek y EC-2) ya no vienen en el sistema. Puedes descargarlos en Appearance, el botón Fondos de pantalla de Hello te lleva allí. Si usas uno de ellos, se queda.\n\nSigue siendo una beta, así que algo puede fallar. Si pasa, escríbeme por Discord:\n@ORKA_DISCORD@\n\n¡Gracias por probarlo!",
    },
    "it": {
        "key_title": "La chiave del tuo disco va riparata",
        "key_text": "Apri OrkaLinux Center e fai clic su Fix it.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Giochi più veloci, FPS a schermo",
        "btn_drop": "Orka Drop",
        "desc_drop": "File da e per il telefono",
        "look_title": "Vuoi il nuovo aspetto di B4?",
        "look_text": "Lo sfondo Trench, la schermata di accesso con un grande orologio e la nuova schermata di avvio. Pannello e file restano come sono, e puoi tornare indietro in OrkaLinux Appearance.",
        "look_yes": "Usa il nuovo",
        "look_no": "Tieni il mio",
        "new_title": "OrkaLinux {ver} è pronto",
        "new_text": "Installalo in OrkaLinux Center > Settings > Update now.",
        "low_space": "Sul disco restano solo {free}. Le app di Flathub occupano parecchio spazio (spesso 1-3 GB con le librerie), quindi l'installazione potrebbe fallire. Libera un po' di spazio (per esempio Center > Cleanup, o elimina un vecchio punto di ripristino) oppure prova lo stesso.",
        "try_anyway": "Prova lo stesso",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "title": "Benvenuto in OrkaLinux!",
        "welcome_text_live": "Grazie per aver scelto OrkaLinux! È basato su Debian 13 (Trixie) con il desktop KDE Plasma. Provalo senza installare, oppure installalo subito sul disco.",
        "welcome_text_installed": "Grazie per aver installato OrkaLinux! Che bello averti nella community, spero che resterai. _inc0gnit0",
        "btn_readme": "Leggimi",
        "desc_readme": "Cosa c'è dentro",
        "btn_release": "Note di rilascio",
        "desc_release": "Novità in @ORKA_VERSION@",
        "btn_site": "Sito del progetto",
        "desc_site": "Download e novità",
        "btn_discord": "Discord",
        "desc_discord": "Parla con la community",
        "btn_apps": "Applicazioni",
        "desc_apps": "Negozio di software",
        "btn_extras": "Altri programmi",
        "desc_extras": "Steam, OBS, GIMP e altro",
        "btn_nvidia": "Driver NVIDIA",
        "desc_nvidia": "Tutta la potenza della scheda video",
        "btn_walls": "Sfondi", "desc_walls": "Vecchi ed extra da scaricare",
        "btn_look": "OrkaLinux Appearance",
        "desc_look": "Layout, colori, sfondo, effetti",
        "btn_center": "OrkaLinux Center",
        "desc_center": "Driver, kernel, pulizia",
        "btn_backup": "OrkaLinux Backup",
        "desc_backup": "Punti di ripristino",
        "extras_count": "Selezionati: {n}",
        "btn_install": "Installa OrkaLinux",
        "autostart": "Apri all'avvio",
        "dark_mode": "Modalità scura",
        "close": "Chiudi",
        "cancel": "Annulla",
        "extras_title": "Altri programmi",
        "extras_intro": "Spunta i programmi che vuoi. Arrivano da Flathub e si aggiornano insieme al resto del sistema (Discover).",
        "extras_install": "Installa selezionati",
        "installed": "installato",
        "cat_games": "Giochi",
        "cat_create": "Creare",
        "cat_internet": "Internet e musica",
        "cat_dev": "Lavoro e altro",
        "cat_ai": "IA",
        "term_done": "Fatto! Questa finestra si chiuderà tra un attimo.",
        "term_failed": "Qualcosa è andato storto. Fai uno screenshot di questa finestra e mandamelo sul Discord di OrkaLinux. Premi Invio per chiudere.",
        "no_terminal": "Impossibile aprire il terminale.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux è una distribuzione Linux basata su Debian 13 (Trixie)\ncon il desktop KDE Plasma, creata da _inc0gnit0.\n\nCosa c'è dentro:\n- Firefox - browser (direttamente da Mozilla)\n- Discord - messaggistica (si aggiorna da solo)\n- VLC - lettore multimediale\n- LibreOffice - suite per l'ufficio\n- Discover + Flathub - migliaia di app da installare\n- Stampa - aggiungi le stampanti nelle Impostazioni di sistema\n- Fastfetch - informazioni sul sistema\n- Calamares - installer del sistema\n\nPrivacy e velocità:\n- Niente telemetria: il sistema non invia nulla su di te e non c'è nessun account da creare\n- Firefox ha telemetria e studi di Mozilla disattivati\n- Il firewall è attivo dal primo avvio\n- Le patch di sicurezza di Debian si installano da sole (si disattiva in OrkaLinux Center)\n- zram al posto dello swap lento su disco, così i computer vecchi scattano meno\n- Niente pubblicità, niente account, niente di superfluo in background\n\nOrkaLinux è fatto da una sola persona, _inc0gnit0. Se qualcosa non va o hai\nun'idea, scrivimi su Discord, ne parlo volentieri.\n\nSito del progetto:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nCorrezione 4201 (gennaio 2027):\n\nScusate per tutti questi aggiornamenti di fila e per i loro bug. Questo è uno solo, più grande, fatto dopo aver ricontrollato tutto il sistema:\n\n- il driver NVIDIA si installa di nuovo con un solo pulsante, anche per le RTX 50 e per le schede più vecchie dalla GTX 750 in su. Se l'installazione fallisce, tutto torna come prima\n- Steam si avvia senza l'errore sui permessi e riconosce i controller\n- Orka Game Booster non si blocca più quando attivi gli FPS durante un gioco\n- LibreOffice ha l'aspetto del resto del sistema, non quello di un programma di 30 anni fa\n- le schermate di accesso e di caricamento cambiano insieme al tema, e se vuoi anche quella di avvio. Puoi anche tenere i normali pulsanti delle finestre\n- OrkaLinux Backup controlla lo spazio libero e non riempie più il disco\n- prima di un ripristino hai 3 secondi per ripensarci\n- i file .exe si aprono in Bottles. Se non c'è, un clic lo installa e lo prepara\n- musica e film si aprono in VLC, gli e-book in Okular\n\nB4.2, temi (gennaio 2027):\n\n- Appearance > Themes: Trench, Lagoon, Coral e Basalt. Un clic cambia i colori, lo sfondo, i pulsanti delle finestre e le app Orka, e il tuo pannello resta com'è. Ogni tema è scuro e chiaro\n- Appearance > Colours: il tuo colore d'accento resta quando passi da scuro a chiaro, e From theme riporta il colore del tema\n- Recovery si collega al Wi-Fi quando una riparazione ha bisogno di internet\n- installare accanto a Windows è più semplice: l'installer sceglie Windows da solo e dividi lo spazio con un solo cursore\n- Center > Settings: Check for updates chiede subito ai server. Prima una nuova versione poteva comparire solo il giorno dopo\n- quando un aggiornamento richiede un riavvio, ricevi una notifica, e OrkaLinux Center ha il pulsante Restart\n- la schermata di accesso Terminal chiede la password nella tua lingua\n- il sistema prende l'ora da internet da solo, e accanto a Windows l'orologio resta giusto\n\nB4.1, piccolo aggiornamento (gennaio 2027):\n\n- gli sfondi vecchi ed extra si scaricano con un clic: Appearance > Wallpaper > More wallpapers. Ci arrivi anche dal pulsante Sfondi in Hello\n- Center > Linux kernel: Remove old kernels ora li rimuove davvero, insieme alla voce nel menu di avvio, e l'elenco si aggiorna subito\n- installer: ti dice perché non si può installare accanto a Windows e cosa fare, non tocca un Windows ibernato e scarica da solo una versione più recente prima di partire\n- Annulla nell'installer non riavvia più il computer\n\nCiao! B4 è l'aggiornamento più grande finora. Novità:\n\n- nuovo aspetto: lo sfondo Trench, una schermata di accesso con un grande orologio e una schermata di caricamento dove il logo si riempie d'acqua\n- 4 nuovi sfondi (Trench, Tide, Aurora, Silk), scuri e chiari\n- 4 nuove schermate di accesso e 6 layout del pannello in OrkaLinux Appearance\n- con l'aspetto chiaro, anche le schermate di accesso e di caricamento sono chiare\n- 2 schermate di avvio animate: Riempimento ed Emersione\n- OrkaLinux Appearance: clicchi, guardi l'anteprima e non cambia nulla finché non premi Apply\n- installer nuovo: ogni passaggio nello stile OrkaLinux, più slide e un avvio più rapido dalla chiavetta\n- primo avvio: scegli l'aspetto scuro o chiaro, la schermata di accesso e quella di avvio\n- disco cifrato: un vero campo per la password all'avvio. Se usi systemd-boot, guarda in Center > Settings, potrebbe esserci una correzione\n- Orka Game Booster: si attiva con il gioco, può mostrare gli FPS e poi rimette tutto a posto\n- Orka Drop: file tra telefono e computer, basta inquadrare un codice\n- OrkaLinux Center: log per segnalare errori, correzioni automatiche di OrkaLinux e, sui portatili, modalità energetica\n- Recovery parte anche senza /sbin/init e lo ripara\n- Recovery sulla chiavetta USB: ripara un sistema installato o lo reinstalla tenendo i tuoi file, in 8 lingue\n- ripristino prima di dare via il computer, e Recovery chiede la password prima di aprire un terminale o cambiare una password. In Center > Settings scegli cosa funziona senza\n- un punto di ripristino prima di ogni grande aggiornamento (se usi OrkaLinux Backup)\n\nGli sfondi più vecchi (anche Karmelek ed EC-2) non sono più nel sistema. Puoi scaricarli in Appearance, il pulsante Sfondi in Hello ti porta lì. Se ne usi uno, resta.\n\nÈ ancora una beta, qualcosa può rompersi. In quel caso scrivimi su Discord:\n@ORKA_DISCORD@\n\nGrazie per i test!",
    },
    "pt": {
        "key_title": "A chave do seu disco precisa de reparo",
        "key_text": "Abra o OrkaLinux Center e clique em Fix it.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Jogos mais rápidos, FPS na tela",
        "btn_drop": "Orka Drop",
        "desc_drop": "Arquivos com o celular",
        "look_title": "Quer o novo visual do B4?",
        "look_text": "O papel de parede Trench, a tela de login com um relógio grande e a nova tela de inicialização. Seu painel e seus arquivos não mudam, e dá para voltar atrás no OrkaLinux Appearance.",
        "look_yes": "Usar o novo",
        "look_no": "Manter o meu",
        "new_title": "OrkaLinux {ver} está pronto",
        "new_text": "Instale no OrkaLinux Center > Settings > Update now.",
        "low_space": "Só restam {free} no disco. Os aplicativos do Flathub ocupam bastante espaço (muitas vezes 1-3 GB com as bibliotecas), então a instalação pode falhar. Libere espaço (por exemplo Center > Cleanup, ou apague um ponto de restauração antigo) ou tente mesmo assim.",
        "try_anyway": "Tentar mesmo assim",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "title": "Bem-vindo ao OrkaLinux!",
        "welcome_text_live": "Obrigado por escolher o OrkaLinux! Ele é baseado no Debian 13 (Trixie) com o desktop KDE Plasma. Experimente sem instalar ou instale no seu disco agora mesmo.",
        "welcome_text_installed": "Obrigado por instalar o OrkaLinux! Que bom ter você na comunidade, espero que fique. _inc0gnit0",
        "btn_readme": "Leia-me",
        "desc_readme": "O que vem incluído",
        "btn_release": "Notas da versão",
        "desc_release": "Novidades da @ORKA_VERSION@",
        "btn_site": "Site do projeto",
        "desc_site": "Downloads e novidades",
        "btn_discord": "Discord",
        "desc_discord": "Converse com a comunidade",
        "btn_apps": "Aplicativos",
        "desc_apps": "Loja de programas",
        "btn_extras": "Mais programas",
        "desc_extras": "Steam, OBS, GIMP e mais",
        "btn_nvidia": "Drivers NVIDIA",
        "desc_nvidia": "Toda a força da placa de vídeo",
        "btn_walls": "Papéis de parede", "desc_walls": "Antigos e extras para baixar",
        "btn_look": "OrkaLinux Appearance",
        "desc_look": "Layout, cores, papel de parede, efeitos",
        "btn_center": "OrkaLinux Center",
        "desc_center": "Drivers, kernel, limpeza",
        "btn_backup": "OrkaLinux Backup",
        "desc_backup": "Pontos de restauração",
        "extras_count": "Selecionados: {n}",
        "btn_install": "Instalar OrkaLinux",
        "autostart": "Abrir ao iniciar",
        "dark_mode": "Modo escuro",
        "close": "Fechar",
        "cancel": "Cancelar",
        "extras_title": "Mais programas",
        "extras_intro": "Marque os programas que quiser. Eles vêm do Flathub e são atualizados junto com o resto do sistema (Discover).",
        "extras_install": "Instalar selecionados",
        "installed": "instalado",
        "cat_games": "Jogos",
        "cat_create": "Criar",
        "cat_internet": "Internet e música",
        "cat_dev": "Trabalho e mais",
        "cat_ai": "IA",
        "term_done": "Pronto! Esta janela vai fechar em instantes.",
        "term_failed": "Algo deu errado. Tire um print desta janela e mande para mim no Discord do OrkaLinux. Aperte Enter para fechar.",
        "no_terminal": "Não foi possível abrir o terminal.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nO OrkaLinux é uma distribuição Linux baseada no Debian 13 (Trixie)\ncom o desktop KDE Plasma, criada por _inc0gnit0.\n\nO que vem incluído:\n- Firefox - navegador (direto da Mozilla)\n- Discord - mensagens (atualiza sozinho)\n- VLC - player de mídia\n- LibreOffice - pacote de escritório\n- Discover + Flathub - milhares de aplicativos para instalar\n- Impressão - adicione impressoras nas Configurações do sistema\n- Fastfetch - informações do sistema\n- Calamares - instalador do sistema\n\nPrivacidade e velocidade:\n- Sem telemetria: o sistema não envia nada sobre você e não há conta para criar\n- O Firefox está com telemetria e estudos da Mozilla desligados\n- O firewall fica ligado desde o primeiro início\n- As correções de segurança do Debian se instalam sozinhas (dá para desligar no OrkaLinux Center)\n- zram no lugar de swap lento em disco, então computadores antigos travam menos\n- Sem anúncios, sem contas, nada sobrando em segundo plano\n\nO OrkaLinux é feito por uma pessoa só, _inc0gnit0. Se algo não funcionar ou você\ntiver uma ideia, fale comigo no Discord, vou gostar de conversar.\n\nSite do projeto:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nCorreção 4201 (janeiro de 2027):\n\nDesculpem por tantas atualizações seguidas e pelos erros delas. Esta é uma só, maior, feita depois de revisar o sistema inteiro:\n\n- o driver NVIDIA volta a ser instalado com um botão, também para a RTX 50 e para placas mais antigas a partir da GTX 750. Se a instalação falhar, tudo volta a ser como antes\n- o Steam abre sem o erro de permissões e reconhece os controles\n- o Orka Game Booster não trava mais ao ligar o FPS durante um jogo\n- o LibreOffice tem a cara do resto do sistema, e não a de um programa de 30 anos atrás\n- as telas de login e de carregamento mudam junto com o tema, e a de inicialização também, se você quiser. Dá para manter os botões de janela comuns\n- o OrkaLinux Backup cuida do espaço livre e não enche mais o disco\n- antes de redefinir o computador você tem 3 segundos para desistir\n- arquivos .exe abrem no Bottles. Se você não o tem, um clique instala e prepara tudo\n- músicas e filmes abrem no VLC, e e-books no Okular\n\nB4.2, temas (janeiro de 2027):\n\n- Appearance > Themes: Trench, Lagoon, Coral e Basalt. Um clique muda as cores, o papel de parede, os botões das janelas e os apps Orka, e o seu painel fica como está. Cada tema tem versão escura e clara\n- Appearance > Colours: a sua cor de destaque continua quando você troca entre escuro e claro, e From theme traz de volta a cor do tema\n- o Recovery se conecta ao Wi-Fi quando um reparo precisa de internet\n- instalar ao lado do Windows ficou mais simples: o instalador escolhe o Windows sozinho e você divide o espaço com um único controle\n- Center > Settings: Check for updates pergunta aos servidores na hora. Antes, uma versão nova podia aparecer só no dia seguinte\n- quando uma atualização precisa de reinício, você recebe uma notificação, e o OrkaLinux Center tem o botão Restart\n- a tela de login Terminal pede a senha no seu idioma\n- o sistema acerta a hora pela internet sozinho, e ao lado do Windows o relógio continua certo\n\nB4.1, pequena atualização (janeiro de 2027):\n\n- os papéis de parede antigos e extras baixam com um clique: Appearance > Wallpaper > More wallpapers. O botão Papéis de parede do Hello também leva até lá\n- Center > Linux kernel: Remove old kernels agora remove de verdade, junto com a entrada no menu de inicialização, e a lista atualiza na hora\n- instalador: mostra por que não dá para instalar ao lado do Windows e o que fazer, não mexe em um Windows hibernado e baixa sozinho uma versão mais nova antes de começar\n- Cancelar no instalador não reinicia mais o computador\n\nOi! O B4 é a maior atualização até agora. Novidades:\n\n- novo visual padrão: o papel de parede Trench, uma tela de login com um relógio grande e uma tela de carregamento em que o logo se enche de água\n- 4 papéis de parede novos (Trench, Tide, Aurora, Silk), escuros e claros\n- 4 telas de login novas e 6 layouts de painel no OrkaLinux Appearance\n- na aparência clara, as telas de login e de carregamento também ficam claras\n- 2 telas de inicialização animadas: Enchendo e Emergindo\n- OrkaLinux Appearance: você clica, olha a prévia e nada muda até clicar em Apply\n- instalador novo: cada etapa no estilo OrkaLinux, mais slides e início mais rápido pelo pendrive\n- primeira inicialização: você escolhe a aparência escura ou clara, a tela de login e a de inicialização\n- disco criptografado: um campo de senha de verdade ao iniciar. Se você usa systemd-boot, olhe em Center > Settings, pode ter uma correção esperando\n- Orka Game Booster: liga junto com o jogo, pode mostrar o FPS e depois deixa tudo como estava\n- Orka Drop: arquivos entre o celular e o computador, é só escanear um código\n- OrkaLinux Center: logs para relatar erros, correções automáticas do OrkaLinux e, em notebooks, modo de energia\n- o Recovery inicia mesmo sem /sbin/init e o repara\n- Recovery no pendrive: conserta um sistema instalado ou reinstala mantendo seus arquivos, em 8 idiomas\n- redefinir antes de passar o computador adiante, e o Recovery pede a senha antes de abrir um terminal ou trocar uma senha. Em Center > Settings você escolhe o que funciona sem ela\n- um ponto de restauração antes de cada grande atualização (se você usa o OrkaLinux Backup)\n\nOs papéis de parede antigos (Karmelek e EC-2 também) não vêm mais no sistema. Você pode baixá-los no Appearance, o botão Papéis de parede do Hello leva até lá. Se você usa um deles, ele fica.\n\nAinda é uma beta, então algo pode quebrar. Se quebrar, me escreva no Discord:\n@ORKA_DISCORD@\n\nObrigado por testar!",
    },
    "uk": {
        "key_title": "Ключ до вашого диска потребує виправлення",
        "key_text": "Відкрийте OrkaLinux Center і натисніть Fix it.",
        "btn_booster": "Orka Game Booster",
        "desc_booster": "Швидші ігри, FPS на екрані",
        "btn_drop": "Orka Drop",
        "desc_drop": "Файли з телефона й на нього",
        "look_title": "Хочете новий вигляд B4?",
        "look_text": "Шпалери Trench, екран входу з великим годинником і новий екран запуску. Панель і файли не зміняться, а повернути все можна в OrkaLinux Appearance.",
        "look_yes": "Новий вигляд",
        "look_no": "Залишити мій",
        "new_title": "OrkaLinux {ver} готовий",
        "new_text": "Встановіть його в OrkaLinux Center > Settings > Update now.",
        "low_space": "На диску залишилося лише {free}. Програми з Flathub займають багато місця (часто 1-3 ГБ разом із бібліотеками), тож встановлення може не вдатися. Звільніть трохи місця (наприклад, Center > Cleanup або видаліть стару точку відновлення) або спробуйте все одно.",
        "try_anyway": "Спробувати все одно",
        "subtitle": "@ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@ · by _inc0gnit0",
        "title": "Ласкаво просимо до OrkaLinux!",
        "welcome_text_live": "Дякую, що обрали OrkaLinux! Він базується на Debian 13 (Trixie) з робочим столом KDE Plasma. Спробуйте без встановлення або встановіть на диск одразу.",
        "welcome_text_installed": "Дякую, що встановили OrkaLinux! Радий бачити вас у спільноті, сподіваюся, ви залишитеся. _inc0gnit0",
        "btn_readme": "Прочитай мене",
        "desc_readme": "Що всередині",
        "btn_release": "Про випуск",
        "desc_release": "Що нового в @ORKA_VERSION@",
        "btn_site": "Сайт проєкту",
        "desc_site": "Завантаження та новини",
        "btn_discord": "Discord",
        "desc_discord": "Спілкування зі спільнотою",
        "btn_apps": "Програми",
        "desc_apps": "Магазин програм",
        "btn_extras": "Більше програм",
        "desc_extras": "Steam, OBS, GIMP та інше",
        "btn_nvidia": "Драйвери NVIDIA",
        "desc_nvidia": "Уся потужність відеокарти",
        "btn_walls": "Шпалери", "desc_walls": "Старіші й додаткові",
        "btn_look": "OrkaLinux Appearance",
        "desc_look": "Панель, кольори, шпалери, ефекти",
        "btn_center": "OrkaLinux Center",
        "desc_center": "Драйвери, ядро, очищення",
        "btn_backup": "OrkaLinux Backup",
        "desc_backup": "Точки відновлення",
        "extras_count": "Вибрано: {n}",
        "btn_install": "Встановити OrkaLinux",
        "autostart": "Запускати при старті",
        "dark_mode": "Темна тема",
        "close": "Закрити",
        "cancel": "Скасувати",
        "extras_title": "Більше програм",
        "extras_intro": "Позначте програми, які хочете. Вони беруться з Flathub і оновлюються разом з рештою системи (Discover).",
        "extras_install": "Встановити вибрані",
        "installed": "встановлено",
        "cat_games": "Ігри",
        "cat_create": "Творчість",
        "cat_internet": "Інтернет і музика",
        "cat_dev": "Робота та інше",
        "cat_ai": "ШІ",
        "term_done": "Готово! Це вікно зараз закриється.",
        "term_failed": "Щось пішло не так. Зробіть знімок цього вікна й надішліть мені в Discord OrkaLinux. Натисніть Enter, щоб закрити.",
        "no_terminal": "Не вдалося відкрити термінал.",
        "readme_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@)\n================================\n\nOrkaLinux - це дистрибутив Linux на основі Debian 13 (Trixie)\nз робочим столом KDE Plasma, створений _inc0gnit0.\n\nЩо всередині:\n- Firefox - браузер (напряму від Mozilla)\n- Discord - месенджер (оновлюється сам)\n- VLC - медіаплеєр\n- LibreOffice - офісний пакет\n- Discover + Flathub - тисячі програм для встановлення\n- Друк - принтери додаються в Налаштуваннях системи\n- Fastfetch - інформація про систему\n- Calamares - встановлювач системи\n\nПриватність і швидкість:\n- Без телеметрії: система нічого про вас не надсилає, і не треба створювати жодних акаунтів\n- У Firefox вимкнено телеметрію та дослідження Mozilla\n- Брандмауер увімкнено з першого запуску\n- Виправлення безпеки Debian встановлюються самі (вимикається в OrkaLinux Center)\n- zram замість повільного swap на диску, тож старі комп'ютери менше гальмують\n- Жодної реклами, акаунтів і зайвого у фоні\n\nOrkaLinux робить одна людина, _inc0gnit0. Якщо щось не працює або у вас\nє ідея, напишіть мені в Discord, буду радий поговорити.\n\nСайт проєкту:\n@ORKA_URL@\n\nDiscord:\n@ORKA_DISCORD@",
        "release_text": "OrkaLinux @ORKA_VERSION@ (@ORKA_CODENAME@) · build @ORKA_BUILD@\n\nВиправлення 4201 (січень 2027):\n\nПерепрошую за стільки оновлень поспіль і за помилки в них. Це одне, більше, після перевірки всієї системи:\n\n- драйвер NVIDIA знову встановлюється однією кнопкою, також для RTX 50 і старіших карт від GTX 750. Якщо встановлення не вдасться, усе повернеться, як було\n- Steam запускається без помилки про дозволи й бачить геймпади\n- Orka Game Booster не зависає, коли ввімкнути FPS під час гри\n- LibreOffice має вигляд решти системи, а не програми 30-річної давності\n- екрани входу й завантаження змінюються разом із темою, а екран запуску теж, якщо хочете. Можна залишити й звичайні кнопки вікон\n- OrkaLinux Backup стежить за вільним місцем і більше не забиває диск\n- перед скиданням комп'ютера є 3 секунди, щоб передумати\n- файли .exe відкриваються в Bottles. Якщо його немає, одне натискання встановить і підготує його\n- музика й фільми відкриваються у VLC, а електронні книги в Okular\n\nB4.2, теми (січень 2027):\n\n- Appearance > Themes: Trench, Lagoon, Coral і Basalt. Одне натискання змінює кольори, шпалери, кнопки вікон і програми Orka, а панель лишається, як була. Кожна тема має темний і світлий варіант\n- Appearance > Colours: ваш колір акценту не зникає, коли ви перемикаєте темний і світлий вигляд, а From theme повертає колір теми\n- Recovery підключається до Wi-Fi, коли для відновлення потрібен інтернет\n- встановити поруч із Windows стало простіше: встановлювач сам вибирає Windows, а місце ви ділите одним повзунком\n- Center > Settings: Check for updates одразу питає сервери про нові версії. Раніше нова версія могла з'явитися лише наступного дня\n- коли оновленню потрібен перезапуск, ви отримаєте сповіщення, а в OrkaLinux Center є кнопка Restart\n- екран входу Terminal питає пароль вашою мовою\n- система сама бере час з інтернету, а поруч із Windows годинник більше не збивається\n\nB4.1, невелике оновлення (січень 2027):\n\n- старіші й додаткові шпалери завантажуються одним натисканням: Appearance > Wallpaper > More wallpapers. Туди веде й кнопка «Шпалери» в Hello\n- Center > Linux kernel: Remove old kernels тепер справді видаляє старі ядра разом із пунктом у меню запуску, а список одразу оновлюється\n- встановлювач: пояснює, чому не можна встановити поруч із Windows і що з цим робити, не чіпає Windows у сплячому режимі й перед запуском сам завантажує новішу версію\n- «Скасувати» у встановлювачі більше не перезавантажує комп'ютер\n\nПривіт! B4 — найбільше оновлення досі. Що нового:\n\n- новий типовий вигляд: шпалери Trench, екран входу з великим годинником і екран завантаження, де логотип наповнюється водою\n- 4 нові шпалери (Trench, Tide, Aurora, Silk), темні й світлі\n- 4 нові екрани входу та 6 макетів панелі в OrkaLinux Appearance\n- зі світлим виглядом екрани входу й завантаження теж світлі\n- 2 анімовані екрани запуску: Наповнення й Виринання\n- OrkaLinux Appearance: натискаєте, дивитеся попередній перегляд, а змінюється все лише після «Apply»\n- новий встановлювач: кожен крок у стилі OrkaLinux, більше слайдів і швидший запуск із флешки\n- перший запуск: ви вибираєте темний чи світлий вигляд, екран входу й екран запуску\n- зашифрований диск: справжнє поле для пароля під час запуску. Якщо у вас systemd-boot, загляньте в Center > Settings, там може чекати виправлення\n- Orka Game Booster: вмикається разом із грою, може показувати FPS, а потім усе повертає назад\n- Orka Drop: файли між телефоном і комп'ютером, досить відсканувати код\n- OrkaLinux Center: збирання журналів для звіту про помилку, автоматичні виправлення OrkaLinux, а на ноутбуках ще й режим живлення\n- Recovery запускається навіть без /sbin/init і відновлює його\n- Recovery на флешці: полагодити встановлену систему або встановити її знову, зберігши файли, 8 мовами\n- скидання перед тим, як віддати комп'ютер, а Recovery питає пароль, перш ніж відкрити термінал чи змінити пароль. У Center > Settings можна вибрати, що працює без нього\n- точка відновлення перед кожним великим оновленням (якщо ви користуєтеся OrkaLinux Backup)\n\nСтаріших шпалер (також Karmelek та EC-2) у системі вже немає. Їх можна завантажити в Appearance, туди веде кнопка «Шпалери» в Hello. Якщо якісь із них у вас встановлені, вони залишаться.\n\nЦе досі бета, тож щось може зламатися. Якщо так, пишіть мені в Discord:\n@ORKA_DISCORD@\n\nДякую за тестування!",
    },
}

LANG_FILE = os.path.expanduser("~/.config/orkalinux/lang")
LOCALES = {
    "pl": "pl_PL.UTF-8", "en": "en_US.UTF-8", "de": "de_DE.UTF-8", "fr": "fr_FR.UTF-8",
    "es": "es_ES.UTF-8", "it": "it_IT.UTF-8", "pt": "pt_BR.UTF-8", "uk": "uk_UA.UTF-8",
}

LANG_NAMES = {
    "pl": "Polski",
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "it": "Italiano",
    "pt": "Português",
    "uk": "Українська",
}

EXTRAS_FILE = "/usr/share/orkalinux/extras.json"
EXTRAS_ICONS = "/usr/share/orkalinux/extras-icons"
FLATHUB_ICONS = "/var/lib/flatpak/appstream/flathub/x86_64/active/icons/128x128"
ORKA_APPS = "/usr/share/{0}/{0}.py"


EXTRAS_SCRIPTS = "/usr/share/orkalinux/extras"


def load_extras():
    try:
        with open(EXTRAS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


CSS = b"""
window.orka { background-color: #070b26; }

.hero-title { color: #ffffff; font-size: 26px; font-weight: 800; }
.hero-sub { color: rgba(255, 255, 255, 0.70); font-size: 12px; }

.welcome { color: #c9d1ff; font-size: 13px; }

button.card {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 12px 14px;
    box-shadow: none;
    text-shadow: none;
    -gtk-icon-shadow: none;
    transition: all 220ms cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
button.card:hover {
    background-color: rgba(90, 110, 255, 0.18);
    border-color: rgba(140, 155, 255, 0.60);
    box-shadow: 0 6px 18px rgba(20, 30, 160, 0.45);
}
button.card:active { background-color: rgba(90, 110, 255, 0.32); }
button.card image {
    -gtk-icon-transform: scale(1);
    transition: -gtk-icon-transform 220ms ease-out;
}
button.card:hover image { -gtk-icon-transform: scale(1.18); }
.card-title { color: #ffffff; font-weight: bold; font-size: 14px; }
.card-desc { color: rgba(255, 255, 255, 0.60); font-size: 11px; }

button.install {
    background-image: linear-gradient(90deg, #2b3bff, #6a2bff);
    color: #ffffff;
    border: none;
    border-radius: 14px;
    padding: 12px 34px;
    font-size: 15px;
    font-weight: bold;
    text-shadow: none;
    box-shadow: 0 4px 14px rgba(60, 70, 255, 0.35);
    transition: all 250ms ease-out;
}
button.install label { color: #ffffff; }
button.install:hover {
    background-image: linear-gradient(90deg, #4050ff, #7d45ff);
    box-shadow: 0 8px 28px rgba(100, 110, 255, 0.70);
}

button.primary {
    background-image: linear-gradient(90deg, #2b3bff, #6a2bff);
    border: none;
    border-radius: 10px;
    padding: 6px 20px;
    text-shadow: none;
    box-shadow: none;
}
button.primary label { color: #ffffff; font-weight: bold; }
button.primary:hover { background-image: linear-gradient(90deg, #4050ff, #7d45ff); }
button.primary:disabled { background-image: none; background-color: rgba(255, 255, 255, 0.08); }
button.primary:disabled label { color: rgba(255, 255, 255, 0.35); }

.footer { background-color: #050820; border-top: 1px solid rgba(255, 255, 255, 0.08); }
.footer label { color: rgba(255, 255, 255, 0.75); }
switch { border-radius: 14px; background-image: none; background-color: rgba(255, 255, 255, 0.15); border: none; transition: all 200ms ease-out; }
switch:checked { background-color: #3b4bff; }
switch slider { border-radius: 14px; background-image: none; background-color: #ffffff; border: none; box-shadow: none; }

button.install-small {
    background-image: none;
    background-color: #4f58f0;
    border: none;
    border-radius: 10px;
    padding: 8px 16px;
}
button.install-small label { color: #ffffff; font-weight: bold; }
button.install-small:hover { background-color: #646cff; }
button.ghost {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.08);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 10px;
    padding: 6px 20px;
    text-shadow: none;
    box-shadow: none;
    transition: all 200ms ease-out;
}
button.ghost label { color: #ffffff; }
button.ghost:hover { background-color: rgba(255, 255, 255, 0.16); }

combobox button {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 10px;
    text-shadow: none;
    box-shadow: none;
}
combobox button:hover, combobox button:focus, combobox button:checked { background-image: none; background-color: rgba(255, 255, 255, 0.17); border-color: rgba(140, 155, 255, 0.60); }
combobox button label, combobox button cellview, combobox arrow { color: #ffffff; }
menu { background-color: #0f1438; border: 1px solid rgba(140, 155, 255, 0.30); border-radius: 10px; padding: 4px; }
menu menuitem { background-image: none; background-color: transparent; border: none; border-radius: 7px; padding: 6px 12px; }
menu menuitem label, menu menuitem cellview { color: #e3e7ff; }
menu menuitem:hover { background-color: #4f58f0; }

.doc-title { color: #ffffff; font-size: 20px; font-weight: 800; }
scrolledwindow.doc {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
}
scrolledwindow.doc viewport { background-color: transparent; }
.doc-text { color: #dfe4ff; font-size: 13px; }
dialog.orka, dialog.orka box, dialog.orka scrolledwindow, dialog.orka viewport { background-color: #0b1033; }
dialog.orka label { color: #e3e7ff; font-family: monospace; }

dialog.picker, dialog.picker box, dialog.picker scrolledwindow, dialog.picker viewport { background-color: #0b1033; }
dialog.picker label { color: #e3e7ff; }
.picker-intro { color: #c9d1ff; font-size: 13px; }
.picker-cat { color: #8f9cff; font-weight: bold; font-size: 13px; }
.picker-name { color: #ffffff; font-weight: bold; }
.picker-desc { color: rgba(255, 255, 255, 0.55); font-size: 11px; }
.picker-count { color: #c9d1ff; font-weight: bold; }

button.app-tile {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 14px 8px 12px 8px;
    box-shadow: none;
    text-shadow: none;
    transition: all 180ms ease-out;
}
button.app-tile:hover { background-color: rgba(90, 110, 255, 0.14); border-color: rgba(140, 155, 255, 0.45); }
button.app-tile:checked {
    background-color: rgba(79, 88, 240, 0.30);
    border-color: #8a93ff;
    box-shadow: 0 0 0 1px #8a93ff, 0 6px 18px rgba(40, 50, 200, 0.45);
}
button.app-tile:disabled { background-color: rgba(255, 255, 255, 0.03); border-color: rgba(255, 255, 255, 0.05); }
button.app-tile:disabled .picker-name { color: rgba(255, 255, 255, 0.55); }
.tile-mark { background-color: #4f58f0; color: #ffffff; border-radius: 11px; font-weight: bold; font-size: 11px; padding: 1px 6px; }
.tile-done { background-color: rgba(61, 220, 151, 0.20); color: #3ddc97; border-radius: 9px; font-size: 10px; font-weight: bold; padding: 1px 7px; }
flowboxchild { padding: 0; background: none; }
.extras-bar { margin-top: 6px; }
"""


LIGHT_CSS = b"""
.hero-title { color: #161a48; }
.hero-sub { color: rgba(22, 26, 72, 0.72); }
combobox button { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.20); }
combobox button:hover, combobox button:focus, combobox button:checked { background-color: #eef0ff; border-color: #8a93ff; }
combobox button label, combobox button cellview, combobox arrow { color: #161a36; }
menu { background-color: #ffffff; border-color: rgba(79, 88, 240, 0.30); }
menu menuitem label, menu menuitem cellview { color: #252a4a; }
menu menuitem:hover label, menu menuitem:hover cellview { color: #ffffff; }
window.orka { background-color: #f3f5fc; }
.welcome { color: #3a4170; }
button.card { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.12); }
button.card:hover { background-color: #eef0ff; border-color: #8a93ff; box-shadow: 0 6px 18px rgba(60, 70, 200, 0.18); }
button.card:active { background-color: #e2e5ff; }
.card-title { color: #161a36; }
.card-desc { color: rgba(22, 26, 54, 0.60); }

button.primary:disabled { background-color: rgba(20, 30, 90, 0.10); }
button.primary:disabled label { color: rgba(22, 26, 54, 0.40); }
button.ghost { background-color: rgba(30, 40, 120, 0.06); border-color: rgba(30, 40, 120, 0.14); color: #161a36; }
button.ghost label, button.ghost image { color: #161a36; }
button.ghost:hover { background-color: rgba(30, 40, 120, 0.12); }

.footer { background-color: #e8ebf8; border-top-color: rgba(20, 30, 90, 0.10); }
.footer label { color: rgba(22, 26, 54, 0.80); }
switch { background-color: rgba(20, 30, 90, 0.18); }
switch:checked { background-color: #3b4bff; }
/* biale kolko na bialej karcie potrzebuje obwodki */
switch slider { border: 1px solid rgba(20, 30, 90, 0.30); }
switch:checked slider { border-color: #3b4bff; }

.doc-title { color: #161a36; }
scrolledwindow.doc { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.12); }
.doc-text { color: #252a4a; }

.picker-intro, .picker-count { color: #3a4170; }
.picker-cat { color: #3b46d6; }
.picker-name { color: #161a36; }
.picker-desc { color: rgba(22, 26, 54, 0.60); }
button.app-tile { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.12); }
button.app-tile:hover { background-color: #eef0ff; border-color: rgba(108, 120, 255, 0.60); }
button.app-tile:checked { background-color: rgba(79, 88, 240, 0.12); border-color: #6c78ff; box-shadow: 0 0 0 1px #6c78ff; }
button.app-tile:disabled { background-color: rgba(255, 255, 255, 0.60); border-color: rgba(30, 40, 120, 0.06); }
button.app-tile:disabled .picker-name { color: rgba(22, 26, 54, 0.50); }
.tile-done { background-color: rgba(19, 138, 90, 0.12); color: #138a5a; }
"""


def system_lang():
    if IS_LIVE:
        try:
            with open(LANG_FILE) as f:
                code = f.read().strip()
            if code in TRANSLATIONS:
                return code
        except OSError:
            pass
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var, "")
        if value and value not in ("C", "POSIX"):
            code = value.split(":")[0][:2]
            return code if code in TRANSLATIONS else "en"
    return "en"


def nvidia_wanted():
    if os.path.isdir("/sys/module/nvidia"):
        return False
    try:
        kind = subprocess.run(["/usr/sbin/orkalinux-nvidia-install", "--card"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return kind.strip() in ("new", "legacy")


def package_installed(name):
    try:
        out = subprocess.run(["dpkg-query", "-W", "-f=${Status}", name],
                             capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return out.strip().endswith("installed") and "not-installed" not in out


def installed_flatpaks():
    try:
        out = subprocess.run(["flatpak", "list", "--app", "--columns=application"],
                             capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return set(out.split())


def is_dark_mode():
    for path in (os.path.expanduser("~/.config/kdeglobals"), "/etc/xdg/kdeglobals"):
        try:
            with open(path, encoding="utf-8") as f:
                group = None
                for line in f:
                    line = line.strip()
                    if line.startswith("["):
                        group = line
                    elif group == "[Colors:Window]" and line.startswith("BackgroundNormal="):
                        r, g, b = (int(v) for v in line.split("=", 1)[1].split(",")[:3])
                        return 0.2126 * r + 0.7152 * g + 0.0722 * b < 128
        except (OSError, ValueError):
            continue
    return True


def build_cards():
    cards = [
        ("readme", ["help-about", "dialog-information"], "dialog:readme_text"),
        ("release", ["text-x-changelog", "text-x-generic"], "dialog:release_text"),
        ("site", ["internet-web-browser", "applications-internet"], SITE_URL),
        ("discord", ["discord", "applications-internet"], DISCORD_URL),
        ("apps", ["plasmadiscover", "system-software-install", "applications-other"], "plasma-discover"),
        ("walls", ["preferences-desktop-wallpaper", "image-x-generic"], ORKA_APPS.format("orka-wyglad") + " wall-online"),
        ("look", ["orka-wyglad", "preferences-desktop-theme"], ORKA_APPS.format("orka-wyglad")),
        ("center", ["orka-centrum", "preferences-system"], ORKA_APPS.format("orka-centrum")),
    ]
    if os.path.exists(ORKA_APPS.format("orka-booster")) and not IS_LIVE:
        cards.append(("booster", ["orka-booster", "applications-games"], ORKA_APPS.format("orka-booster")))
    if os.path.exists(ORKA_APPS.format("orka-drop")) and not IS_LIVE:
        cards.append(("drop", ["orka-drop", "smartphone"], ORKA_APPS.format("orka-drop")))
    if not IS_LIVE:
        cards.append(("backup", ["orka-kopia", "document-revert"], ORKA_APPS.format("orka-kopia")))
        cards.append(("extras", ["applications-games", "package-x-generic", "applications-other"], "extras:"))
        if nvidia_wanted():
            cards.append(("nvidia", ["nvidia", "video-display", "preferences-desktop-display"],
                          ORKA_APPS.format("orka-centrum") + " drivers"))
    return cards


UPGRADED = "/var/lib/orkalinux/upgraded-from"
STATE_DIR = os.path.expanduser("~/.config/orkalinux")
VERSION = "@ORKA_VERSION_ID@"
VERSION_MAJOR = VERSION.split(".")[0]
DEFAULT_WALLPAPER = "/usr/share/desktop-base/orkalinux-theme/wallpaper"


def state_read(name):
    try:
        with open(os.path.join(STATE_DIR, name), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def state_write(name, value):
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(os.path.join(STATE_DIR, name), "w", encoding="utf-8") as f:
            f.write(value + "\n")
    except OSError:
        pass


def upgraded_from():
    """Główny numer wersji sprzed aktualizacji (np. "3") albo pusty po czystej instalacji."""
    try:
        with open(UPGRADED, encoding="utf-8") as f:
            return f.read().strip().split(".")[0]
    except OSError:
        return ""


def news_pending():
    return bool(upgraded_from()) and not IS_LIVE and state_read("seen-version") != VERSION_MAJOR


def mark_news_seen():
    state_write("seen-version", VERSION_MAJOR)


def look_question():
    old = upgraded_from()
    return old.isdigit() and int(old) < 4 and not IS_LIVE and not state_read("look-asked")


def notify_new_version(tr):
    try:
        out = subprocess.run(["apt-cache", "policy", "orkalinux-base"], capture_output=True, text=True, timeout=30,
                             env=dict(os.environ, LC_ALL="C")).stdout
    except (OSError, subprocess.SubprocessError):
        return
    found = {}
    for line in out.splitlines():
        key, _, value = line.strip().partition(": ")
        if key in ("Installed", "Candidate"):
            found[key] = ".".join(value.strip().split("+")[0].split(".")[:2])
    new, now = found.get("Candidate", ""), found.get("Installed", "")
    if not new[:1].isdigit() or not now[:1].isdigit() or new == now or state_read("notified-version") == new:
        return
    name = "B" + (new[:-2] if new.endswith(".0") else new)
    try:
        subprocess.run(["notify-send", "-a", "OrkaLinux", "-i", "orka-hello", tr["new_title"].format(ver=name),
                        tr["new_text"]], timeout=20)
        state_write("notified-version", new)
    except (OSError, subprocess.SubprocessError):
        pass


def notify_disk_key(tr):
    try:
        if subprocess.run(["/usr/sbin/orkalinux-disk-key", "check"], timeout=10).returncode == 0:
            subprocess.run(["notify-send", "-a", "OrkaLinux", "-i", "orka-centrum", "-u", "critical",
                            tr["key_title"], tr["key_text"]], timeout=20)
    except (OSError, subprocess.SubprocessError):
        pass


def check_in_background():
    if IS_LIVE:
        return False
    if news_pending() and not os.path.exists(AUTOSTART_FILE):
        return True
    time.sleep(90)
    notify_disk_key(TRANSLATIONS[system_lang()])
    notify_new_version(TRANSLATIONS[system_lang()])
    return False


class OrkaLinuxHello(Gtk.Window):
    def __init__(self):
        super().__init__()
        self.lang = system_lang()
        self.tr = TRANSLATIONS[self.lang]
        self.cards = build_cards()
        self.set_title(self.tr["title"])
        self.set_icon_name("orka-hello")
        width = 1120 if len(self.cards) > 6 else 860
        self.room = screen_room()
        self.small = self.room[0] < width or self.room[1] < 540
        self.set_default_size(min(width, self.room[0]), -1)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)
        self.get_style_context().add_class("orka")

        self.dark = Gtk.CssProvider()
        self.dark.load_from_data(self.painted(CSS))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), self.dark, Gtk.STYLE_PROVIDER_PRIORITY_USER)
        self.light = None
        self.logo = None
        self.set_light(not is_dark_mode())
        orka.watch_look(self.on_look_changed)

        self.root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(self.root)
        self.build_ui()
        self.news = news_pending()
        if self.news:
            mark_news_seen()
            self.show_text_dialog("release_text")

    @staticmethod
    def painted(css, lift=True):
        return orkatheme.tint(css.decode("utf-8"), orka.theme(), lift).encode("utf-8")

    def on_look_changed(self):
        orka.set_theme(orkatheme.current())
        self.dark.load_from_data(self.painted(CSS))
        if self.light is not None:
            self.light.load_from_data(self.painted(LIGHT_CSS, False))
        self.set_light(not is_dark_mode())
        self.dark_switch.set_active(is_dark_mode())
        self.queue_draw()

    def set_light(self, on):
        Trench.light = bool(on)
        self.paint_logo()
        screen = Gdk.Screen.get_default()
        if on and self.light is None:
            self.light = Gtk.CssProvider()
            self.light.load_from_data(self.painted(LIGHT_CSS, False))
            Gtk.StyleContext.add_provider_for_screen(screen, self.light, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        elif not on and self.light is not None:
            Gtk.StyleContext.remove_provider_for_screen(screen, self.light)
            self.light = None

    def paint_logo(self):
        if self.logo is None:
            return
        try:
            scale = self.logo.get_scale_factor()
            pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(LOGO_WHITE, 96 * scale, 96 * scale, True)
        except GLib.Error:
            self.logo.set_from_icon_name("orkalinux", Gtk.IconSize.DIALOG)
            return
        if Trench.light and pix.get_has_alpha():
            w, h, stride = pix.get_width(), pix.get_height(), pix.get_rowstride()
            data = bytearray(pix.get_pixels())
            ink = bytes(round(v * 255) for v in orka.themed((0.086, 0.102, 0.282), False))
            for y in range(h):
                for x in range(y * stride, y * stride + w * 4, 4):
                    data[x:x + 3] = ink
            pix = GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(data)), GdkPixbuf.Colorspace.RGB, True, 8, w, h, stride)
        self.logo.set_from_surface(Gdk.cairo_surface_create_from_pixbuf(pix, scale, None))


    def build_ui(self):
        for child in self.root.get_children():
            self.root.remove(child)
        self.reveals = []

        self.root.pack_start(self.build_hero(), False, False, 0)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        body.set_margin_top(22)
        body.set_margin_bottom(22)
        body.set_margin_start(28)
        body.set_margin_end(28)
        self.pages = Gtk.Stack()
        self.pages.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.pages.set_transition_duration(250)
        self.pages.set_homogeneous(True)
        home = body
        if self.small:
            home = Gtk.ScrolledWindow()
            home.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            home.set_min_content_height(max(200, min(420, self.room[1] - 184)))
            home.add(body)
        self.pages.add_named(home, "home")
        self.pages.add_named(self.build_text_page(), "text")
        self.root.pack_start(self.pages, True, True, 0)

        welcome = Gtk.Label(label=self.tr["welcome_text_live" if IS_LIVE else "welcome_text_installed"])
        welcome.set_line_wrap(True)
        welcome.set_max_width_chars(90)
        welcome.set_xalign(0)
        welcome.get_style_context().add_class("welcome")
        body.pack_start(self.animated(welcome), False, False, 0)

        columns = 4 if len(self.cards) > 6 and self.room[0] >= 1120 else 3
        grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        for i, (key, icons, action) in enumerate(self.cards):
            grid.attach(self.animated(self.build_card(key, icons, action)), i % columns, i // columns, 1, 1)
        body.pack_start(grid, False, False, 0)

        if IS_LIVE:
            install = Gtk.Button()
            install.get_style_context().add_class("install")
            box = Gtk.Box(spacing=12)
            try:
                box.pack_start(file_image(LOGO_WHITE, 26, 26), False, False, 0)
            except GLib.Error:
                pass
            box.pack_start(Gtk.Label(label=self.tr["btn_install"]), False, False, 0)
            install.add(box)
            install.set_halign(Gtk.Align.CENTER)
            install.connect("clicked", self.on_action, "orka-install")
            body.pack_start(self.animated(install), False, False, 4)

        self.root.pack_end(self.build_footer(), False, False, 0)
        self.show_all()
        self.start_animation()

    def build_hero(self):
        overlay = Gtk.Overlay()
        back = Trench()
        back.set_size_request(-1, 120 if self.small else 170)
        overlay.add(back)

        row = Gtk.Box(spacing=20)
        row.set_margin_start(32)
        row.set_margin_end(24)
        row.set_margin_top(20)
        row.set_margin_bottom(28)
        self.logo = Gtk.Image()
        self.logo.connect("notify::scale-factor", lambda *_: self.paint_logo())
        self.paint_logo()
        row.pack_start(self.logo, False, False, 0)

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        texts.set_valign(Gtk.Align.CENTER)
        title = Gtk.Label(label=self.tr["title"], xalign=0)
        title.get_style_context().add_class("hero-title")
        sub = Gtk.Label(label="OrkaLinux " + self.tr["subtitle"], xalign=0)
        sub.get_style_context().add_class("hero-sub")
        texts.pack_start(title, False, False, 0)
        texts.pack_start(sub, False, False, 0)
        row.pack_start(texts, True, True, 0)

        if IS_LIVE:
            lang = Gtk.ComboBoxText()
            for code, name in LANG_NAMES.items():
                lang.append(code, name)
            lang.set_active_id(self.lang)
            lang.set_valign(Gtk.Align.START)
            lang.connect("changed", self.on_lang_changed)
            row.pack_end(lang, False, False, 0)

        overlay.add_overlay(self.animated(row))
        return overlay

    def build_card(self, key, icons, action):
        button = Gtk.Button()
        button.get_style_context().add_class("card")
        box = Gtk.Box(spacing=12)
        if key == "discord" and os.path.exists("/usr/share/pixmaps/discord.png"):
            icon = file_image("/usr/share/pixmaps/discord.png", 32, 32)
        else:
            icon = icon_image(icons, 32)
        box.pack_start(icon, False, False, 0)

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        title = Gtk.Label(label=self.tr["btn_" + key], xalign=0)
        title.get_style_context().add_class("card-title")
        desc = Gtk.Label(label=self.tr["desc_" + key], xalign=0)
        desc.get_style_context().add_class("card-desc")
        for lab in (title, desc):
            lab.set_ellipsize(3)
        button.set_tooltip_text(self.tr["desc_" + key])
        texts.pack_start(title, False, False, 0)
        texts.pack_start(desc, False, False, 0)
        box.pack_start(texts, True, True, 0)

        button.add(box)
        button.connect("clicked", self.on_action, action)
        return button

    def build_footer(self):
        footer = Gtk.Box(spacing=10)
        footer.get_style_context().add_class("footer")
        inner = Gtk.Box(spacing=10)
        inner.set_margin_start(28)
        inner.set_margin_end(20)
        inner.set_margin_top(10)
        inner.set_margin_bottom(10)

        switch = Gtk.Switch()
        switch.set_active(os.path.exists(AUTOSTART_FILE))
        switch.set_valign(Gtk.Align.CENTER)
        switch.connect("notify::active", self.on_autostart_toggled)
        inner.pack_start(switch, False, False, 0)
        inner.pack_start(Gtk.Label(label=self.tr["autostart"]), False, False, 0)

        dark = self.dark_switch = Gtk.Switch()
        dark.set_active(is_dark_mode())
        dark.set_valign(Gtk.Align.CENTER)
        dark.set_margin_start(24)
        dark.connect("notify::active", self.on_dark_toggled)
        inner.pack_start(dark, False, False, 0)
        inner.pack_start(Gtk.Label(label=self.tr["dark_mode"]), False, False, 0)

        close = Gtk.Button(label=self.tr["close"])
        close.get_style_context().add_class("ghost")
        close.connect("clicked", lambda *_: Gtk.main_quit())
        inner.pack_end(close, False, False, 0)

        footer.pack_start(inner, True, True, 0)
        return footer


    def animated(self, widget):
        revealer = Gtk.Revealer()
        revealer.set_transition_type(Gtk.RevealerTransitionType.CROSSFADE)
        revealer.set_transition_duration(450)
        revealer.add(widget)
        self.reveals.append(revealer)
        return revealer

    def start_animation(self):
        for i, revealer in enumerate(self.reveals):
            GLib.timeout_add(80 + i * 70, self.reveal, revealer)

    @staticmethod
    def reveal(revealer):
        revealer.set_reveal_child(True)
        return GLib.SOURCE_REMOVE


    def on_action(self, widget, action):
        if action.startswith("dialog:"):
            self.show_text_dialog(action.split(":", 1)[1])
        elif action == "extras:":
            self.show_extras()
        elif action.startswith("http"):
            subprocess.Popen(["xdg-open", action])
        elif action == "orka-install":
            env = dict(os.environ)
            loc = LOCALES.get(self.lang, "en_US.UTF-8")
            env.update(LANG=loc, LC_MESSAGES=loc, LANGUAGE=self.lang)
            subprocess.Popen(["orka-install"], env=env)
            GLib.timeout_add(400, lambda: self.close() or False)
        else:
            subprocess.Popen(shlex.split(action))
            if action == "orka-install":
                GLib.timeout_add(400, lambda: self.close() or False)

    def build_text_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        page.set_margin_top(18)
        page.set_margin_bottom(18)
        page.set_margin_start(28)
        page.set_margin_end(28)
        top = Gtk.Box(spacing=12)
        back = Gtk.Button()
        back.get_style_context().add_class("ghost")
        back.add(Gtk.Image.new_from_icon_name("go-previous-symbolic", Gtk.IconSize.BUTTON))
        back.connect("clicked", lambda *_: self.pages.set_visible_child_name("home"))
        top.pack_start(back, False, False, 0)
        self.text_icons = ["help-about"]
        self.text_icon = icon_image(self.text_icons, 28)
        top.pack_start(self.text_icon, False, False, 0)
        self.text_title = Gtk.Label(xalign=0)
        self.text_title.get_style_context().add_class("doc-title")
        top.pack_start(self.text_title, True, True, 0)
        page.pack_start(top, False, False, 0)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_min_content_height(110 if self.small else 230)
        scrolled.get_style_context().add_class("doc")
        self.text_body = Gtk.Label(xalign=0, yalign=0, selectable=True)
        self.text_body.set_line_wrap(True)
        self.text_body.set_max_width_chars(110)
        self.text_body.get_style_context().add_class("doc-text")
        self.text_body.set_margin_top(18)
        self.text_body.set_margin_bottom(18)
        self.text_body.set_margin_start(22)
        self.text_body.set_margin_end(22)
        scrolled.add(self.text_body)
        page.pack_start(scrolled, True, True, 0)

        self.look_bar = Gtk.Box(spacing=14)
        self.look_bar.get_style_context().add_class("doc")
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        for key, cls in (("look_title", "card-title"), ("look_text", "card-desc")):
            lab = Gtk.Label(label=self.tr[key], xalign=0)
            lab.set_line_wrap(True)
            lab.set_max_width_chars(80)
            lab.get_style_context().add_class(cls)
            texts.pack_start(lab, False, False, 0)
        for side in ("top", "bottom", "start"):
            getattr(texts, "set_margin_" + side)(14)
        self.look_bar.pack_start(texts, True, True, 0)
        for key, cls, use in (("look_yes", "install-small", True), ("look_no", "ghost", False)):
            btn = Gtk.Button(label=self.tr[key])
            btn.get_style_context().add_class(cls)
            btn.set_valign(Gtk.Align.CENTER)
            btn.set_margin_end(14 if not use else 0)
            btn.connect("clicked", self.on_look_answer, use)
            self.look_bar.pack_start(btn, False, False, 0)
        self.look_bar.show_all()
        self.look_bar.hide()
        self.look_bar.set_no_show_all(True)
        page.pack_start(self.look_bar, False, False, 0)
        return page

    def on_look_answer(self, _button, use):
        state_write("look-asked", VERSION_MAJOR)
        self.look_bar.hide()
        if use:
            self.run_in_terminal(["sudo", "/usr/sbin/orka-wyglad-helper", "newlook"])
            for cmd in (["plasma-apply-wallpaperimage", DEFAULT_WALLPAPER],
                        ["kwriteconfig6", "--file", "ksplashrc", "--group", "KSplash", "--key", "Theme", LOOK_DARK]):
                try:
                    subprocess.Popen(cmd)
                except OSError:
                    pass

    def show_text_dialog(self, text_key):
        readme = text_key == "readme_text"
        self.text_title.set_text(self.tr["btn_readme" if readme else "btn_release"])
        self.text_icons[:] = ["help-about", "dialog-information"] if readme else ["text-x-changelog", "text-x-generic"]
        self.text_icon.refresh()
        self.text_body.set_text(self.tr[text_key])
        self.pages.show_all()
        self.look_bar.set_visible(not readme and look_question())
        self.pages.set_visible_child_name("text")

    def extras_icon(self, app_id, name):
        """Ikona z Flathuba: ściągnięta przy budowaniu ISO albo z katalogu, który trzyma flatpak.
        Jak nigdzie jej nie ma – kafelek z literą."""
        for path in (EXTRAS_ICONS + "/%s.png" % app_id, FLATHUB_ICONS + "/%s.png" % app_id, FLATHUB_ICONS + "/%s.desktop.png" % app_id):
            if not os.path.exists(path):
                continue
            try:
                return file_image(path, 56, 56)
            except GLib.Error:
                pass
        area = Gtk.DrawingArea()
        area.set_size_request(56, 56)
        hue = sum(map(ord, app_id)) % 360 / 360.0

        def draw(widget, cr):
            import cairo
            import colorsys
            r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 0.95)
            grad = cairo.LinearGradient(0, 0, 56, 56)
            grad.add_color_stop_rgb(0, r, g, b)
            grad.add_color_stop_rgb(1, r * 0.45, g * 0.45, b * 0.75)
            radius = 14
            cr.new_sub_path()
            cr.arc(56 - radius, radius, radius, -math.pi / 2, 0)
            cr.arc(56 - radius, 56 - radius, radius, 0, math.pi / 2)
            cr.arc(radius, 56 - radius, radius, math.pi / 2, math.pi)
            cr.arc(radius, radius, radius, math.pi, 3 * math.pi / 2)
            cr.close_path()
            cr.set_source(grad)
            cr.fill()
            cr.set_source_rgb(1, 1, 1)
            cr.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(28)
            ext = cr.text_extents(name[0])
            cr.move_to(28 - ext.width / 2 - ext.x_bearing, 28 - ext.height / 2 - ext.y_bearing)
            cr.show_text(name[0])
            return False
        area.connect("draw", draw)
        return area

    def extras_tile(self, app, installed):
        tile = Gtk.ToggleButton()
        tile.get_style_context().add_class("app-tile")
        tile.set_size_request(150, 150)
        overlay = Gtk.Overlay()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        icon = self.extras_icon(app["id"], app["name"])
        icon.set_halign(Gtk.Align.CENTER)
        box.pack_start(icon, False, False, 2)
        name = Gtk.Label(label=app["name"])
        name.get_style_context().add_class("picker-name")
        name.set_ellipsize(3)
        name.set_max_width_chars(16)
        box.pack_start(name, False, False, 0)
        desc = Gtk.Label(label=app.get(self.lang, app["en"]))
        desc.get_style_context().add_class("picker-desc")
        desc.set_line_wrap(True)
        desc.set_justify(Gtk.Justification.CENTER)
        desc.set_max_width_chars(18)
        box.pack_start(desc, False, False, 0)
        overlay.add(box)

        mark = Gtk.Label(label=self.tr["installed"] if installed else "\u2713")
        mark.get_style_context().add_class("tile-done" if installed else "tile-mark")
        mark.set_halign(Gtk.Align.END)
        mark.set_valign(Gtk.Align.START)
        mark.set_no_show_all(True)
        overlay.add_overlay(mark)
        tile.add(overlay)

        if installed:
            tile.set_sensitive(False)
            mark.show()
        else:
            tile.connect("toggled", lambda t: mark.set_visible(t.get_active()))
        return tile

    def show_extras(self):
        """Kafelki z programami z Flathuba do zaznaczenia; instalacja w terminalu.
        Strona wjeżdża w oknie Hello (jak Readme), strzałka wraca."""
        installed = installed_flatpaks()
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        page.set_margin_top(18)
        page.set_margin_bottom(16)
        page.set_margin_start(28)
        page.set_margin_end(28)

        top = Gtk.Box(spacing=12)
        back = Gtk.Button()
        back.get_style_context().add_class("ghost")
        back.add(Gtk.Image.new_from_icon_name("go-previous-symbolic", Gtk.IconSize.BUTTON))
        back.connect("clicked", lambda *_: self.close_extras())
        top.pack_start(back, False, False, 0)
        icon = icon_image(["applications-games", "package-x-generic"], 28)
        top.pack_start(icon, False, False, 0)
        title = Gtk.Label(label=self.tr["extras_title"], xalign=0)
        title.get_style_context().add_class("doc-title")
        top.pack_start(title, True, True, 0)
        page.pack_start(top, False, False, 0)

        intro = Gtk.Label(label=self.tr["extras_intro"], xalign=0)
        intro.set_line_wrap(True)
        intro.set_max_width_chars(110)
        intro.get_style_context().add_class("picker-intro")
        low = self.room[1] < 700
        if low:
            title.set_tooltip_text(self.tr["extras_intro"])
        else:
            page.pack_start(intro, False, False, 0)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_min_content_height(max(180, min(300, self.room[1] // 2 - (77 if low else 107))))
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_margin_end(8)
        tiles = []
        apps_by_id = {}
        for group in load_extras():
            head = Gtk.Label(label=self.tr.get("cat_" + group["category"], group["category"]), xalign=0)
            head.get_style_context().add_class("picker-cat")
            head.set_margin_top(10)
            box.pack_start(head, False, False, 0)
            flow = Gtk.FlowBox()
            flow.set_selection_mode(Gtk.SelectionMode.NONE)
            flow.set_homogeneous(True)
            flow.set_min_children_per_line(4)
            flow.set_max_children_per_line(7)
            flow.set_column_spacing(10)
            flow.set_row_spacing(10)
            for app in group["apps"]:
                apps_by_id[app["id"]] = app
                if "script" in app:
                    done = os.path.exists(os.path.expanduser(app.get("check", "")))
                else:
                    done = app["id"] in installed
                tile = self.extras_tile(app, done)
                flow.add(tile)
                tiles.append((tile, app["id"]))
            box.pack_start(flow, False, False, 0)
        scrolled.add(box)
        page.pack_start(scrolled, True, True, 0)

        bar = Gtk.Box(spacing=10)
        bar.get_style_context().add_class("extras-bar")
        count = Gtk.Label(label=self.tr["extras_count"].format(n=0))
        count.get_style_context().add_class("picker-count")
        bar.pack_start(count, False, False, 0)
        install = Gtk.Button(label=self.tr["extras_install"])
        install.get_style_context().add_class("primary")
        install.set_sensitive(False)
        bar.pack_end(install, False, False, 0)
        cancel = Gtk.Button(label=self.tr["cancel"])
        cancel.get_style_context().add_class("ghost")
        cancel.connect("clicked", lambda *_: self.close_extras())
        bar.pack_end(cancel, False, False, 0)
        page.pack_start(bar, False, False, 0)

        def selected():
            return [app_id for tile, app_id in tiles if tile.get_active() and tile.get_sensitive()]

        def update(*_):
            chosen = selected()
            count.set_text(self.tr["extras_count"].format(n=len(chosen)))
            install.set_sensitive(bool(chosen))

        def do_install(*_):
            chosen = selected()
            self.close_extras()
            if not chosen:
                return
            free = shutil.disk_usage("/var").free
            if free < 3 * 1024 ** 3:
                dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                                           message_type=Gtk.MessageType.WARNING,
                                           buttons=Gtk.ButtonsType.NONE,
                                           text=self.tr["low_space"].format(free="%.1f GB" % (free / 1024 ** 3)))
                dialog.add_button(self.tr["cancel"], Gtk.ResponseType.CANCEL)
                dialog.add_button(self.tr["try_anyway"], Gtk.ResponseType.OK)
                answer = dialog.run()
                dialog.destroy()
                if answer != Gtk.ResponseType.OK:
                    return
            steps = []
            flat = [a for a in chosen if "script" not in apps_by_id[a]]
            if flat:
                steps.append(shlex.join(["flatpak", "install", "-y", "--system", "flathub"] + flat))
            for a in chosen:
                app = apps_by_id[a]
                if "script" in app:
                    cmd = ["sh", os.path.join(EXTRAS_SCRIPTS, app["script"])]
                    steps.append(shlex.join((["sudo"] if app.get("root") else []) + cmd))
            self.run_in_terminal(["sh", "-c", " && ".join(steps)])

        for tile, _ in tiles:
            tile.connect("toggled", update)
        install.connect("clicked", do_install)

        old_page = self.pages.get_child_by_name("extras")
        if old_page is not None:
            self.pages.remove(old_page)
        self.pages.add_named(page, "extras")
        page.show_all()
        self.pages.set_visible_child_name("extras")

    def close_extras(self):
        self.pages.set_visible_child_name("home")
        GLib.timeout_add(300, self.drop_extras)

    def drop_extras(self):
        page = self.pages.get_child_by_name("extras")
        if page is not None and self.pages.get_visible_child() is not page:
            self.pages.remove(page)
        return False

    def run_in_terminal(self, args):
        if not orka.run_in_terminal(None, args, self.tr):
            dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                                       message_type=Gtk.MessageType.ERROR,
                                       buttons=Gtk.ButtonsType.OK,
                                       text=self.tr["no_terminal"])
            dialog.run()
            dialog.destroy()

    def on_lang_changed(self, combo):
        lang = combo.get_active_id()
        if lang and lang != self.lang:
            self.lang = lang
            self.tr = TRANSLATIONS[lang]
            try:
                os.makedirs(os.path.dirname(LANG_FILE), exist_ok=True)
                with open(LANG_FILE, "w") as f:
                    f.write(lang + "\n")
            except OSError:
                pass
            self.set_title(self.tr["title"])
            GLib.idle_add(self.build_ui)

    def on_dark_toggled(self, switch, _param):
        dark = switch.get_active()
        if dark == is_dark_mode():
            return
        if orka.apply_dark_mode(dark):
            self.set_light(not dark)

    def on_autostart_toggled(self, switch, _param):
        if switch.get_active():
            os.makedirs(os.path.dirname(AUTOSTART_FILE), exist_ok=True)
            with open(AUTOSTART_FILE, "w") as f:
                f.write("[Desktop Entry]\nType=Application\nName=OrkaLinux Hello\n"
                        "Exec=/usr/share/orkalinux-hello/orkalinux-hello.py\nIcon=orka-hello\n"
                        "X-KDE-autostart-after=panel\n")
        elif os.path.exists(AUTOSTART_FILE):
            os.remove(AUTOSTART_FILE)


if __name__ == "__main__":
    if "--check" in sys.argv and not check_in_background():
        sys.exit(0)
    win = OrkaLinuxHello()
    win.connect("destroy", Gtk.main_quit)
    Gtk.main()
