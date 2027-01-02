#!/usr/bin/env python3
import functools
import glob
import os
import subprocess
import re
import shutil
import sys
import threading
import time

sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka
from orka import Gtk, GLib, Gdk

NVIDIA_SCRIPT = "/usr/sbin/orkalinux-nvidia-install"
DISK_KEY_SCRIPT = "/usr/sbin/orkalinux-disk-key"

TEXTS = {
    "en": {
        "dk": "Your disk key needs a fix",
        "dk_d": "The key to your encrypted disk is saved in a place that is not encrypted. Have your disk password from the installation ready, it takes about a minute.",
        "dk_btn": "Fix it",
        "pw": "Power mode",
        "pw_d": "How fast and how loud the computer works. Orka Game Booster changes it by itself for games.",
        "pw_s": "Power saver",
        "pw_b": "Balanced",
        "pw_p": "Performance",
        "pw_held": "Performance is on right now, because a game or another program asked for it.",
        "sec_ou": "Automatic OrkaLinux fixes",
        "sec_ou_d": "Fixes for OrkaLinux itself install in the background too. When it's off, you get them with \"Update now\".",
        "logs": "Collect logs",
        "logs_q": "Collect logs for a bug report?",
        "logs_q2": "One file will be saved in your home folder. It has the system logs, the list of packages and your hardware. It can also contain your user name, computer name and Wi-Fi names, so send it only to someone you trust.",
        "logs_go": "Collect",
        "logs_ok": "Logs are ready",
        "logs_ok2": "{path}\n\nSend this file to me on Discord and write what happened.",
        "logs_bad": "The logs were not saved.",
        "c_old": "Old system from before the reinstall",
        "rec": "OrkaLinux Recovery", "rec_d": "A separate repair mode, like on Windows: restore points, repairing startup and software, freeing up space. It also starts from the boot menu when the desktop won't.", "rec_btn": "Restart into Recovery", "rec_q": "Restart into OrkaLinux Recovery?", "rec_q2": "Save your work first - the computer restarts right away.", "rec_go": "Restart",
        "rec_pw": "OrkaLinux Recovery asks for your password before it opens a terminal, changes a password or resets the computer. Here you choose what works without it.",
        "rec_t": "Terminal without a password",
        "rec_t_d": "It runs as administrator, so anyone at this computer could get to your files.",
        "rec_c": "Password change without the old password",
        "rec_c_d": "Handy when you forget it, but then anyone at this computer can set a new one.",
        "rec_r": "Reset the computer without a password",
        "rec_r_d": "A reset deletes all accounts and files.",
        "p_settings": "Settings",
        "p_settings_sub": "Everything you usually set up, one click away. Each tile opens the right page of System Settings.",
        "upd_title": "Update everything",
        "upd_text": "System packages and Flatpak apps in one go. The terminal will ask for your password.",
        "upd_btn": "Update now", "upd_check": "Check for updates",
        "upd_when": "Checked {when}.", "upd_fail": "Couldn't check. Are you connected to the internet?",
        "rs": "Restart the computer",
        "rs_d": "Updates are installed, but some of them start working only after a restart.",
        "rs_btn": "Restart",
        "sec": "Security", "sec_fw": "Firewall", "sec_fw_d": "Blocks connections coming in from outside. Apps and KDE Connect keep working.", "sec_au": "Automatic security updates", "sec_au_d": "Debian security fixes install by themselves in the background, once a day.",
        "upd_none": "Everything is up to date.", "upd_some": "Updates waiting: {n}", "k_now": "running now",
        "all_settings": "All settings",
        "g_conn": "Connections",
        "g_hw": "Devices",
        "g_sys": "System",
        "k_net": "Wi-Fi and network",
        "k_bt": "Bluetooth",
        "k_disp": "Displays",
        "k_sound": "Sound",
        "k_print": "Printers",
        "k_kbd": "Keyboard",
        "k_mouse": "Mouse",
        "k_touch": "Touchpad",
        "k_power": "Power and battery",
        "k_users": "Users",
        "k_lang": "Language and region",
        "k_clock": "Date and time",
        "k_apps": "Default apps",
        "k_auto": "Autostart",
        "k_notif": "Notifications",
        "k_fonts": "Fonts",
        "k_monitor": "System monitor",
        "k_disks": "Disks and partitions",
        "k_fw": "Firewall",
        "k_about": "About this system",
        "title": "OrkaLinux Center", "subtitle": "Your computer, drivers and system in one place",
        "p_info": "This computer", "p_drivers": "Drivers", "p_kernel": "Linux kernel", "p_clean": "Cleanup",
        "p_drivers_sub": "OrkaLinux uses open drivers built into Linux. Only NVIDIA cards need an extra driver for full speed.",
        "p_kernel_sub": "The kernel is the heart of the system. OrkaLinux uses a newer one from Debian backports, for newer hardware.",
        "p_clean_sub": "Free up space by removing things the system no longer needs. Your own files are not touched.",
        "system": "System", "model": "Computer", "cpu": "Processor", "gpu": "Graphics", "ram": "Memory",
        "disk": "Disk", "kernel": "Kernel", "desktop": "Desktop", "uptime": "Running for",
        "used_of": "{used} used of {total}", "copy": "Copy info", "copied": "Copied!",
        "driver_in_use": "Driver in use: {driver}", "no_driver": "no driver loaded",
        "nv_title": "NVIDIA driver", "nv_ok": "The NVIDIA driver is installed and working.",
        "nv_installed_reboot": "The NVIDIA driver is installed. Restart the computer to start using it.",
        "nv_missing": "Your NVIDIA card runs on the basic open driver. Install the NVIDIA driver for games and full performance. It takes a few minutes and a restart.",
        "nv_install": "Install NVIDIA driver",
        "nv_old": "NVIDIA no longer makes drivers for this card. It works with the built-in driver, nothing to install.",
        "nv_broken": "The NVIDIA driver is installed, but it is not running. For now the computer uses the built-in driver. Repairing it takes a few minutes.",
        "nv_removed": "The NVIDIA driver has been removed. Restart the computer to finish.",
        "nv_repair": "Repair the driver", "nv_remove": "Remove the driver", "nv_remove_q": "Remove the NVIDIA driver?",
        "nv_remove_q2": "After a restart the computer goes back to the built-in driver. You can install NVIDIA again at any time.",
        "no_nvidia": "No NVIDIA card here. Your graphics already work with the built-in driver, nothing to install.",
        "k_running": "Running now", "k_installed": "Installed kernels", "k_update": "Update the kernel",
        "k_update_avail": "Update available: {ver}", "k_up_to_date": "The kernel is up to date.",
        "k_clean": "Remove old kernels", "k_checking": "Checking...",
        "k_clean_q": "Remove old kernels?", "k_clean_q2": "This will be removed: {list}. The kernel that is running and the newest one stay.", "k_clean_go": "Remove",
        "c_apt": "Downloaded update packages", "c_auto": "Packages nothing needs anymore",
        "c_logs": "Old system logs (older than 2 weeks)", "c_flatpak": "Unused Flatpak runtimes",
        "c_thumbs": "Picture thumbnails", "c_trash": "Trash",
        "c_count": "{n} package|{n} packages|{n} packages", "c_clean": "Clean selected", "c_refresh": "Refresh",
        "c_nothing": "All clean - there is nothing to tidy up right now.",
        "c_done": "Cleaned up {size}.", "c_admin": "The rest needs your password, look at the terminal window.",
        "c_q": "Clean the selected items?", "c_q2": "This can't be undone.", "c_q3": "Everything in the Trash will be gone for good, on all disks.",
        "clean": "Clean",
        "days": "{n} d", "hours": "{h} h", "minutes": "{m} min",
    },
    "pl": {
        "dk": "Klucz do dysku wymaga naprawy",
        "dk_d": "Klucz do twojego zaszyfrowanego dysku leży w miejscu, które zaszyfrowane nie jest. Przygotuj hasło do dysku z instalacji, to potrwa około minuty.",
        "dk_btn": "Napraw",
        "pw": "Tryb zasilania",
        "pw_d": "Jak szybko i jak głośno działa komputer. Orka Game Booster sam zmienia go na czas gry.",
        "pw_s": "Oszczędny",
        "pw_b": "Zrównoważony",
        "pw_p": "Wydajny",
        "pw_held": "Teraz działa tryb wydajny, bo poprosiła o to gra albo inny program.",
        "sec_ou": "Automatyczne poprawki OrkaLinux",
        "sec_ou_d": "Poprawki samego OrkaLinux też instalują się w tle. Po wyłączeniu dostaniesz je przez „Aktualizuj teraz”.",
        "logs": "Zbierz logi",
        "logs_q": "Zebrać logi do zgłoszenia błędu?",
        "logs_q2": "W twoim katalogu domowym powstanie jeden plik. Są w nim logi systemu, lista paczek i sprzęt. Może też zawierać nazwę użytkownika, nazwę komputera i nazwy sieci Wi-Fi, więc wysyłaj go tylko komuś zaufanemu.",
        "logs_go": "Zbierz",
        "logs_ok": "Logi gotowe",
        "logs_ok2": "{path}\n\nWyślij mi ten plik na Discordzie i napisz, co się stało.",
        "logs_bad": "Logi się nie zapisały.",
        "c_old": "Stary system sprzed ponownej instalacji",
        "rec": "OrkaLinux Recovery", "rec_d": "Osobny tryb naprawy, jak w Windowsie: punkty przywracania, naprawa uruchamiania i programów, zwalnianie miejsca. Odpalisz go też z menu startowego, kiedy pulpit nie chce wstać.", "rec_btn": "Uruchom ponownie do Recovery", "rec_q": "Uruchomić ponownie do OrkaLinux Recovery?", "rec_q2": "Zapisz najpierw swoją pracę – komputer zrestartuje się od razu.", "rec_go": "Uruchom ponownie",
        "rec_pw": "OrkaLinux Recovery pyta o hasło, zanim otworzy terminal, zmieni hasło albo zresetuje komputer. Tu wybierasz, co ma działać bez niego.",
        "rec_t": "Terminal bez hasła",
        "rec_t_d": "Działa jako administrator, więc każdy przy tym komputerze dostałby się do twoich plików.",
        "rec_c": "Zmiana hasła bez podawania starego",
        "rec_c_d": "Przydaje się, gdy je zapomnisz, ale wtedy nowe ustawi każdy, kto siedzi przy tym komputerze.",
        "rec_r": "Reset komputera bez hasła",
        "rec_r_d": "Reset kasuje wszystkie konta i pliki.",
        "p_settings": "Ustawienia",
        "p_settings_sub": "Wszystko, co zwykle się ustawia, pod jednym kliknięciem. Każdy kafelek otwiera właściwą stronę Ustawień systemu.",
        "upd_title": "Zaktualizuj wszystko",
        "upd_text": "Paczki systemu i programy z Flatpaka za jednym razem. Terminal zapyta o hasło.",
        "upd_btn": "Aktualizuj teraz", "upd_check": "Sprawdź aktualizacje",
        "upd_when": "Sprawdzono {when}.", "upd_fail": "Nie udało się sprawdzić. Masz połączenie z internetem?",
        "rs": "Uruchom komputer ponownie",
        "rs_d": "Aktualizacje są wgrane, ale część z nich zadziała dopiero po restarcie.",
        "rs_btn": "Uruchom ponownie",
        "sec": "Bezpieczeństwo", "sec_fw": "Zapora sieciowa", "sec_fw_d": "Blokuje połączenia przychodzące z zewnątrz. Programy i KDE Connect działają dalej.", "sec_au": "Automatyczne aktualizacje bezpieczeństwa", "sec_au_d": "Poprawki bezpieczeństwa Debiana instalują się same w tle, raz dziennie.",
        "upd_none": "Wszystko jest aktualne.", "upd_some": "Aktualizacje do pobrania: {n}", "k_now": "działa teraz",
        "all_settings": "Wszystkie ustawienia",
        "g_conn": "Połączenia",
        "g_hw": "Urządzenia",
        "g_sys": "System",
        "k_net": "Wi-Fi i sieć",
        "k_bt": "Bluetooth",
        "k_disp": "Ekrany",
        "k_sound": "Dźwięk",
        "k_print": "Drukarki",
        "k_kbd": "Klawiatura",
        "k_mouse": "Mysz",
        "k_touch": "Touchpad",
        "k_power": "Zasilanie i bateria",
        "k_users": "Użytkownicy",
        "k_lang": "Język i region",
        "k_clock": "Data i godzina",
        "k_apps": "Domyślne programy",
        "k_auto": "Autostart",
        "k_notif": "Powiadomienia",
        "k_fonts": "Czcionki",
        "k_monitor": "Monitor systemu",
        "k_disks": "Dyski i partycje",
        "k_fw": "Zapora sieciowa",
        "k_about": "O systemie",
        "title": "Centrum OrkaLinux", "subtitle": "Komputer, sterowniki i system w jednym miejscu",
        "p_info": "Ten komputer", "p_drivers": "Sterowniki", "p_kernel": "Jądro Linuksa", "p_clean": "Sprzątanie",
        "p_drivers_sub": "OrkaLinux używa otwartych sterowników wbudowanych w Linuksa. Tylko karty NVIDIA potrzebują dodatkowego sterownika do pełnej mocy.",
        "p_kernel_sub": "Jądro to serce systemu. OrkaLinux ma nowsze, z Debian backports, żeby lepiej działał nowy sprzęt.",
        "p_clean_sub": "Zwolnij miejsce, usuwając rzeczy, których system już nie potrzebuje. Twoich plików to nie rusza.",
        "system": "System", "model": "Komputer", "cpu": "Procesor", "gpu": "Grafika", "ram": "Pamięć",
        "disk": "Dysk", "kernel": "Jądro", "desktop": "Pulpit", "uptime": "Działa od",
        "used_of": "zajęte {used} z {total}", "copy": "Kopiuj informacje", "copied": "Skopiowane!",
        "driver_in_use": "Używany sterownik: {driver}", "no_driver": "brak sterownika",
        "nv_title": "Sterownik NVIDIA", "nv_ok": "Sterownik NVIDIA jest zainstalowany i działa.",
        "nv_installed_reboot": "Sterownik NVIDIA jest zainstalowany. Uruchom komputer ponownie, żeby zaczął działać.",
        "nv_missing": "Twoja karta NVIDIA działa na podstawowym, otwartym sterowniku. Zainstaluj sterownik NVIDIA do gier i pełnej wydajności. Potrwa to kilka minut i trzeba będzie uruchomić komputer ponownie.",
        "nv_install": "Zainstaluj sterownik NVIDIA",
        "nv_old": "NVIDIA nie robi już sterowników do tej karty. Działa na wbudowanym sterowniku, nic nie trzeba instalować.",
        "nv_broken": "Sterownik NVIDIA jest zainstalowany, ale nie działa. Na razie komputer używa wbudowanego sterownika. Naprawa potrwa kilka minut.",
        "nv_removed": "Sterownik NVIDIA został usunięty. Uruchom komputer ponownie, żeby dokończyć.",
        "nv_repair": "Napraw sterownik", "nv_remove": "Usuń sterownik", "nv_remove_q": "Usunąć sterownik NVIDIA?",
        "nv_remove_q2": "Po restarcie komputer wróci do wbudowanego sterownika. NVIDIA zainstalujesz znowu w każdej chwili.",
        "no_nvidia": "Nie masz karty NVIDIA. Grafika działa już na wbudowanym sterowniku, nic nie trzeba instalować.",
        "k_running": "Działa teraz", "k_installed": "Zainstalowane jądra", "k_update": "Zaktualizuj jądro",
        "k_update_avail": "Jest aktualizacja: {ver}", "k_up_to_date": "Jądro jest aktualne.",
        "k_clean": "Usuń stare jądra", "k_checking": "Sprawdzam...",
        "k_clean_q": "Usunąć stare jądra?", "k_clean_q2": "Do usunięcia: {list}. Jądro, które teraz działa, i najnowsze zostają.", "k_clean_go": "Usuń",
        "c_apt": "Pobrane paczki z aktualizacji", "c_auto": "Paczki, których nic już nie potrzebuje",
        "c_logs": "Stare logi systemu (starsze niż 2 tygodnie)", "c_flatpak": "Nieużywane biblioteki Flatpak",
        "c_thumbs": "Miniatury zdjęć", "c_trash": "Kosz",
        "c_count": "{n} paczka|{n} paczki|{n} paczek", "c_clean": "Wyczyść zaznaczone", "c_refresh": "Odśwież",
        "c_nothing": "Wszystko czyste – nie ma teraz czego sprzątać.",
        "c_done": "Wyczyszczono {size}.", "c_admin": "Reszta wymaga hasła, zajrzyj do okna terminala.",
        "c_q": "Wyczyścić zaznaczone rzeczy?", "c_q2": "Tego nie da się cofnąć.", "c_q3": "Wszystko z kosza zniknie na dobre, na wszystkich dyskach.",
        "clean": "Wyczyść",
        "days": "{n} dzień|{n} dni|{n} dni", "hours": "{h} godz.", "minutes": "{m} min",
    },
    "de": {
        "dk": "Dein Laufwerksschlüssel braucht eine Reparatur",
        "dk_d": "Der Schlüssel zu deinem verschlüsselten Laufwerk liegt an einem Ort, der nicht verschlüsselt ist. Halte das Laufwerkspasswort von der Installation bereit, es dauert etwa eine Minute.",
        "dk_btn": "Reparieren",
        "pw": "Energiemodus",
        "pw_d": "Wie schnell und wie laut der Computer arbeitet. Orka Game Booster stellt ihn für Spiele selbst um.",
        "pw_s": "Energiesparen",
        "pw_b": "Ausgewogen",
        "pw_p": "Leistung",
        "pw_held": "Gerade läuft der Leistungsmodus, weil ein Spiel oder ein anderes Programm ihn angefordert hat.",
        "sec_ou": "Automatische OrkaLinux-Korrekturen",
        "sec_ou_d": "Auch Korrekturen für OrkaLinux selbst werden im Hintergrund installiert. Ausgeschaltet bekommst du sie über „Jetzt aktualisieren“.",
        "logs": "Logs sammeln",
        "logs_q": "Logs für eine Fehlermeldung sammeln?",
        "logs_q2": "In deinem Home-Ordner entsteht eine Datei mit Systemlogs, Paketliste und Hardware. Sie kann auch Benutzername, Computername und WLAN-Namen enthalten, also schick sie nur jemandem, dem du vertraust.",
        "logs_go": "Sammeln",
        "logs_ok": "Logs sind fertig",
        "logs_ok2": "{path}\n\nSchick mir die Datei auf Discord und schreib, was passiert ist.",
        "logs_bad": "Die Logs wurden nicht gespeichert.",
        "c_old": "Altes System von vor der Neuinstallation",
        "rec": "OrkaLinux Recovery", "rec_d": "Ein eigener Reparaturmodus wie unter Windows: Wiederherstellungspunkte, Start und Software reparieren, Speicher freigeben. Er startet auch aus dem Bootmenü, wenn der Desktop nicht hochfährt.", "rec_btn": "Neu starten in Recovery", "rec_q": "In OrkaLinux Recovery neu starten?", "rec_q2": "Speichere vorher deine Arbeit - der Computer startet sofort neu.", "rec_go": "Neu starten",
        "rec_pw": "OrkaLinux Recovery fragt nach dem Passwort, bevor es ein Terminal öffnet, ein Passwort ändert oder den Computer zurücksetzt. Hier wählst du, was ohne Passwort geht.",
        "rec_t": "Terminal ohne Passwort",
        "rec_t_d": "Es läuft mit Administratorrechten, also käme jeder an diesem Computer an deine Dateien.",
        "rec_c": "Passwort ändern ohne das alte",
        "rec_c_d": "Praktisch, wenn du es vergisst, aber dann kann jeder an diesem Computer ein neues festlegen.",
        "rec_r": "Computer ohne Passwort zurücksetzen",
        "rec_r_d": "Das Zurücksetzen löscht alle Konten und Dateien.",
        "p_settings": "Einstellungen",
        "p_settings_sub": "Alles, was man oft einstellt, mit einem Klick. Jede Kachel öffnet die passende Seite der Systemeinstellungen.",
        "upd_title": "Alles aktualisieren",
        "upd_text": "Systempakete und Flatpak-Apps auf einmal. Das Terminal fragt nach deinem Passwort.",
        "upd_btn": "Jetzt aktualisieren", "upd_check": "Nach Updates suchen",
        "upd_when": "Geprüft {when}.", "upd_fail": "Die Suche hat nicht geklappt. Bist du mit dem Internet verbunden?",
        "rs": "Starte den Computer neu",
        "rs_d": "Die Updates sind installiert, aber manche wirken erst nach einem Neustart.",
        "rs_btn": "Neu starten",
        "sec": "Sicherheit", "sec_fw": "Firewall", "sec_fw_d": "Blockiert eingehende Verbindungen von außen. Programme und KDE Connect laufen weiter.", "sec_au": "Automatische Sicherheitsupdates", "sec_au_d": "Debian-Sicherheitskorrekturen werden einmal am Tag im Hintergrund installiert.",
        "upd_none": "Alles ist aktuell.", "upd_some": "Updates verfügbar: {n}", "k_now": "läuft gerade",
        "all_settings": "Alle Einstellungen",
        "g_conn": "Verbindungen",
        "g_hw": "Geräte",
        "g_sys": "System",
        "k_net": "WLAN und Netzwerk",
        "k_bt": "Bluetooth",
        "k_disp": "Bildschirme",
        "k_sound": "Ton",
        "k_print": "Drucker",
        "k_kbd": "Tastatur",
        "k_mouse": "Maus",
        "k_touch": "Touchpad",
        "k_power": "Energie und Akku",
        "k_users": "Benutzer",
        "k_lang": "Sprache und Region",
        "k_clock": "Datum und Uhrzeit",
        "k_apps": "Standardprogramme",
        "k_auto": "Autostart",
        "k_notif": "Benachrichtigungen",
        "k_fonts": "Schriftarten",
        "k_monitor": "Systemmonitor",
        "k_disks": "Festplatten",
        "k_fw": "Firewall",
        "k_about": "Über dieses System",
        "title": "OrkaLinux Zentrum", "subtitle": "Computer, Treiber und System an einem Ort",
        "p_info": "Dieser Computer", "p_drivers": "Treiber", "p_kernel": "Linux-Kernel", "p_clean": "Aufräumen",
        "p_drivers_sub": "OrkaLinux nutzt offene Treiber, die in Linux eingebaut sind. Nur NVIDIA-Karten brauchen einen Zusatztreiber für volle Leistung.",
        "p_kernel_sub": "Der Kernel ist das Herz des Systems. OrkaLinux nutzt einen neueren aus Debian Backports, für neue Hardware.",
        "p_clean_sub": "Schaffe Platz, indem du Unnötiges entfernst. Deine eigenen Dateien bleiben unberührt.",
        "system": "System", "model": "Computer", "cpu": "Prozessor", "gpu": "Grafik", "ram": "Arbeitsspeicher",
        "disk": "Festplatte", "kernel": "Kernel", "desktop": "Desktop", "uptime": "Läuft seit",
        "used_of": "{used} von {total} belegt", "copy": "Infos kopieren", "copied": "Kopiert!",
        "driver_in_use": "Treiber: {driver}", "no_driver": "kein Treiber geladen",
        "nv_title": "NVIDIA-Treiber", "nv_ok": "Der NVIDIA-Treiber ist installiert und läuft.",
        "nv_installed_reboot": "Der NVIDIA-Treiber ist installiert. Starte den Computer neu, um ihn zu nutzen.",
        "nv_missing": "Deine NVIDIA-Karte läuft mit dem einfachen offenen Treiber. Installiere den NVIDIA-Treiber für Spiele und volle Leistung. Das dauert ein paar Minuten und braucht einen Neustart.",
        "nv_install": "NVIDIA-Treiber installieren",
        "nv_old": "NVIDIA macht für diese Karte keine Treiber mehr. Sie läuft mit dem eingebauten Treiber, mehr braucht es nicht.",
        "nv_broken": "Der NVIDIA-Treiber ist installiert, läuft aber nicht. Vorerst nutzt der Computer den eingebauten Treiber. Die Reparatur dauert ein paar Minuten.",
        "nv_removed": "Der NVIDIA-Treiber wurde entfernt. Starte den Computer neu, um es abzuschließen.",
        "nv_repair": "Treiber reparieren", "nv_remove": "Treiber entfernen", "nv_remove_q": "NVIDIA-Treiber entfernen?",
        "nv_remove_q2": "Nach dem Neustart nutzt der Computer wieder den eingebauten Treiber. Du kannst NVIDIA jederzeit wieder installieren.",
        "no_nvidia": "Keine NVIDIA-Karte vorhanden. Die Grafik läuft schon mit dem eingebauten Treiber.",
        "k_running": "Läuft gerade", "k_installed": "Installierte Kernel", "k_update": "Kernel aktualisieren",
        "k_update_avail": "Update verfügbar: {ver}", "k_up_to_date": "Der Kernel ist aktuell.",
        "k_clean": "Alte Kernel entfernen", "k_checking": "Wird geprüft...",
        "k_clean_q": "Alte Kernel entfernen?", "k_clean_q2": "Entfernt wird: {list}. Der laufende und der neueste Kernel bleiben.", "k_clean_go": "Entfernen",
        "c_apt": "Heruntergeladene Update-Pakete", "c_auto": "Pakete, die niemand mehr braucht",
        "c_logs": "Alte Systemprotokolle (älter als 2 Wochen)", "c_flatpak": "Ungenutzte Flatpak-Laufzeiten",
        "c_thumbs": "Vorschaubilder", "c_trash": "Papierkorb",
        "c_count": "{n} Paket|{n} Pakete|{n} Pakete", "c_clean": "Auswahl aufräumen", "c_refresh": "Aktualisieren",
        "c_nothing": "Alles sauber - gerade gibt es nichts aufzuräumen.",
        "c_done": "{size} aufgeräumt.", "c_admin": "Für den Rest wird dein Passwort gebraucht, schau ins Terminalfenster.",
        "c_q": "Ausgewähltes aufräumen?", "c_q2": "Das lässt sich nicht rückgängig machen.", "c_q3": "Alles im Papierkorb ist dann endgültig weg, auf allen Laufwerken.",
        "clean": "Aufräumen",
        "days": "{n} T.", "hours": "{h} Std.", "minutes": "{m} Min.",
    },
    "fr": {
        "dk": "La clé de ton disque a besoin d'une réparation",
        "dk_d": "La clé de ton disque chiffré est enregistrée à un endroit qui n'est pas chiffré. Prépare le mot de passe du disque choisi à l'installation, cela prend environ une minute.",
        "dk_btn": "Réparer",
        "pw": "Mode d'énergie",
        "pw_d": "La vitesse et le bruit de l'ordinateur. Orka Game Booster le change tout seul pour les jeux.",
        "pw_s": "Économie",
        "pw_b": "Équilibré",
        "pw_p": "Performance",
        "pw_held": "Le mode performance est actif, car un jeu ou un autre programme l'a demandé.",
        "sec_ou": "Corrections OrkaLinux automatiques",
        "sec_ou_d": "Les corrections d'OrkaLinux s'installent aussi en arrière-plan. Si c'est désactivé, tu les reçois avec « Mettre à jour ».",
        "logs": "Collecter les logs",
        "logs_q": "Collecter les logs pour signaler un bug ?",
        "logs_q2": "Un fichier sera créé dans ton dossier personnel, avec les logs système, la liste des paquets et le matériel. Il peut aussi contenir ton nom d'utilisateur, le nom de l'ordinateur et des réseaux Wi-Fi : envoie-le seulement à quelqu'un de confiance.",
        "logs_go": "Collecter",
        "logs_ok": "Les logs sont prêts",
        "logs_ok2": "{path}\n\nEnvoie-moi ce fichier sur Discord et écris ce qui s'est passé.",
        "logs_bad": "Les logs n'ont pas été enregistrés.",
        "c_old": "Ancien système d'avant la réinstallation",
        "rec": "OrkaLinux Recovery", "rec_d": "Un mode de réparation à part, comme sous Windows : points de restauration, réparation du démarrage et des logiciels, libération d'espace. Il se lance aussi depuis le menu de démarrage quand le bureau ne démarre pas.", "rec_btn": "Redémarrer dans Recovery", "rec_q": "Redémarrer dans OrkaLinux Recovery ?", "rec_q2": "Enregistre ton travail avant - l'ordinateur redémarre tout de suite.", "rec_go": "Redémarrer",
        "rec_pw": "OrkaLinux Recovery demande ton mot de passe avant d'ouvrir un terminal, de changer un mot de passe ou de réinitialiser l'ordinateur. Choisis ici ce qui marche sans lui.",
        "rec_t": "Terminal sans mot de passe",
        "rec_t_d": "Il tourne en administrateur, donc n'importe qui devant cet ordinateur aurait accès à tes fichiers.",
        "rec_c": "Changer un mot de passe sans l'ancien",
        "rec_c_d": "Pratique si tu l'oublies, mais n'importe qui devant cet ordinateur pourra alors en choisir un nouveau.",
        "rec_r": "Réinitialiser l'ordinateur sans mot de passe",
        "rec_r_d": "La réinitialisation supprime tous les comptes et fichiers.",
        "p_settings": "Réglages",
        "p_settings_sub": "Tout ce qu'on règle souvent, en un clic. Chaque tuile ouvre la bonne page de la Configuration du système.",
        "upd_title": "Tout mettre à jour",
        "upd_text": "Paquets du système et applis Flatpak d'un coup. Le terminal demandera ton mot de passe.",
        "upd_btn": "Mettre à jour", "upd_check": "Rechercher",
        "upd_when": "Vérifié {when}.", "upd_fail": "La recherche n'a pas marché. Es-tu connecté à internet ?",
        "rs": "Redémarre l'ordinateur",
        "rs_d": "Les mises à jour sont installées, mais certaines ne marchent qu'après un redémarrage.",
        "rs_btn": "Redémarrer",
        "sec": "Sécurité", "sec_fw": "Pare-feu", "sec_fw_d": "Bloque les connexions entrantes. Les applis et KDE Connect continuent de marcher.", "sec_au": "Mises à jour de sécurité automatiques", "sec_au_d": "Les correctifs de sécurité Debian s'installent seuls en arrière-plan, une fois par jour.",
        "upd_none": "Tout est à jour.", "upd_some": "Mises à jour disponibles : {n}", "k_now": "en cours",
        "all_settings": "Tous les réglages",
        "g_conn": "Connexions",
        "g_hw": "Périphériques",
        "g_sys": "Système",
        "k_net": "Wi-Fi et réseau",
        "k_bt": "Bluetooth",
        "k_disp": "Écrans",
        "k_sound": "Son",
        "k_print": "Imprimantes",
        "k_kbd": "Clavier",
        "k_mouse": "Souris",
        "k_touch": "Pavé tactile",
        "k_power": "Énergie et batterie",
        "k_users": "Utilisateurs",
        "k_lang": "Langue et région",
        "k_clock": "Date et heure",
        "k_apps": "Applis par défaut",
        "k_auto": "Démarrage auto",
        "k_notif": "Notifications",
        "k_fonts": "Polices",
        "k_monitor": "Moniteur système",
        "k_disks": "Disques",
        "k_fw": "Pare-feu",
        "k_about": "À propos du système",
        "title": "Centre OrkaLinux", "subtitle": "Ton ordinateur, les pilotes et le système au même endroit",
        "p_info": "Cet ordinateur", "p_drivers": "Pilotes", "p_kernel": "Noyau Linux", "p_clean": "Nettoyage",
        "p_drivers_sub": "OrkaLinux utilise les pilotes libres intégrés à Linux. Seules les cartes NVIDIA ont besoin d'un pilote en plus.",
        "p_kernel_sub": "Le noyau est le cœur du système. OrkaLinux en utilise un plus récent (Debian backports) pour le matériel récent.",
        "p_clean_sub": "Libère de la place en supprimant ce dont le système n'a plus besoin. Tes fichiers ne sont pas touchés.",
        "system": "Système", "model": "Ordinateur", "cpu": "Processeur", "gpu": "Graphique", "ram": "Mémoire",
        "disk": "Disque", "kernel": "Noyau", "desktop": "Bureau", "uptime": "Allumé depuis",
        "used_of": "{used} utilisés sur {total}", "copy": "Copier les infos", "copied": "Copié !",
        "driver_in_use": "Pilote utilisé : {driver}", "no_driver": "aucun pilote chargé",
        "nv_title": "Pilote NVIDIA", "nv_ok": "Le pilote NVIDIA est installé et fonctionne.",
        "nv_installed_reboot": "Le pilote NVIDIA est installé. Redémarre l'ordinateur pour l'utiliser.",
        "nv_missing": "Ta carte NVIDIA utilise le pilote libre de base. Installe le pilote NVIDIA pour les jeux et toutes les performances. Cela prend quelques minutes et un redémarrage.",
        "nv_install": "Installer le pilote NVIDIA",
        "nv_old": "NVIDIA ne fait plus de pilotes pour cette carte. Elle marche avec le pilote intégré, rien à installer.",
        "nv_broken": "Le pilote NVIDIA est installé, mais il ne fonctionne pas. En attendant, l'ordinateur utilise le pilote intégré. La réparation prend quelques minutes.",
        "nv_removed": "Le pilote NVIDIA a été supprimé. Redémarre l'ordinateur pour terminer.",
        "nv_repair": "Réparer le pilote", "nv_remove": "Supprimer le pilote", "nv_remove_q": "Supprimer le pilote NVIDIA ?",
        "nv_remove_q2": "Après un redémarrage, l'ordinateur reprend le pilote intégré. Tu peux réinstaller NVIDIA à tout moment.",
        "no_nvidia": "Pas de carte NVIDIA ici. La carte graphique marche déjà avec le pilote intégré.",
        "k_running": "En cours", "k_installed": "Noyaux installés", "k_update": "Mettre à jour le noyau",
        "k_update_avail": "Mise à jour disponible : {ver}", "k_up_to_date": "Le noyau est à jour.",
        "k_clean": "Supprimer les anciens noyaux", "k_checking": "Vérification...",
        "k_clean_q": "Supprimer les anciens noyaux ?", "k_clean_q2": "À supprimer : {list}. Le noyau en cours et le plus récent restent.", "k_clean_go": "Supprimer",
        "c_apt": "Paquets de mise à jour téléchargés", "c_auto": "Paquets dont plus rien n'a besoin",
        "c_logs": "Anciens journaux système (plus de 2 semaines)", "c_flatpak": "Runtimes Flatpak inutilisés",
        "c_thumbs": "Miniatures d'images", "c_trash": "Corbeille",
        "c_count": "{n} paquet|{n} paquets|{n} paquets", "c_clean": "Nettoyer la sélection", "c_refresh": "Actualiser",
        "c_nothing": "Tout est propre - rien à nettoyer pour l'instant.",
        "c_done": "{size} libérés.", "c_admin": "Le reste demande ton mot de passe, regarde la fenêtre du terminal.",
        "c_q": "Nettoyer la sélection ?", "c_q2": "Impossible d'annuler.", "c_q3": "Tout ce qui est dans la corbeille disparaîtra pour de bon, sur tous les disques.",
        "clean": "Nettoyer",
        "days": "{n} j", "hours": "{h} h", "minutes": "{m} min",
    },
}

VENDORS = {"0x10de": "NVIDIA", "0x1002": "AMD", "0x8086": "Intel", "0x15ad": "VMware",
           "0x80ee": "VirtualBox", "0x1af4": "Virtio", "0x1234": "QEMU", "0x1b36": "QEMU"}


def read(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return default


def has_battery():
    for path in glob.glob("/sys/class/power_supply/*/type"):
        if read(path).strip() == "Battery" and read(os.path.join(os.path.dirname(path), "scope")).strip() != "Device":
            return True
    return False


def disk_key_exposed():
    try:
        return not orka.IS_LIVE and subprocess.run([DISK_KEY_SCRIPT, "check"], timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def gpus():
    found = []
    for dev in sorted(glob.glob("/sys/bus/pci/devices/*")):
        if not read(dev + "/class").startswith("0x03"):
            continue
        vendor_id = read(dev + "/vendor")
        vendor = VENDORS.get(vendor_id, vendor_id)
        name = vendor
        if shutil.which("lspci"):
            out = orka.output(["lspci", "-mm", "-s", os.path.basename(dev)], 5)
            parts = re.findall(r'"([^"]*)"', out)
            if len(parts) >= 3:
                name = f"{parts[1]} {parts[2]}"
        driver = os.path.basename(os.path.realpath(dev + "/driver")) if os.path.exists(dev + "/driver") else ""
        found.append((name, vendor, driver))
    return found


def nvidia_module():
    return glob.glob("/usr/lib/modules/" + os.uname().release + "/updates/dkms/nvidia*") + \
        glob.glob("/usr/lib/modules/" + os.uname().release + "/kernel/drivers/video/nvidia*")


def nvidia_waits():
    files = glob.glob("/var/lib/dpkg/info/nvidia-driver*.list") + glob.glob("/etc/modprobe.d/orkalinux-nvidia.conf")
    newest = max((os.path.getmtime(f) for f in files), default=0)
    return newest > time.time() - float(read("/proc/uptime").split()[0])


def cpu_name():
    for line in read("/proc/cpuinfo").splitlines():
        if line.startswith("model name"):
            return re.sub(r"\s+", " ", line.split(":", 1)[1].strip())
    return os.uname().machine


def meminfo():
    info = {}
    for line in read("/proc/meminfo").splitlines():
        key, _, rest = line.partition(":")
        try:
            info[key] = int(rest.split()[0]) * 1024
        except (IndexError, ValueError):
            pass
    return info


def os_name():
    for line in read("/etc/os-release").splitlines():
        if line.startswith("PRETTY_NAME="):
            return line.split("=", 1)[1].strip('"')
    return "Linux"


APT = orka.APT


HELPER = "/usr/sbin/orka-centrum-helper"


def firewall_on():
    return "ENABLED=yes" in read("/etc/ufw/ufw.conf")


CHECKED = os.path.expanduser("~/.cache/orkalinux/updates-checked")
RESTART = "/run/reboot-required"


def last_check():
    try:
        return os.path.getmtime(CHECKED)
    except OSError:
        return 0


def mark_checked():
    try:
        os.makedirs(os.path.dirname(CHECKED), exist_ok=True)
        with open(CHECKED, "w"):
            pass
    except OSError:
        pass


def refresh_lists():
    """Pobiera świeżą listę paczek. Idzie przez PackageKit (ten od Discovera), więc bez hasła.
    Sam system robi to tylko raz dziennie i wcześniej nowych wersji nie było tu widać."""
    try:
        ok = subprocess.run(["pkcon", "--plain", "refresh", "force"], stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=180).returncode == 0
    except (OSError, subprocess.SubprocessError):
        ok = False
    if ok:
        mark_checked()
    return ok


def autoupdate_on():
    return 'Unattended-Upgrade "1"' in read("/etc/apt/apt.conf.d/20auto-upgrades")


def orkaupdate_on():
    return autoupdate_on() and "origin=OrkaLinux" in read("/etc/apt/apt.conf.d/52orkalinux-upgrades")


def recovery_free(key):
    words = read("/etc/orkalinux/recovery.conf").split()
    found = [w.split("=", 1)[1] for w in words if w.startswith("PASSWORD_%s=" % key)]
    return found[-1] == "no" if found else "ALLOW_ADMIN=yes" in words


SETTINGS_TILES = [
    ("g_conn", "k_net", ["preferences-system-network", "network-wireless"], "kcm_networkmanagement"),
    ("g_conn", "k_bt", ["preferences-system-bluetooth", "bluetooth"], "kcm_bluetooth"),
    ("g_conn", "k_fw", ["security-high", "preferences-security-firewall"], "kcm_firewall"),
    ("g_hw", "k_disp", ["preferences-desktop-display", "video-display"], "kcm_kscreen"),
    ("g_hw", "k_sound", ["preferences-desktop-sound", "audio-speakers"], "kcm_pulseaudio"),
    ("g_hw", "k_print", ["printer", "preferences-devices-printer"], "kcm_printer_manager"),
    ("g_hw", "k_kbd", ["input-keyboard", "preferences-desktop-keyboard"], "kcm_keyboard"),
    ("g_hw", "k_mouse", ["input-mouse", "preferences-desktop-mouse"], "kcm_mouse"),
    ("g_hw", "k_touch", ["input-touchpad", "preferences-desktop-touchpad"], "kcm_touchpad"),
    ("g_hw", "k_power", ["preferences-system-power-management", "battery"], "kcm_powerdevilprofilesconfig"),
    ("g_sys", "k_users", ["system-users", "preferences-system-users"], "kcm_users"),
    ("g_sys", "k_lang", ["preferences-desktop-locale", "preferences-desktop-locale"], "kcm_regionandlang"),
    ("g_sys", "k_clock", ["preferences-system-time", "clock"], "kcm_clock"),
    ("g_sys", "k_apps", ["preferences-desktop-default-applications", "applications-other"], "kcm_componentchooser"),
    ("g_sys", "k_auto", ["system-run", "preferences-system-startup"], "kcm_autostart"),
    ("g_sys", "k_notif", ["preferences-desktop-notification", "notifications"], "kcm_notifications"),
    ("g_sys", "k_fonts", ["preferences-desktop-font", "font"], "kcm_fonts"),
    ("g_sys", "k_monitor", ["utilities-system-monitor", "org.kde.plasma-systemmonitor"], "app:plasma-systemmonitor"),
    ("g_sys", "k_disks", ["partitionmanager", "drive-harddisk"], "app:partitionmanager"),
    ("g_sys", "k_about", ["help-about", "dialog-information"], "kcm_about-distro"),
]


def kcm_available(name):
    return bool(glob.glob("/usr/lib/*/qt6/plugins/plasma/kcms/*/%s.so" % name)
                or glob.glob("/usr/lib/qt6/plugins/plasma/kcms/*/%s.so" % name))


def installed_kernels():
    """Zainstalowane jądra, np. "7.3.8+deb13-amd64", od najnowszego."""
    out = orka.output(["dpkg-query", "-W", "-f=${db:Status-Abbrev} ${Package} ${Version}\n", "linux-image-[0-9]*"], 10)
    found = [line.split()[1:3] for line in out.splitlines() if line.startswith("ii")]

    def newer(a, b):
        if a[1] == b[1]:
            return 0
        newer_a = subprocess.run(["dpkg", "--compare-versions", a[1], "gt", b[1]], check=False).returncode == 0
        return -1 if newer_a else 1
    found.sort(key=functools.cmp_to_key(newer))
    return [name[len("linux-image-"):] for name, _version in found]


def trash_dirs():
    uid = os.getuid()
    found = [os.path.expanduser("~/.local/share/Trash")]
    for line in read("/proc/self/mounts").splitlines():
        device, place = line.split()[:2]
        if device.startswith("/dev/"):
            place = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), place)
            found += [os.path.join(place, ".Trash-%d" % uid), os.path.join(place, ".Trash", str(uid))]
    return [d for d in dict.fromkeys(found) if os.path.isdir(d)]


def wipe(folder):
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        path = os.path.join(folder, name)
        try:
            if os.path.isdir(path) and not os.path.islink(path):
                shutil.rmtree(path, ignore_errors=True)
            else:
                os.remove(path)
        except OSError:
            pass


def empty_trash():
    try:
        if subprocess.run(["ktrash6", "--empty"], capture_output=True, timeout=600).returncode == 0:
            return
    except (OSError, subprocess.SubprocessError):
        pass
    for folder in trash_dirs():
        wipe(os.path.join(folder, "files"))
        wipe(os.path.join(folder, "info"))


def free_space():
    disks = set()
    for path in ["/", os.path.expanduser("~")] + trash_dirs():
        try:
            usage = shutil.disk_usage(path)
        except OSError:
            continue
        disks.add((usage.total, usage.free))
    return sum(free for _total, free in disks)


class OrkaCentrum(orka.PagedWindow):
    def __init__(self):
        t = orka.Texts(TEXTS)
        super().__init__("orka-centrum", t["title"], t["subtitle"], "orka-centrum")
        self.t = t
        self.add_page("info", t["p_info"], "computer", self.page_info())
        self.add_page("settings", t["p_settings"], "settings", self.page_settings(), t["p_settings_sub"])
        self.add_page("drivers", t["p_drivers"], "drivers", self.page_drivers(), t["p_drivers_sub"])
        self.add_page("kernel", t["p_kernel"], "kernel", self.page_kernel(), t["p_kernel_sub"])
        self.add_page("clean", t["p_clean"], "clean", self.page_clean(), t["p_clean_sub"])
        self.show_all()
        if len(sys.argv) > 1 and sys.argv[1] in ("info", "settings", "drivers", "kernel", "clean"):
            self.show_page(sys.argv[1])


    def page_settings(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        if disk_key_exposed():
            row = Gtk.Box(spacing=14)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            texts.pack_start(orka.label(self.t["dk"], "big"), False, False, 0)
            texts.pack_start(orka.label(self.t["dk_d"], "dim", wrap=True), False, False, 0)
            row.pack_start(texts, True, True, 0)
            btn = orka.button(self.t["dk_btn"], "primary", self.fix_disk_key)
            btn.set_valign(Gtk.Align.CENTER)
            row.pack_end(btn, False, False, 0)
            self.disk_key_card = orka.card(row)
            page.pack_start(self.disk_key_card, False, False, 0)

        row = Gtk.Box(spacing=16)
        row.pack_start(orka.icon_image(["system-reboot", "view-refresh"], 44), False, False, 0)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.set_valign(Gtk.Align.CENTER)
        texts.pack_start(orka.label(self.t["rs"], "big"), False, False, 0)
        texts.pack_start(orka.label(self.t["rs_d"], "dim", wrap=True), False, False, 0)
        row.pack_start(texts, True, True, 0)
        btn = orka.button(self.t["rs_btn"], "primary", self.restart)
        btn.set_valign(Gtk.Align.CENTER)
        row.pack_end(btn, False, False, 0)
        self.restart_card = orka.card(row)
        self.restart_card.show_all()
        self.restart_card.set_no_show_all(True)
        page.pack_start(self.restart_card, False, False, 0)
        self.show_restart()
        self.connect("focus-in-event", lambda *_: self.show_restart())

        upd = Gtk.Box(spacing=16)
        icon = orka.icon_image(["system-software-update", "update-none"], 44)
        upd.pack_start(icon, False, False, 0)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.set_valign(Gtk.Align.CENTER)
        texts.pack_start(orka.label(self.t["upd_title"], "big"), False, False, 0)
        texts.pack_start(orka.label(self.t["upd_text"], "dim", wrap=True), False, False, 0)
        self.upd_status = orka.label(self.t["k_checking"], "dim", wrap=True)
        texts.pack_start(self.upd_status, False, False, 0)
        upd.pack_start(texts, True, True, 0)
        self.upd_btn = orka.button(self.t["upd_btn"], "ghost", self.update_all)
        self.upd_btn.set_valign(Gtk.Align.CENTER)
        self.upd_btn.set_sensitive(False)
        upd.pack_end(self.upd_btn, False, False, 0)
        self.upd_check = orka.button(self.t["upd_check"], "ghost", self.ask_servers)
        self.upd_check.set_valign(Gtk.Align.CENTER)
        self.upd_check.set_sensitive(False)
        upd.pack_end(self.upd_check, False, False, 0)
        page.pack_start(orka.card(upd), False, False, 0)
        stale = not orka.IS_LIVE and not 0 <= time.time() - last_check() < 3 * 3600
        threading.Thread(target=self.check_updates, args=(stale,), daemon=True).start()

        power = self.power_card()
        if power is not None:
            page.pack_start(power, False, False, 0)

        self.sec_switches = {}
        self.sec_lock = False
        rows = []
        if shutil.which("ufw") or os.path.exists("/usr/sbin/ufw"):
            rows.append(("firewall", "sec_fw", firewall_on))
        if os.path.exists("/usr/bin/unattended-upgrade"):
            rows.append(("autoupdate", "sec_au", autoupdate_on))
            rows.append(("orkaupdate", "sec_ou", orkaupdate_on))
        if rows:
            page.pack_start(orka.label(self.t["sec"], "section"), False, False, 6)
        for row in rows:
            page.pack_start(self.security_row(*row), False, False, 0)

        if not orka.IS_LIVE and os.path.exists("/usr/sbin/orka-recovery"):
            page.pack_start(orka.label(self.t["rec"], "section"), False, False, 6)
            row = Gtk.Box(spacing=14)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            texts.pack_start(orka.label(self.t["rec"], "big"), False, False, 0)
            texts.pack_start(orka.label(self.t["rec_d"], "dim", wrap=True), False, False, 0)
            row.pack_start(texts, True, True, 0)
            btn = orka.button(self.t["rec_btn"], "ghost", self.to_recovery)
            btn.set_valign(Gtk.Align.CENTER)
            row.pack_end(btn, False, False, 0)
            page.pack_start(orka.card(row), False, False, 0)
            page.pack_start(orka.label(self.t["rec_pw"], "dim", wrap=True), False, False, 4)
            for what, key, name in (("rec-terminal", "rec_t", "TERMINAL"), ("rec-change", "rec_c", "CHANGE"), ("rec-reset", "rec_r", "RESET")):
                page.pack_start(self.security_row(what, key, lambda n=name: recovery_free(n)), False, False, 0)

        group = None
        flow = None
        for grp, key, icons, target in SETTINGS_TILES:
            if target.startswith("app:"):
                if not shutil.which(target[4:]):
                    continue
            elif not kcm_available(target):
                continue
            if grp != group:
                group = grp
                page.pack_start(orka.label(self.t[grp], "section"), False, False, 6)
                flow = Gtk.FlowBox()
                flow.set_selection_mode(Gtk.SelectionMode.NONE)
                flow.set_homogeneous(True)
                flow.set_min_children_per_line(3)
                flow.set_max_children_per_line(5)
                flow.set_column_spacing(10)
                flow.set_row_spacing(10)
                page.pack_start(flow, False, False, 0)
            flow.add(self.settings_tile(self.t[key], icons, target))

        more = orka.button(self.t["all_settings"], "ghost", self.open_target, "app:systemsettings")
        more.set_halign(Gtk.Align.START)
        page.pack_start(more, False, False, 8)
        return page

    def fix_disk_key(self):
        orka.run_in_terminal(self, ["sudo", DISK_KEY_SCRIPT, "fix", self.t.lang], self.t,
                             lambda: self.disk_key_card.set_visible(disk_key_exposed()))


    def power_card(self):
        if not has_battery():
            return None
        profiles = re.findall(r"^[* ]*([a-z-]+):$", orka.output(["powerprofilesctl", "list"], 5), re.M)
        if "balanced" not in profiles:
            return None
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.pack_start(orka.label(self.t["pw"], "big"), False, False, 0)
        box.pack_start(orka.label(self.t["pw_d"], "dim", wrap=True), False, False, 0)
        row = Gtk.Box(spacing=10)
        self.power_buttons = {}
        for name, key in (("power-saver", "pw_s"), ("balanced", "pw_b"), ("performance", "pw_p")):
            if name in profiles:
                btn = orka.button(self.t[key], "ghost", self.set_power, name)
                self.power_buttons[name] = btn
                row.pack_start(btn, False, False, 0)
        box.pack_start(row, False, False, 0)
        self.power_note = orka.label("", "dim", wrap=True)
        self.power_note.set_no_show_all(True)
        box.pack_start(self.power_note, False, False, 0)
        self.show_power()
        GLib.timeout_add_seconds(5, lambda: self.show_power() or True)
        return orka.card(box)

    def show_power(self):
        now = orka.output(["powerprofilesctl", "get"], 5).strip()
        for name, btn in self.power_buttons.items():
            ctx = btn.get_style_context()
            ctx.remove_class("primary" if name != now else "ghost")
            ctx.add_class("primary" if name == now else "ghost")
        held = "ApplicationId" in orka.output(["powerprofilesctl", "list-holds"], 5) if now == "performance" else False
        self.power_note.set_text(self.t["pw_held"] if held else "")
        self.power_note.set_visible(held)

    def set_power(self, name):
        orka.output(["powerprofilesctl", "set", name], 10)
        self.show_power()

    def settings_tile(self, text, icons, target):
        tile = Gtk.Button()
        tile.get_style_context().add_class("tile")
        box = Gtk.Box(spacing=12)
        box.set_margin_start(4)
        img = orka.icon_image(icons, 32)
        box.pack_start(img, False, False, 0)
        box.pack_start(orka.label(text, "tile-name"), False, False, 0)
        tile.add(box)
        tile.connect("clicked", lambda *_: self.open_target(target))
        return tile

    def open_target(self, target):
        if target.startswith("app:"):
            cmd = [target[4:]]
        else:
            cmd = ["systemsettings", target]
        try:
            subprocess.Popen(cmd)
        except OSError:
            pass

    def security_row(self, what, key, state):
        row = Gtk.Box(spacing=14)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.pack_start(orka.label(self.t[key], "big"), False, False, 0)
        texts.pack_start(orka.label(self.t[key + "_d"], "dim", wrap=True), False, False, 0)
        row.pack_start(texts, True, True, 0)
        switch = Gtk.Switch()
        switch.set_valign(Gtk.Align.CENTER)
        switch.set_active(state())
        switch.set_sensitive(not orka.IS_LIVE)
        switch.connect("notify::active", self.on_security, what, state)
        row.pack_end(switch, False, False, 0)
        self.sec_switches[what] = (switch, state)
        return orka.card(row)

    def on_security(self, switch, _param, what, state):
        if self.sec_lock:
            return
        want = switch.get_active()
        if want == state():
            return

        def done():
            self.sec_lock = True
            for widget, func in self.sec_switches.values():
                widget.set_active(func())
            self.sec_lock = False
        orka.run_in_terminal(self, ["sudo", HELPER, what, "on" if want else "off"], self.t, done)

    def to_recovery(self):
        if self.confirm(self.t["rec_q"], self.t["rec_q2"], self.t["rec_go"], self.t["cancel"], danger=True):
            try:
                subprocess.Popen(["pkexec", HELPER, "recovery"])
            except OSError:
                pass

    def update_all(self):
        command = orka.APT_UPDATE + " && " + APT + " full-upgrade -y && (flatpak update -y --system || true)"
        orka.run_in_terminal(self, ["sh", "-c", 'mkdir -p "${2%/*}"; sudo sh -c "$1" && touch "$2"', "sh", command, CHECKED],
                             self.t, self.recheck_updates)


    def count(self, key, n):
        forms = self.t[key].split("|")
        few = 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14
        return forms[0 if n == 1 or len(forms) == 1 else 1 if few else 2].format(n=n)

    def uptime(self):
        try:
            secs = int(float(read("/proc/uptime").split()[0]))
        except (IndexError, ValueError):
            return "?"
        d, rest = divmod(secs, 86400)
        h, rest = divmod(rest, 3600)
        m = rest // 60
        parts = []
        if d:
            parts.append(self.count("days", d))
        if d or h:
            parts.append(self.t["hours"].format(h=h))
        parts.append(self.t["minutes"].format(m=m))
        return " ".join(parts)

    def page_info(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)

        head = Gtk.Box(spacing=18)
        logo = Gtk.Image.new_from_icon_name("orka-hello", Gtk.IconSize.DIALOG)
        logo.set_pixel_size(72)
        head.pack_start(logo, False, False, 0)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        texts.set_valign(Gtk.Align.CENTER)
        texts.pack_start(orka.label(os_name(), "page-title"), False, False, 0)
        vendor = read("/sys/class/dmi/id/sys_vendor")
        product = read("/sys/class/dmi/id/product_name")
        model = " ".join(p for p in (vendor, product) if p and "To Be Filled" not in p) or os.uname().nodename
        texts.pack_start(orka.label(model, "page-sub"), False, False, 0)
        head.pack_start(texts, True, True, 0)
        page.pack_start(orka.card(head), False, False, 0)

        mem = meminfo()
        total_ram = mem.get("MemTotal", 0)
        used_ram = total_ram - mem.get("MemAvailable", 0)
        disk = shutil.disk_usage("/")
        plasma = orka.output(["plasmashell", "--version"], 5).strip().replace("plasmashell", "KDE Plasma")
        gpu_names = [g[0] for g in gpus()] or ["?"]

        rows = [
            ("cpu", f"{cpu_name()} ({os.cpu_count()} × CPU)", None),
            ("gpu", "\n".join(gpu_names), None),
            ("ram", self.t["used_of"].format(used=orka.human_size(used_ram), total=orka.human_size(total_ram)),
             used_ram / total_ram if total_ram else 0),
            ("disk", self.t["used_of"].format(used=orka.human_size(disk.used), total=orka.human_size(disk.total)),
             disk.used / disk.total if disk.total else 0),
            ("kernel", os.uname().release, None),
            ("desktop", plasma or "KDE Plasma", None),
            ("uptime", self.uptime(), None),
        ]
        self.info_text = [f"{os_name()} – {model}"]
        grid = Gtk.Grid(column_spacing=24, row_spacing=12)
        for i, (key, value, fraction) in enumerate(rows):
            grid.attach(orka.label(self.t[key], "dim"), 0, i, 1, 1)
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            col.set_hexpand(True)
            col.pack_start(orka.label(value, "text", selectable=True), False, False, 0)
            if fraction is not None:
                bar = Gtk.LevelBar()
                bar.set_value(max(0.0, min(1.0, fraction)))
                col.pack_start(bar, False, False, 0)
            grid.attach(col, 1, i, 1, 1)
            self.info_text.append(f"{self.t[key]}: {value}".replace("\n", ", "))
        page.pack_start(orka.card(grid), False, False, 0)

        copy = orka.button(self.t["copy"], "ghost")
        copy.set_halign(Gtk.Align.START)
        copy.connect("clicked", self.copy_info)
        buttons = Gtk.Box(spacing=10)
        buttons.pack_start(copy, False, False, 0)
        buttons.pack_start(orka.button(self.t["logs"], "ghost", self.collect_logs), False, False, 0)
        page.pack_start(buttons, False, False, 0)
        return page

    def collect_logs(self):
        if not self.confirm(self.t["logs_q"], self.t["logs_q2"], self.t["logs_go"], self.t["cancel"]):
            return
        path = os.path.join(os.path.expanduser("~"), time.strftime("orkalinux-logs-%Y-%m-%d_%H-%M.tar.gz"))

        def done():
            if os.path.exists(path) and os.path.getsize(path) > 100:
                self.message(self.t["logs_ok"], self.t["logs_ok2"].format(path=path))
                return
            if os.path.exists(path):
                os.remove(path)
            self.message(self.t["logs_bad"], kind=Gtk.MessageType.ERROR)
        orka.run_in_terminal(self, ["sh", "-c", 'umask 077; sudo "$1" logs > "$2"', "sh", HELPER, path], self.t, done)

    def copy_info(self, btn):
        Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text("\n".join(self.info_text), -1)
        btn.set_label(self.t["copied"])
        GLib.timeout_add(1500, lambda: btn.set_label(self.t["copy"]) or False)


    def page_drivers(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        cards = gpus()
        for name, vendor, driver in cards:
            row = Gtk.Box(spacing=14)
            icon = orka.icon_image(["video-display"], 40)
            row.pack_start(icon, False, False, 0)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            texts.pack_start(orka.label(name, "big", wrap=True), False, False, 0)
            texts.pack_start(orka.label(self.t["driver_in_use"].format(driver=driver or self.t["no_driver"]), "dim"),
                             False, False, 0)
            row.pack_start(texts, True, True, 0)
            page.pack_start(orka.card(row), False, False, 0)

        self.nv = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        page.pack_start(orka.card(self.nv), False, False, 6)
        self.fill_nvidia()
        return page

    def fill_nvidia(self):
        for child in self.nv.get_children():
            child.destroy()
        drivers = [d for _, v, d in gpus() if v == "NVIDIA"]
        installed = orka.package_installed("nvidia-driver")
        buttons = Gtk.Box(spacing=10)
        install = None
        if not drivers:
            text, style = self.t["no_nvidia"], "text"
        elif "nvidia" in drivers and not installed and not nvidia_module():
            text, style = self.t["nv_removed"], "warn"
        elif "nvidia" in drivers:
            text, style = "✓ " + self.t["nv_ok"], "ok"
        elif installed and nvidia_waits():
            text, style = self.t["nv_installed_reboot"], "warn"
        elif orka.output([NVIDIA_SCRIPT, "--card"]).strip() == "old":
            text, style = self.t["nv_old"], "text"
        elif installed:
            text, style, install = self.t["nv_broken"], "warn", self.t["nv_repair"]
        else:
            text, style, install = self.t["nv_missing"], "text", self.t["nv_install"]
        self.nv.pack_start(orka.label(self.t["nv_title"], "section"), False, False, 0)
        self.nv.pack_start(orka.label(text, style, wrap=True), False, False, 0)
        if install:
            btn = orka.button(install, "primary", self.install_nvidia)
            buttons.pack_start(btn, False, False, 0)
            if orka.IS_LIVE:
                btn.set_sensitive(False)
                self.nv.pack_start(orka.label(self.t["live_only_installed"], "dim", wrap=True), False, False, 0)
        if installed and not orka.IS_LIVE:
            buttons.pack_start(orka.button(self.t["nv_remove"], "ghost", self.remove_nvidia), False, False, 0)
        self.nv.pack_start(buttons, False, False, 0)
        self.nv.show_all()
        return False

    def install_nvidia(self):
        orka.run_in_terminal(self, ["sudo", NVIDIA_SCRIPT, self.t.lang], self.t, self.fill_nvidia)

    def remove_nvidia(self):
        if self.confirm(self.t["nv_remove_q"], self.t["nv_remove_q2"], self.t["nv_remove"], self.t["cancel"], danger=True):
            orka.run_in_terminal(self, ["sudo", NVIDIA_SCRIPT, "--remove", self.t.lang], self.t, self.fill_nvidia)


    def page_kernel(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        run = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        run.pack_start(orka.label(self.t["k_running"], "dim"), False, False, 0)
        run.pack_start(orka.label(os.uname().release, "big", selectable=True), False, False, 0)
        page.pack_start(orka.card(run), False, False, 0)

        inst = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        inst.pack_start(orka.label(self.t["k_installed"], "section"), False, False, 0)
        self.kernel_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        inst.pack_start(self.kernel_list, False, False, 0)
        page.pack_start(orka.card(inst), False, False, 0)

        self.kernel_status = orka.label(self.t["k_checking"], "dim")
        page.pack_start(self.kernel_status, False, False, 0)
        buttons = Gtk.Box(spacing=10)
        self.kernel_upd = upd = orka.button(self.t["k_update"], "ghost", self.update_kernel)
        self.kernel_cln = cln = orka.button(self.t["k_clean"], "ghost", self.clean_kernels)
        upd.set_sensitive(False)
        self.fill_kernels()
        for b in (upd, cln):
            buttons.pack_start(b, False, False, 0)
        page.pack_start(buttons, False, False, 0)
        if orka.IS_LIVE:
            page.pack_start(orka.label(self.t["live_only_installed"], "dim", wrap=True), False, False, 0)
        threading.Thread(target=self.check_kernel, daemon=True).start()
        return page

    def fill_kernels(self):
        for row in self.kernel_list.get_children():
            row.destroy()
        kernels = installed_kernels()
        running = os.uname().release
        for name in kernels:
            row = Gtk.Box(spacing=10)
            row.pack_start(orka.label(name, "text"), False, False, 0)
            if name == running:
                badge = orka.label(self.t["k_now"], "badge-ok")
                badge.set_valign(Gtk.Align.CENTER)
                row.pack_start(badge, False, False, 0)
            self.kernel_list.pack_start(row, False, False, 0)
        self.kernel_list.show_all()
        self.old_kernels = [k for k in kernels[1:] if k != running]
        self.kernel_cln.set_sensitive(bool(self.old_kernels) and not orka.IS_LIVE)

    def check_kernel(self):
        out = orka.output(["apt-cache", "policy", "linux-image-amd64"], 30)
        installed = re.search(r"Installed:\s*(\S+)", out)
        candidate = re.search(r"Candidate:\s*(\S+)", out)
        if installed and candidate and installed.group(1) not in ("(none)", candidate.group(1)):
            text, cls = self.t["k_update_avail"].format(ver=candidate.group(1)), "warn"
        else:
            text, cls = self.t["k_up_to_date"], "ok"
        GLib.idle_add(self.show_kernel_status, text, cls)

    def show_kernel_status(self, text, cls):
        self.kernel_status.set_text(text)
        ctx = self.kernel_status.get_style_context()
        for c in ("dim", "ok", "warn"):
            ctx.remove_class(c)
        ctx.add_class(cls)
        if cls == "warn":
            self.kernel_upd.get_style_context().remove_class("ghost")
            self.kernel_upd.get_style_context().add_class("primary")
            self.kernel_upd.set_sensitive(not orka.IS_LIVE)
        else:
            self.kernel_upd.get_style_context().remove_class("primary")
            self.kernel_upd.get_style_context().add_class("ghost")
            self.kernel_upd.set_sensitive(False)
        return False

    def check_updates(self, ask=False):
        """Ile paczek naprawdę by się zaktualizowało: symulacja full-upgrade (to samo,
        co robi przycisk) plus Flatpaki, które są zainstalowane i mają nowszą wersję."""
        failed = ask and not refresh_lists()
        sim = orka.output(["apt-get", "-s", "-o", "Debug::NoLocking=1", "full-upgrade"], 60)
        n = sum(1 for line in sim.splitlines() if line.startswith("Inst "))
        installed = set(orka.output(["flatpak", "list", "--system", "--columns=ref"], 30).split())
        newer = set(orka.output(["flatpak", "remote-ls", "--updates", "--system", "--columns=ref"], 60).split())
        n += len(installed & newer)
        GLib.idle_add(self.show_updates, n, failed)

    def recheck_updates(self):
        self.show_updates(None)
        threading.Thread(target=self.check_updates, daemon=True).start()
        return False

    def ask_servers(self):
        self.show_updates(None)
        threading.Thread(target=self.check_updates, args=(True,), daemon=True).start()

    def show_restart(self):
        self.restart_card.set_visible(os.path.exists(RESTART) and not orka.IS_LIVE)
        return False

    def restart(self):
        orka.dbus_call("org.kde.LogoutPrompt", "/LogoutPrompt", "org.kde.LogoutPrompt", "promptReboot")

    def checked_text(self):
        when = last_check()
        if not when:
            return ""
        now, then = time.localtime(), time.localtime(when)
        form = "%H:%M" if now[:3] == then[:3] else "%d.%m, %H:%M"
        return "  " + self.t["upd_when"].format(when=time.strftime(form, then))

    def show_updates(self, n, failed=False):
        ctx = self.upd_status.get_style_context()
        btn = self.upd_btn.get_style_context()
        for c in ("dim", "ok", "warn"):
            ctx.remove_class(c)
        btn.remove_class("primary")
        btn.add_class("ghost")
        self.upd_btn.set_sensitive(False)
        self.upd_check.set_sensitive(n is not None)
        self.show_restart()
        if n is None:
            self.upd_status.set_text(self.t["k_checking"])
            ctx.add_class("dim")
        elif n:
            more = "  " + self.t["upd_fail"] if failed else self.checked_text()
            self.upd_status.set_text(self.t["upd_some"].format(n=n) + "." + more)
            ctx.add_class("warn")
            btn.remove_class("ghost")
            btn.add_class("primary")
            self.upd_btn.set_sensitive(not orka.IS_LIVE)
        elif failed:
            self.upd_status.set_text(self.t["upd_fail"])
            ctx.add_class("warn")
            self.upd_btn.set_sensitive(not orka.IS_LIVE)
        else:
            self.upd_status.set_text(self.t["upd_none"] + self.checked_text())
            ctx.add_class("ok")
        return False

    def update_kernel(self):
        orka.run_in_terminal(self, ["sudo", "sh", "-c", orka.APT_UPDATE + " && " + APT +
                                    " install --only-upgrade -y linux-image-amd64 linux-headers-amd64"], self.t,
                             self.recheck_kernel)

    def recheck_kernel(self):
        self.fill_kernels()
        self.show_kernel_status(self.t["k_checking"], "dim")
        threading.Thread(target=self.check_kernel, daemon=True).start()
        return False

    def clean_kernels(self):
        old = self.old_kernels
        if not old or not self.confirm(self.t["k_clean_q"], self.t["k_clean_q2"].format(list=", ".join(old)),
                                       self.t["k_clean_go"], self.t["cancel"], danger=True):
            return
        orka.run_in_terminal(self, ["sudo", HELPER, "rmkernel"] + old, self.t, self.recheck_kernel)


    def page_clean(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.clean_items = {}
        home = os.path.expanduser("~")
        self.clean_defs = [
            ("c_apt", True, APT + " clean"),
            ("c_auto", True, APT + " autoremove --purge -y"),
            ("c_logs", True, "journalctl --vacuum-time=14d"),
            ("c_flatpak", True, "flatpak uninstall --unused -y --noninteractive"),
            ("c_thumbs", False, os.path.join(home, ".cache/thumbnails")),
            ("c_trash", False, None),
        ]
        if os.path.isdir("/orkalinux-old"):
            self.clean_defs.append(("c_old", True, HELPER + " oldsystem"))
        for key, _root, _what in self.clean_defs:
            row = Gtk.Box(spacing=12)
            check = Gtk.CheckButton()
            check.set_active(key not in ("c_trash", "c_old"))
            check.set_valign(Gtk.Align.CENTER)
            check.connect("toggled", lambda *_: self.update_clean_button())
            row.pack_start(check, False, False, 0)
            row.pack_start(orka.label(self.t[key], "text"), True, True, 0)
            size = orka.label("…", "dim")
            row.pack_end(size, False, False, 0)
            page.pack_start(orka.card(row), False, False, 0)
            self.clean_items[key] = (check, size)

        buttons = Gtk.Box(spacing=10)
        go = orka.button(self.t["c_clean"], "primary", self.do_clean)
        go.set_sensitive(False)
        self.clean_go = go
        self.clean_amounts = {}
        buttons.pack_start(go, False, False, 0)
        buttons.pack_start(orka.button(self.t["c_refresh"], "ghost", self.refresh_clean), False, False, 0)
        self.clean_note = orka.label(self.t["live_only_installed"] if orka.IS_LIVE else "", "dim", wrap=True)
        self.clean_note.set_valign(Gtk.Align.CENTER)
        buttons.pack_start(self.clean_note, True, True, 4)
        page.pack_start(buttons, False, False, 8)
        self.refresh_sizes()
        return page

    def refresh_clean(self):
        if not orka.IS_LIVE:
            self.clean_note.set_text("")
        self.refresh_sizes()

    def refresh_sizes(self):
        for _check, size in self.clean_items.values():
            size.set_text("…")
        threading.Thread(target=self.measure, daemon=True).start()

    def measure(self):
        results = {}
        apt = sum(os.path.getsize(p) for p in glob.glob("/var/cache/apt/archives/*.deb") if os.path.isfile(p))
        results["c_apt"] = (orka.human_size(apt), apt)
        sim = orka.output(["apt-get", "-s", "autoremove"], 60)
        n = sum(1 for line in sim.splitlines() if line.startswith("Remv "))
        results["c_auto"] = (self.count("c_count", n), n)
        cutoff = time.time() - 14 * 86400
        old = 0
        for p in glob.glob("/var/log/journal/*/*@*.journal*"):
            try:
                st = os.stat(p)
            except OSError:
                continue
            if st.st_mtime < cutoff:
                old += st.st_size
        results["c_logs"] = (orka.human_size(old), old)
        unused = orka.output(["sh", "-c", "flatpak uninstall --system --unused </dev/null"], 30)
        n = len(re.findall(r"^\s*\d+\.\s", unused, re.M))
        results["c_flatpak"] = (self.count("c_count", n), n)
        if os.path.isdir("/orkalinux-old"):
            size = orka.dir_size("/orkalinux-old")
            results["c_old"] = (orka.human_size(size), size)
        for key, root, what in self.clean_defs:
            if not root:
                folders = trash_dirs() if key == "c_trash" else [what]
                size = sum(orka.dir_size(f) for f in folders if os.path.isdir(f))
                results[key] = (orka.human_size(size), size)
        GLib.idle_add(self.show_sizes, results)

    def show_sizes(self, results):
        for key, (text, amount) in results.items():
            self.clean_items[key][1].set_text(text)
            self.clean_amounts[key] = amount
        self.update_clean_button()
        return False

    def update_clean_button(self):
        if not self.clean_amounts:
            return
        something = any(self.clean_items[k][0].get_active() and self.clean_amounts.get(k)
                        for k in self.clean_items)
        self.clean_go.set_sensitive(something and not orka.IS_LIVE)
        if not orka.IS_LIVE:
            nothing = not any(self.clean_amounts.get(k) for k in self.clean_items)
            if nothing and not self.clean_note.get_text():
                self.clean_note.set_text(self.t["c_nothing"])
            elif self.clean_note.get_text() == self.t["c_nothing"]:
                self.clean_note.set_text("")

    def do_clean(self):
        chosen = [d for d in self.clean_defs if self.clean_items[d[0]][0].get_active()]
        warning = self.t["c_q2"]
        if any(key == "c_trash" and self.clean_amounts.get(key) for key, _root, _what in chosen):
            warning += " " + self.t["c_q3"]
        if not chosen or not self.confirm(self.t["c_q"], warning, self.t["clean"], self.t["cancel"]):
            return
        self.free_before = free_space()
        for key, root, what in chosen:
            if key == "c_trash":
                empty_trash()
            elif not root:
                wipe(what)
        commands = [what for _key, root, what in chosen if root]
        if commands:
            self.clean_go.set_sensitive(False)
            self.clean_note.set_text(self.t["c_admin"])
            orka.run_in_terminal(self, ["sudo", "sh", "-c", "; ".join(commands)], self.t, self.clean_done)
        else:
            self.clean_done()

    def clean_done(self):
        freed = max(0, free_space() - self.free_before)
        self.clean_note.set_text(self.t["c_done"].format(size=orka.human_size(freed)))
        for key in ("c_trash", "c_old"):
            if key in self.clean_items:
                self.clean_items[key][0].set_active(False)
        self.refresh_sizes()
        return False


if __name__ == "__main__":
    OrkaCentrum()
    orka.run()
