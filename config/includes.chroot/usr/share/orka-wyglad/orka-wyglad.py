#!/usr/bin/env python3
import glob
import json
import math
import os
import shlex
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka
import online
import orkatheme
from orka import Gdk, Gtk, GLib, GdkPixbuf
import gi

gi.require_version("PangoCairo", "1.0")
from gi.repository import PangoCairo

TEXTS = {
    "en": {
        "title": "OrkaLinux Appearance", "subtitle": "Make the desktop yours in a few clicks",
        "p_themes": "Themes", "p_themes_sub": "One click changes the colours, wallpaper and window buttons. The panel stays as it is.",
        "theme": "Theme", "theme_wall": "Wallpaper that matches the theme", "theme_frame": "Window buttons from the theme",
        "theme_boot": "Boot screen in the same colours (asks for your password, takes about a minute)",
        "frame": "Window buttons", "frame_theme": "From theme", "frame_plain": "Standard",
        "theme_note": "The login and loading screens change together with the theme. Inside KDE apps buttons change their colour, not their shape.",
        "t_trench": "Trench", "t_trench_d": "Violet, standard window buttons (default)",
        "t_lagoon": "Lagoon", "t_lagoon_d": "Turquoise, round window buttons",
        "t_coral": "Coral", "t_coral_d": "Coral, three dots on the left",
        "t_basalt": "Basalt", "t_basalt_d": "Graphite, square windows, red close button",
        "p_layout": "Layout", "p_layout_sub": "Pick how the panel looks. Your apps and files stay as they are.",
        "p_colors": "Colours", "p_colors_sub": "Dark or light mode and the accent colour of buttons and highlights.",
        "p_wall": "Wallpaper", "p_wall_sub": "Click a picture, then Apply. The OrkaLinux ones switch between light and dark by themselves.",
        "p_fx": "Effects", "p_fx_sub": "Window animations and how fast things move.",
        "p_login": "Login", "p_login_sub": "How the screen where you type your password looks. Changing it asks for your password.",
        "p_boot": "Boot", "p_boot_sub": "What you see while the computer starts. Changing it takes a minute in the terminal.",
        "lg_tide": "Tide", "lg_tide_d": "Huge clock, login in one bar at the bottom (default)",
        "lg_trench": "Trench", "lg_trench_d": "Clock and login right in the middle of the wallpaper",
        "lg_wave": "Wave", "lg_wave_d": "Big logo in the middle, flows straight into the loading screen",
        "lg_terminal": "Terminal", "lg_terminal_d": "Looks like a console, with F1-F12 shortcuts",
        "lg_breeze": "Plasma", "lg_breeze_d": "The standard KDE screen with the OrkaLinux wallpaper",
        "lg_glass": "Glass", "lg_glass_d": "Big clock on top, frosted password field in the middle",
        "lg_side": "Side panel", "lg_side_d": "Clock and login on a dark panel, wallpaper on the right",
        "bt_fill": "Fill", "bt_fill_d": "The logo fills up while the computer starts (default)",
        "splash": "Loading screen after login",
        "splash_d": "What you see after typing your password, until the desktop is ready.",
        "sp_fill": "Fill",
        "sp_fill_d": "The logo fills up with water (default)",
        "sp_surfacing": "Surfacing",
        "sp_surfacing_d": "The logo comes up out of the water, the waterline shows the progress",
        "bt_text": "Text", "bt_text_d": "No boot screen - startup messages like in Arch",
        "in_use": "In use", "picked": "Selected",
        "todo": "Not applied yet", "undo": "Undo", "preview": "Preview", "preview_hint": "Click or press Esc to close", "busy": "Finish in the terminal window",
        "bt_surfacing": "Surfacing", "bt_surfacing_d": "The logo comes up out of the water while the computer starts",
        "login_note": "You will see it after logging out or restarting. The lock screen (Meta+L) is a separate Plasma screen.",
        "by": "by {a}",
        "l_plasma": "Plasma", "l_plasma_d": "The standard KDE bar (default)",
        "l_archipelago": "Archipelago", "l_archipelago_d": "Three islands: menu, apps, clock",
        "l_horizon": "Horizon", "l_horizon_d": "Full-width bar, everything in the middle",
        "l_harbor": "Harbor", "l_harbor_d": "Thin bar with menus on top and a dock",
        "l_anchor": "Anchor", "l_anchor_d": "Classic, with names of open windows",
        "l_mast": "Mast", "l_mast_d": "Vertical bar on the left, good for wide screens",
        "layout_q": "Change the panel layout?", "layout_q2": "Your current panels (and widgets on them) will be replaced. Desktop icons and files stay.",
        "change": "Change",
        "dark": "Dark", "light": "Light", "mode": "Mode",
        "accent": "Accent colour", "accent_auto": "From wallpaper", "accent_theme": "From theme",
        "lock_too": "Also use it on the lock screen", "own_wall": "Choose your own picture...",
        "on_title": "More wallpapers", "on_text": "Installer slides and older wallpapers, straight from the OrkaLinux page on GitHub. Each one is up to 3 MB.",
        "on_show": "Show", "on_load": "Loading the list...",
        "on_get": "Download", "on_use": "Use",
        "on_del": "Delete", "on_del_q": "Delete {n}?",
        "on_del_q2": "You can download it again at any time.", "on_sys": "In the system",
        "on_off": "Can't reach GitHub. Check the internet connection.", "on_bad": "The wallpaper list can't be read right now. Try again later.",
        "on_again": "Try again", "on_fail": "Download failed: {n}",
        "on_fail2": "Nothing was saved. Check the internet connection and the free space, then try again.",
        "pick_image": "Choose a wallpaper", "images": "Images",
        "fx_wobbly": "Wobbly windows", "fx_wobbly_d": "Windows wobble like jelly while you drag them",
        "fx_lamp": "Magic lamp", "fx_lamp_d": "Minimised windows get sucked into the panel",
        "fx_blur": "Blur behind transparent windows", "fx_blur_d": "Panel, menus and kitty get a frosted look",
        "fx_move": "See-through windows while moving", "fx_move_d": "A dragged window turns slightly transparent",
        "speed": "Animation speed", "s_off": "Off", "s_fast": "Fast", "s_normal": "Normal", "s_slow": "Slow",
        "failed": "It didn't work.", "failed_plasma": "Plasma did not answer. Is the desktop running?",
        "txt_level": "Messages in Text mode",
        "txt_level_d": "Quiet - only the OrkaLinux messages. Status - the [ OK ] lines from systemd. Everything - the full kernel log, handy when something breaks. Picking one also switches the boot to Text.",
        "tl_quiet": "Quiet",
        "tl_status": "Status",
        "tl_all": "Everything",
        "grub_bg": "Boot menu background",
        "grub_bg_d": "A picture behind the GRUB menu, where you pick OrkaLinux or Recovery. It is black by default.",
        "grub_pick": "Choose a picture...",
        "grub_reset": "Back to black",
        "pick_grub": "Choose a boot menu background",
        "grub_none": "This computer starts with systemd-boot, which can't show a background. It only works with GRUB.",
        "grub_bad": "This picture can't be opened.",
    },
    "pl": {
        "title": "Wygląd systemu OrkaLinux", "subtitle": "Pulpit po twojemu w kilka kliknięć",
        "p_themes": "Motywy", "p_themes_sub": "Jeden klik zmienia kolory, tapetę i przyciski okien. Układ paska zostaje.",
        "theme": "Motyw", "theme_wall": "Tapeta pasująca do motywu", "theme_frame": "Przyciski okien z motywu",
        "theme_boot": "Ekran startowy w tych samych kolorach (zapyta o hasło, potrwa około minuty)",
        "frame": "Przyciski okien", "frame_theme": "Z motywu", "frame_plain": "Zwykłe",
        "theme_note": "Ekrany logowania i ładowania zmieniają się razem z motywem. W programach KDE przyciski zmieniają kolor, a nie kształt.",
        "t_trench": "Trench", "t_trench_d": "Fiolet, zwykłe przyciski okien (domyślny)",
        "t_lagoon": "Lagoon", "t_lagoon_d": "Turkus, okrągłe przyciski okien",
        "t_coral": "Coral", "t_coral_d": "Koral, trzy kropki po lewej",
        "t_basalt": "Basalt", "t_basalt_d": "Grafit, kanciaste okna, czerwony przycisk zamykania",
        "p_layout": "Układ", "p_layout_sub": "Wybierz, jak ma wyglądać panel. Programy i pliki zostają bez zmian.",
        "p_colors": "Kolory", "p_colors_sub": "Tryb ciemny albo jasny i kolor akcentu przycisków i zaznaczeń.",
        "p_wall": "Tapeta", "p_wall_sub": "Kliknij obrazek, a potem Zastosuj. Tapety OrkaLinux same zmieniają się na jasne i ciemne.",
        "p_fx": "Efekty", "p_fx_sub": "Animacje okien i to, jak szybko wszystko się rusza.",
        "p_login": "Logowanie", "p_login_sub": "Jak wygląda ekran, na którym wpisujesz hasło. Zmiana zapyta o hasło.",
        "p_boot": "Uruchamianie", "p_boot_sub": "To, co widać, gdy komputer się włącza. Zmiana trwa chwilę w terminalu.",
        "lg_tide": "Przypływ", "lg_tide_d": "Wielki zegar, logowanie w jednym pasku na dole (domyślny)",
        "lg_trench": "Głębina", "lg_trench_d": "Zegar i logowanie w samym środku tapety",
        "lg_wave": "Fala", "lg_wave_d": "Duże logo na środku, płynnie przechodzi w ekran ładowania",
        "lg_terminal": "Terminal", "lg_terminal_d": "Wygląda jak konsola, ze skrótami F1-F12",
        "lg_breeze": "Plasma", "lg_breeze_d": "Standardowy ekran KDE z tapetą OrkaLinux",
        "lg_glass": "Szkło", "lg_glass_d": "Duży zegar u góry, matowe pole hasła na środku",
        "lg_side": "Panel z boku", "lg_side_d": "Zegar i logowanie na ciemnym panelu, tapeta po prawej",
        "bt_fill": "Napełnianie", "bt_fill_d": "Logo napełnia się razem ze startem komputera (domyślny)",
        "splash": "Ekran ładowania po zalogowaniu",
        "splash_d": "To, co widać po wpisaniu hasła, zanim pojawi się pulpit.",
        "sp_fill": "Napełnianie",
        "sp_fill_d": "Logo napełnia się wodą (domyślny)",
        "sp_surfacing": "Wynurzenie",
        "sp_surfacing_d": "Logo wypływa z wody, a linia wody pokazuje postęp",
        "bt_text": "Tekst", "bt_text_d": "Bez ekranu startowego - komunikaty startu jak w Archu",
        "in_use": "Używany", "picked": "Wybrany",
        "todo": "Jeszcze nie zastosowane", "undo": "Cofnij", "preview": "Podgląd", "preview_hint": "Kliknij albo naciśnij Esc, żeby zamknąć", "busy": "Dokończ w oknie terminala",
        "bt_surfacing": "Wynurzenie", "bt_surfacing_d": "Logo wypływa z wody podczas startu komputera",
        "login_note": "Zobaczysz go po wylogowaniu albo restarcie. Blokada ekranu (Meta+L) to osobny ekran Plasmy.",
        "by": "autor: {a}",
        "l_plasma": "Plasma", "l_plasma_d": "Zwykły pasek KDE (domyślny)",
        "l_archipelago": "Archipelag", "l_archipelago_d": "Trzy wyspy: menu, programy, zegar",
        "l_horizon": "Horyzont", "l_horizon_d": "Pasek na całą szerokość, wszystko na środku",
        "l_harbor": "Zatoka", "l_harbor_d": "Cienki pasek z menu u góry i dok na dole",
        "l_anchor": "Kotwica", "l_anchor_d": "Klasyczny, z nazwami otwartych okien",
        "l_mast": "Maszt", "l_mast_d": "Pionowy pasek z lewej, dobry na szerokie ekrany",
        "layout_q": "Zmienić układ panelu?", "layout_q2": "Obecne panele (i widżety na nich) zostaną podmienione. Ikony na pulpicie i pliki zostają.",
        "change": "Zmień",
        "dark": "Ciemny", "light": "Jasny", "mode": "Tryb",
        "accent": "Kolor akcentu", "accent_auto": "Z tapety", "accent_theme": "Z motywu",
        "lock_too": "Ustaw też na ekranie blokady", "own_wall": "Wybierz własny obrazek...",
        "on_title": "Więcej tapet", "on_text": "Slajdy z instalatora i starsze tapety, prosto ze strony OrkaLinux na GitHubie. Jedna to najwyżej 3 MB.",
        "on_show": "Pokaż", "on_load": "Wczytuję listę...",
        "on_get": "Pobierz", "on_use": "Wybierz",
        "on_del": "Usuń", "on_del_q": "Usunąć {n}?",
        "on_del_q2": "Możesz ją w każdej chwili pobrać jeszcze raz.", "on_sys": "Jest w systemie",
        "on_off": "Nie mogę połączyć się z GitHubem. Sprawdź internet.", "on_bad": "Nie da się teraz odczytać listy tapet. Spróbuj później.",
        "on_again": "Spróbuj ponownie", "on_fail": "Nie udało się pobrać: {n}",
        "on_fail2": "Nic się nie zapisało. Sprawdź internet i wolne miejsce, a potem spróbuj jeszcze raz.",
        "pick_image": "Wybierz tapetę", "images": "Obrazki",
        "fx_wobbly": "Galaretkowe okna", "fx_wobbly_d": "Okna falują jak galaretka, kiedy je przeciągasz",
        "fx_lamp": "Magiczna lampa", "fx_lamp_d": "Zminimalizowane okna wsysają się w panel",
        "fx_blur": "Rozmycie za przezroczystymi oknami", "fx_blur_d": "Panel, menu i kitty wyglądają jak matowe szkło",
        "fx_move": "Przezroczyste okna przy przesuwaniu", "fx_move_d": "Przeciągane okno robi się lekko przezroczyste",
        "speed": "Szybkość animacji", "s_off": "Wyłączone", "s_fast": "Szybko", "s_normal": "Normalnie", "s_slow": "Wolno",
        "failed": "Nie udało się.", "failed_plasma": "Plasma nie odpowiada. Czy pulpit działa?",
        "txt_level": "Komunikaty w trybie Tekst",
        "txt_level_d": "Cicho - tylko napisy OrkaLinux. Status - linijki [ OK ] od systemd. Wszystko - pełny log jądra, przydaje się, gdy coś nie działa. Wybranie któregoś przełącza też start na Tekst.",
        "tl_quiet": "Cicho",
        "tl_status": "Status",
        "tl_all": "Wszystko",
        "grub_bg": "Tło menu startowego",
        "grub_bg_d": "Obrazek za menu GRUB-a, w którym wybierasz OrkaLinux albo Recovery. Domyślnie jest czarne.",
        "grub_pick": "Wybierz obrazek...",
        "grub_reset": "Wróć do czarnego",
        "pick_grub": "Wybierz tło menu startowego",
        "grub_none": "Ten komputer startuje przez systemd-boot, który nie umie pokazać tła. Działa to tylko z GRUB-em.",
        "grub_bad": "Nie da się otworzyć tego obrazka.",
    },
    "de": {
        "title": "OrkaLinux Aussehen", "subtitle": "Dein Desktop mit ein paar Klicks",
        "p_themes": "Designs", "p_themes_sub": "Ein Klick ändert Farben, Hintergrund und Fensterknöpfe. Die Leiste bleibt, wie sie ist.",
        "theme": "Design", "theme_wall": "Passender Hintergrund zum Design", "theme_frame": "Fensterknöpfe aus dem Design",
        "theme_boot": "Startbildschirm in denselben Farben (fragt nach deinem Passwort, dauert etwa eine Minute)",
        "frame": "Fensterknöpfe", "frame_theme": "Aus dem Design", "frame_plain": "Standard",
        "theme_note": "Anmelde- und Ladebildschirm ändern sich zusammen mit dem Design. In KDE-Programmen ändern Knöpfe die Farbe, nicht die Form.",
        "t_trench": "Trench", "t_trench_d": "Violett, normale Fensterknöpfe (Standard)",
        "t_lagoon": "Lagoon", "t_lagoon_d": "Türkis, runde Fensterknöpfe",
        "t_coral": "Coral", "t_coral_d": "Koralle, drei Punkte links",
        "t_basalt": "Basalt", "t_basalt_d": "Graphit, eckige Fenster, roter Schließen-Knopf",
        "p_layout": "Layout", "p_layout_sub": "Wähle, wie die Leiste aussieht. Programme und Dateien bleiben, wie sie sind.",
        "p_colors": "Farben", "p_colors_sub": "Dunkler oder heller Modus und die Akzentfarbe.",
        "p_wall": "Hintergrund", "p_wall_sub": "Klicke auf ein Bild, dann auf Anwenden. Die OrkaLinux-Bilder wechseln selbst zwischen hell und dunkel.",
        "p_fx": "Effekte", "p_fx_sub": "Fensteranimationen und wie schnell sich alles bewegt.",
        "p_login": "Anmeldung", "p_login_sub": "Wie der Bildschirm aussieht, auf dem du dein Passwort eingibst. Zum Ändern brauchst du dein Passwort.",
        "p_boot": "Start", "p_boot_sub": "Was du beim Hochfahren siehst. Das Ändern dauert im Terminal eine Minute.",
        "lg_tide": "Flut", "lg_tide_d": "Riesige Uhr, Anmeldung in einer Leiste unten (Standard)",
        "lg_trench": "Tiefe", "lg_trench_d": "Uhr und Anmeldung mitten im Hintergrundbild",
        "lg_wave": "Welle", "lg_wave_d": "Großes Logo in der Mitte, geht fließend in den Ladebildschirm über",
        "lg_terminal": "Terminal", "lg_terminal_d": "Sieht aus wie eine Konsole, mit F1-F12",
        "lg_breeze": "Plasma", "lg_breeze_d": "Der Standard von KDE mit OrkaLinux-Hintergrund",
        "lg_glass": "Glas", "lg_glass_d": "Große Uhr oben, mattes Passwortfeld in der Mitte",
        "lg_side": "Seitenleiste", "lg_side_d": "Uhr und Anmeldung auf einer dunklen Leiste, Hintergrund rechts",
        "bt_fill": "Füllen", "bt_fill_d": "Das Logo füllt sich, während der Computer startet (Standard)",
        "splash": "Ladebildschirm nach der Anmeldung",
        "splash_d": "Was du nach der Passworteingabe siehst, bis der Desktop bereit ist.",
        "sp_fill": "Füllen",
        "sp_fill_d": "Das Logo füllt sich mit Wasser (Standard)",
        "sp_surfacing": "Auftauchen",
        "sp_surfacing_d": "Das Logo steigt aus dem Wasser, die Wasserlinie zeigt den Fortschritt",
        "bt_text": "Text", "bt_text_d": "Kein Startbildschirm - Startmeldungen wie bei Arch",
        "in_use": "Aktiv", "picked": "Gewählt",
        "todo": "Noch nicht angewendet", "undo": "Verwerfen", "preview": "Vorschau", "preview_hint": "Klicken oder Esc drücken zum Schließen", "busy": "Mach im Terminalfenster weiter",
        "bt_surfacing": "Auftauchen", "bt_surfacing_d": "Das Logo steigt aus dem Wasser, während der Computer startet",
        "login_note": "Du siehst ihn nach dem Abmelden oder Neustart. Die Bildschirmsperre (Meta+L) ist ein eigener Plasma-Bildschirm.",
        "by": "von {a}",
        "l_plasma": "Plasma", "l_plasma_d": "Die normale KDE-Leiste (Standard)",
        "l_archipelago": "Archipel", "l_archipelago_d": "Drei Inseln: Menü, Programme, Uhr",
        "l_horizon": "Horizont", "l_horizon_d": "Leiste über die ganze Breite, alles in der Mitte",
        "l_harbor": "Hafen", "l_harbor_d": "Schmale Leiste mit Menüs oben und ein Dock",
        "l_anchor": "Anker", "l_anchor_d": "Klassisch, mit Namen der offenen Fenster",
        "l_mast": "Mast", "l_mast_d": "Senkrechte Leiste links, gut für breite Bildschirme",
        "layout_q": "Leisten-Layout ändern?", "layout_q2": "Die aktuellen Leisten (und Widgets darauf) werden ersetzt. Desktop-Symbole und Dateien bleiben.",
        "change": "Ändern",
        "dark": "Dunkel", "light": "Hell", "mode": "Modus",
        "accent": "Akzentfarbe", "accent_auto": "Aus dem Hintergrund", "accent_theme": "Aus dem Design",
        "lock_too": "Auch für den Sperrbildschirm", "own_wall": "Eigenes Bild wählen...",
        "on_title": "Mehr Hintergründe", "on_text": "Bilder aus dem Installer und ältere Hintergründe, direkt von der OrkaLinux-Seite auf GitHub. Jeweils höchstens 3 MB groß.",
        "on_show": "Anzeigen", "on_load": "Liste wird geladen...",
        "on_get": "Laden", "on_use": "Auswählen",
        "on_del": "Löschen", "on_del_q": "{n} löschen?",
        "on_del_q2": "Du kannst ihn jederzeit wieder herunterladen.", "on_sys": "Im System",
        "on_off": "GitHub ist nicht erreichbar. Prüfe die Internetverbindung.", "on_bad": "Die Liste kann gerade nicht gelesen werden. Versuch es später noch einmal.",
        "on_again": "Noch einmal", "on_fail": "Download fehlgeschlagen: {n}",
        "on_fail2": "Es wurde nichts gespeichert. Prüfe Internet und freien Speicherplatz und versuch es noch einmal.",
        "pick_image": "Hintergrundbild wählen", "images": "Bilder",
        "fx_wobbly": "Wabbelnde Fenster", "fx_wobbly_d": "Fenster wackeln beim Ziehen wie Wackelpudding",
        "fx_lamp": "Wunderlampe", "fx_lamp_d": "Minimierte Fenster werden in die Leiste gesaugt",
        "fx_blur": "Unschärfe hinter transparenten Fenstern", "fx_blur_d": "Leiste, Menüs und kitty wie Milchglas",
        "fx_move": "Durchsichtige Fenster beim Verschieben", "fx_move_d": "Ein gezogenes Fenster wird leicht durchsichtig",
        "speed": "Animationstempo", "s_off": "Aus", "s_fast": "Schnell", "s_normal": "Normal", "s_slow": "Langsam",
        "failed": "Das hat nicht geklappt.", "failed_plasma": "Plasma antwortet nicht. Läuft der Desktop?",
        "txt_level": "Meldungen im Textmodus",
        "txt_level_d": "Ruhig - nur die OrkaLinux-Meldungen. Status - die [ OK ]-Zeilen von systemd. Alles - das ganze Kernel-Log, praktisch wenn etwas nicht klappt. Eine Auswahl schaltet den Start auch auf Text.",
        "tl_quiet": "Ruhig",
        "tl_status": "Status",
        "tl_all": "Alles",
        "grub_bg": "Hintergrund des Startmenüs",
        "grub_bg_d": "Ein Bild hinter dem GRUB-Menü, in dem du OrkaLinux oder Recovery wählst. Standardmäßig schwarz.",
        "grub_pick": "Bild wählen...",
        "grub_reset": "Zurück zu Schwarz",
        "pick_grub": "Hintergrund des Startmenüs wählen",
        "grub_none": "Dieser Computer startet mit systemd-boot, das keinen Hintergrund anzeigen kann. Das geht nur mit GRUB.",
        "grub_bad": "Dieses Bild lässt sich nicht öffnen.",
    },
    "fr": {
        "title": "Apparence OrkaLinux", "subtitle": "Ton bureau à ton goût en quelques clics",
        "p_themes": "Thèmes", "p_themes_sub": "Un clic change les couleurs, le fond d'écran et les boutons des fenêtres. Le panneau ne change pas.",
        "theme": "Thème", "theme_wall": "Fond d'écran assorti au thème", "theme_frame": "Boutons de fenêtre du thème",
        "theme_boot": "Écran de démarrage aux mêmes couleurs (demande ton mot de passe, environ une minute)",
        "frame": "Boutons de fenêtre", "frame_theme": "Du thème", "frame_plain": "Standard",
        "theme_note": "Les écrans de connexion et de chargement suivent le thème. Dans les applis KDE, les boutons changent de couleur, pas de forme.",
        "t_trench": "Trench", "t_trench_d": "Violet, boutons de fenêtre habituels (par défaut)",
        "t_lagoon": "Lagoon", "t_lagoon_d": "Turquoise, boutons de fenêtre ronds",
        "t_coral": "Coral", "t_coral_d": "Corail, trois points à gauche",
        "t_basalt": "Basalt", "t_basalt_d": "Graphite, fenêtres carrées, bouton de fermeture rouge",
        "p_layout": "Disposition", "p_layout_sub": "Choisis l'allure du panneau. Tes applis et fichiers ne bougent pas.",
        "p_colors": "Couleurs", "p_colors_sub": "Mode sombre ou clair et couleur d'accent.",
        "p_wall": "Fond d'écran", "p_wall_sub": "Clique sur une image, puis sur Appliquer. Ceux d'OrkaLinux passent tout seuls du clair au sombre.",
        "p_fx": "Effets", "p_fx_sub": "Animations des fenêtres et vitesse.",
        "p_login": "Connexion", "p_login_sub": "L'écran où tu tapes ton mot de passe. Le changer demande ton mot de passe.",
        "p_boot": "Démarrage", "p_boot_sub": "Ce que tu vois quand l'ordinateur démarre. Le changement prend une minute dans le terminal.",
        "lg_tide": "Marée", "lg_tide_d": "Une horloge géante, connexion dans une barre en bas (par défaut)",
        "lg_trench": "Abysse", "lg_trench_d": "Horloge et connexion au cœur du fond d'écran",
        "lg_wave": "Vague", "lg_wave_d": "Grand logo au centre, enchaîne avec l'écran de chargement",
        "lg_terminal": "Terminal", "lg_terminal_d": "Ressemble à une console, avec F1-F12",
        "lg_breeze": "Plasma", "lg_breeze_d": "L'écran standard de KDE avec le fond OrkaLinux",
        "lg_glass": "Verre", "lg_glass_d": "Grande horloge en haut, champ de mot de passe givré au centre",
        "lg_side": "Panneau latéral", "lg_side_d": "Horloge et connexion sur un panneau sombre, fond à droite",
        "bt_fill": "Remplissage", "bt_fill_d": "Le logo se remplit pendant le démarrage (par défaut)",
        "splash": "Écran de chargement après la connexion",
        "splash_d": "Ce que tu vois après le mot de passe, jusqu'à ce que le bureau soit prêt.",
        "sp_fill": "Remplissage",
        "sp_fill_d": "Le logo se remplit d'eau (par défaut)",
        "sp_surfacing": "Émergence",
        "sp_surfacing_d": "Le logo sort de l'eau, la ligne d'eau montre la progression",
        "bt_text": "Texte", "bt_text_d": "Sans écran de démarrage - messages comme sous Arch",
        "in_use": "Utilisé", "picked": "Choisi",
        "todo": "Pas encore appliqué", "undo": "Annuler", "preview": "Aperçu", "preview_hint": "Clique ou appuie sur Échap pour fermer", "busy": "Termine dans la fenêtre du terminal",
        "bt_surfacing": "Émergence", "bt_surfacing_d": "Le logo sort de l'eau pendant le démarrage",
        "login_note": "Tu le verras après déconnexion ou redémarrage. Le verrouillage (Meta+L) est un écran Plasma à part.",
        "by": "par {a}",
        "l_plasma": "Plasma", "l_plasma_d": "La barre KDE standard (par défaut)",
        "l_archipelago": "Archipel", "l_archipelago_d": "Trois îles : menu, applis, horloge",
        "l_horizon": "Horizon", "l_horizon_d": "Barre pleine largeur, tout au centre",
        "l_harbor": "Port", "l_harbor_d": "Fine barre de menus en haut et un dock",
        "l_anchor": "Ancre", "l_anchor_d": "Classique, avec le nom des fenêtres",
        "l_mast": "Mât", "l_mast_d": "Barre verticale à gauche, idéale sur écran large",
        "layout_q": "Changer la disposition ?", "layout_q2": "Les panneaux actuels (et leurs widgets) seront remplacés. Les icônes du bureau et les fichiers restent.",
        "change": "Changer",
        "dark": "Sombre", "light": "Clair", "mode": "Mode",
        "accent": "Couleur d'accent", "accent_auto": "Depuis le fond d'écran", "accent_theme": "Depuis le thème",
        "lock_too": "Aussi sur l'écran de verrouillage", "own_wall": "Choisir ma propre image...",
        "on_title": "Plus de fonds d'écran", "on_text": "Les images de l'installateur et d'anciens fonds, directement depuis la page OrkaLinux sur GitHub. 3 Mo au maximum chacun.",
        "on_show": "Afficher", "on_load": "Chargement de la liste...",
        "on_get": "Télécharger", "on_use": "Choisir",
        "on_del": "Supprimer", "on_del_q": "Supprimer {n} ?",
        "on_del_q2": "Tu peux le télécharger à nouveau quand tu veux.", "on_sys": "Dans le système",
        "on_off": "Impossible de joindre GitHub. Vérifie la connexion internet.", "on_bad": "La liste est illisible pour le moment. Réessaie plus tard.",
        "on_again": "Réessayer", "on_fail": "Échec du téléchargement : {n}",
        "on_fail2": "Rien n'a été enregistré. Vérifie internet et l'espace libre, puis réessaie.",
        "pick_image": "Choisir un fond d'écran", "images": "Images",
        "fx_wobbly": "Fenêtres en gelée", "fx_wobbly_d": "Les fenêtres ondulent quand tu les déplaces",
        "fx_lamp": "Lampe magique", "fx_lamp_d": "Les fenêtres réduites sont aspirées dans le panneau",
        "fx_blur": "Flou derrière les fenêtres transparentes", "fx_blur_d": "Panneau, menus et kitty en verre dépoli",
        "fx_move": "Fenêtres transparentes pendant le déplacement", "fx_move_d": "Une fenêtre déplacée devient un peu transparente",
        "speed": "Vitesse des animations", "s_off": "Désactivées", "s_fast": "Rapide", "s_normal": "Normale", "s_slow": "Lente",
        "failed": "Ça n'a pas marché.", "failed_plasma": "Plasma ne répond pas. Le bureau tourne-t-il ?",
        "txt_level": "Messages en mode Texte",
        "txt_level_d": "Discret - seulement les messages OrkaLinux. Statut - les lignes [ OK ] de systemd. Tout - le journal complet du noyau, pratique quand quelque chose ne marche pas. En choisir un passe aussi le démarrage en Texte.",
        "tl_quiet": "Discret",
        "tl_status": "Statut",
        "tl_all": "Tout",
        "grub_bg": "Fond du menu de démarrage",
        "grub_bg_d": "Une image derrière le menu GRUB, où tu choisis OrkaLinux ou Recovery. Noir par défaut.",
        "grub_pick": "Choisir une image...",
        "grub_reset": "Revenir au noir",
        "pick_grub": "Choisir le fond du menu de démarrage",
        "grub_none": "Cet ordinateur démarre avec systemd-boot, qui ne sait pas afficher de fond. Ça ne marche qu'avec GRUB.",
        "grub_bad": "Impossible d'ouvrir cette image.",
    },
}

LAUNCHERS = [
    "org.kde.dolphin.desktop",
    "firefox.desktop",
    "discord.desktop",
    "kitty.desktop",
    "com.spotify.Client.desktop",
]

JS_COMMON = """
var launchers = [];
var wanted = %s;
for (var w = 0; w < wanted.length; w++) {
    if (applicationExists(wanted[w])) { launchers.push("applications:" + wanted[w]); }
}
var old = panels();
for (var i = 0; i < old.length; i++) { old[i].remove(); }
function startMenu(panel) {
    var menu = panel.addWidget("org.kde.plasma.kickoff");
    menu.currentConfigGroup = ["General"];
    menu.writeConfig("icon", "orka-start");
    menu.writeConfig("primaryActions", 2);
    menu.writeConfig("systemFavorites", ["reboot", "shutdown"]);
    return menu;
}
function search(panel) {
    // lupa z wyszukiwarką Plasmy (milou); bez niej menu i tak szuka po wpisaniu
    if (typeof knownWidgetTypes === "undefined" || knownWidgetTypes.indexOf("org.kde.milou") >= 0) {
        panel.addWidget("org.kde.milou");
    }
}
function tasks(panel, plugin, fill) {
    var t = panel.addWidget(plugin);
    t.currentConfigGroup = ["General"];
    t.writeConfig("launchers", launchers);
    if (fill === false) { t.writeConfig("fill", false); }
    return t;
}
""" % json.dumps(LAUNCHERS)

LAYOUTS = {
    "plasma": """
var p = new Panel;
p.location = "bottom";
p.height = 2 * Math.floor(gridUnit * 2.5 / 2);
p.floating = true;
p.lengthMode = "fill";
startMenu(p);
p.addWidget("org.kde.plasma.pager");
tasks(p, "org.kde.plasma.icontasks");
p.addWidget("org.kde.plasma.marginsseparator");
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
p.addWidget("org.kde.plasma.showdesktop");
""",
    "archipelago": """
function island(side) {
    var p = new Panel;
    p.location = "bottom";
    p.height = 2 * Math.floor(gridUnit * 2.7 / 2);
    p.alignment = side;
    p.lengthMode = "fit";
    p.floating = true;
    // Zwykły panel rezerwuje sobie krawędź i na Waylandzie wypycha następne w górę
    // (robiły się schodki). Taki, który ustępuje oknom, niczego nie rezerwuje.
    p.hiding = "dodgewindows";
    return p;
}
var left = island("left");
startMenu(left);
search(left);
var middle = island("center");
tasks(middle, "org.kde.plasma.icontasks", false);
var right = island("right");
right.addWidget("org.kde.plasma.systemtray");
right.addWidget("org.kde.plasma.digitalclock");
""",
    "horizon": """
var p = new Panel;
p.location = "bottom";
p.height = 2 * Math.floor(gridUnit * 2.4 / 2);
p.floating = false;
p.lengthMode = "fill";
p.addWidget("org.kde.plasma.panelspacer");
startMenu(p);
search(p);
tasks(p, "org.kde.plasma.icontasks", false);
p.addWidget("org.kde.plasma.panelspacer");
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
p.addWidget("org.kde.plasma.showdesktop");
""",
    "harbor": """
var top = new Panel;
top.location = "top";
top.height = 2 * Math.floor(gridUnit * 1.7 / 2);
top.floating = false;
top.lengthMode = "fill";
startMenu(top);
top.addWidget("org.kde.plasma.appmenu");
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.systemtray");
top.addWidget("org.kde.plasma.digitalclock");
var dock = new Panel;
dock.location = "bottom";
dock.height = 2 * Math.floor(gridUnit * 3.4 / 2);
dock.alignment = "center";
dock.lengthMode = "fit";
dock.floating = true;
dock.hiding = "dodgewindows";
tasks(dock, "org.kde.plasma.icontasks", false);
""",
    "anchor": """
var p = new Panel;
p.location = "bottom";
p.height = 2 * Math.floor(gridUnit * 2.2 / 2);
p.floating = false;
p.lengthMode = "fill";
startMenu(p).writeConfig("menuLabel", "Menu");
tasks(p, "org.kde.plasma.taskmanager");
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
p.addWidget("org.kde.plasma.showdesktop");
""",
    "mast": """
var p = new Panel;
p.location = "left";
p.height = 2 * Math.floor(gridUnit * 3 / 2);
p.floating = true;
p.lengthMode = "fill";
startMenu(p);
tasks(p, "org.kde.plasma.icontasks");
p.addWidget("org.kde.plasma.marginsseparator");
p.addWidget("org.kde.plasma.systemtray");
p.addWidget("org.kde.plasma.digitalclock");
""",
}

ORDER = ("theme", "mode", "accent", "frame", "wall", "layout", "login", "boot", "splash", "grub")
PAGE_OF = {"theme": "themes", "layout": "layout", "wall": "wall", "login": "login", "boot": "boot", "splash": "boot", "grub": "boot"}

ACCENTS = ["#4f58f0", "#18b4e0", "#8a4dff", "#e0559a", "#ff5c7a", "#ff9a3d", "#ffc857", "#3ddc97"]

SPEEDS = [0.0, 0.5, 1.0, 2.0]


DEFAULT_WALL = "/usr/share/desktop-base/orkalinux-theme/wallpaper"
PREVIEWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")
LARGE = os.path.join(PREVIEWS, "large")
_pictures = {}


def picture(path):
    if path not in _pictures:
        try:
            _pictures[path] = GdkPixbuf.Pixbuf.new_from_file(path)
        except GLib.Error:
            _pictures[path] = None
    return _pictures[path]


def draw_picture(path, cr, w, h, r=10):
    pix = picture(path)
    if pix is None:
        return False
    rounded(cr, 0, 0, w, h, r)
    cr.clip()
    scale = max(w / pix.get_width(), h / pix.get_height())
    cr.translate((w - pix.get_width() * scale) / 2, (h - pix.get_height() * scale) / 2)
    cr.scale(scale, scale)
    Gdk.cairo_set_source_pixbuf(cr, pix, 0, 0)
    cr.paint()
    return True


def put(cr, path, x, y, w, h, alpha=1.0):
    k = cr.get_target().get_device_scale()[0]
    key = (path, max(1, round(w * k)), max(1, round(h * k)))
    if key not in _pictures:
        pix = picture(path)
        _pictures[key] = pix and pix.scale_simple(key[1], key[2], GdkPixbuf.InterpType.BILINEAR)
    pix = _pictures[key]
    if pix is None:
        return
    cr.save()
    cr.translate(x, y)
    cr.scale(w / key[1], h / key[2])
    Gdk.cairo_set_source_pixbuf(cr, pix, 0, 0)
    cr.paint_with_alpha(alpha)
    cr.restore()


def theme_picture(name, dark):
    return "theme-%s%s.jpg" % (name, "" if dark else "-light")


def look_end(theme, dark=True):
    """Końcówka nazwy obrazka w danym wyglądzie: "", "-light", "-coral" albo "-coral-light"."""
    return ("" if theme == "trench" else "-" + theme) + ("" if dark else "-light")


def keep_ratio(area, ratio=9 / 16, width=240):
    def resize(_area, rect):
        height = int(rect.width * ratio)
        if area.get_size_request()[1] != height:
            GLib.idle_add(area.set_size_request, width, height)
    area.set_size_request(width, width)
    area.connect("size-allocate", resize)


HELPER = "/usr/sbin/orka-wyglad-helper"
SDDM_CONF = "/etc/sddm.conf.d/orkalinux.conf"
LOGIN_THEMES = [("orkalinux-tide", "lg_tide"), ("orkalinux-trench", "lg_trench"),
                ("orkalinux-glass", "lg_glass"), ("orkalinux-side", "lg_side"),
                ("orkalinux-wave", "lg_wave"), ("orkalinux-terminal", "lg_terminal")]
BOOT_THEMES = [("orkalinux-fill", "bt_fill"), ("orkalinux-surfacing", "bt_surfacing"), ("text", "bt_text")]
BOOT_DIR = "/usr/share/plymouth/themes/"
SPLASH_DIR = "/usr/share/plasma/look-and-feel/%s/contents/splash/images/"
SPLASHES = [(orka.SPLASH_DEFAULT, "sp_fill"), (orka.SPLASH_SURFACING, "sp_surfacing")]


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -1.5708, 0)
    cr.arc(x + w - r, y + h - r, r, 0, 1.5708)
    cr.arc(x + r, y + h - r, r, 1.5708, 3.1416)
    cr.arc(x + r, y + r, r, 3.1416, 4.7124)
    cr.close_path()


BOOT_BG = {"orkalinux-fill": ((0.016, 0.020, 0.102), (0.043, 0.063, 0.322)),
           "orkalinux-surfacing": ((0.008, 0.012, 0.059), (0.061, 0.098, 0.435))}
SKY = {True: ((0, "#02030f"), (0.593, "#0a1048"), (0.594, "#0b1150"), (0.8, "#050828"), (1, "#02030f")),
       False: ((0, "#ffffff"), (0.593, "#d3d9ff"), (0.594, "#c2caff"), (0.8, "#e2e6ff"), (1, "#f8f9ff"))}
WATERLINE = 0.593


def gradient(cr, w, h, stops, r):
    import cairo
    rounded(cr, 0, 0, w, h, r)
    cr.clip()
    bg = cairo.LinearGradient(0, 0, 0, h)
    for at, rgb in stops:
        bg.add_color_stop_rgb(at, *rgb)
    cr.set_source(bg)
    cr.paint()


def themed_hex(color, theme, dark):
    return orkatheme.shift([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)], theme, lift=dark)


def draw_login_preview(kind, cr, w, h, look, full=False):
    name = "login-%s%s.jpg" % (kind, look_end(*look))
    if full and draw_picture(os.path.join(LARGE, name), cr, w, h, 0):
        return
    if not draw_picture(os.path.join(PREVIEWS, name), cr, w, h):
        gradient(cr, w, h, enumerate(BOOT_BG["orkalinux-fill"]), 10)


def draw_fill(cr, w, h, empty, filled, p, size, t=None):
    pix = picture(empty)
    if pix is None:
        return
    width = size * pix.get_width() / pix.get_height()
    x, y = (w - width) / 2, h * 0.46 - size / 2
    put(cr, empty, x, y, width, size)
    wave = 0 if t is None else size * 0.03 * min(1, (1 - p) * 6)
    cr.move_to(x, y + size)
    for i in range(33):
        cr.line_to(x + width * i / 32, y + size * (1 - p) + wave * math.sin(i / 3.2 + (t or 0) * 2.4))
    cr.line_to(x + width, y + size)
    cr.close_path()
    cr.clip()
    put(cr, filled, x, y, width, size)


def draw_surfacing(cr, w, h, p, s, logo, rise, glow, alpha, line):
    """Logo wypływa z wody. s: ile miejsca zajmuje tu piksel prawdziwego ekranu 1080p,
    rise: z jakiej głębokości, glow: (obrazek, wysokość), line: kolor linii wody."""
    import cairo
    pix = picture(logo)
    if pix is None:
        return
    water = h * WATERLINE
    size = 210 * s
    width = size * pix.get_width() / pix.get_height()
    x, y = (w - width) / 2, water - (24 - (1 - p) * rise) * s - size
    cr.save()
    cr.rectangle(0, 0, w, water)
    cr.clip()
    put(cr, glow[0], w / 2 - 620 * s, water - 320 * s, 1240 * s, glow[1] * s, alpha)
    put(cr, logo, x, y, width, size)
    cr.restore()
    cr.save()
    cr.rectangle(0, water, w, h - water)
    cr.clip()
    cr.translate(0, 2 * water)
    cr.scale(1, -1)
    put(cr, logo, x, y, width, size, 0.22)
    cr.restore()
    half = 330 * s * p
    if half < 1:
        return
    shine = cairo.LinearGradient(w / 2 - half, 0, w / 2 + half, 0)
    for at, a in ((0, 0), (0.2, 1), (0.8, 1), (1, 0)):
        shine.add_color_stop_rgba(at, *line, a)
    cr.set_source(shine)
    cr.rectangle(w / 2 - half, water - max(1, 1.5 * s), 2 * half, max(1.5, 3 * s))
    cr.fill()


def progress(t):
    return min(1.0, (t % 4.5) / 3.2)


def draw_splash_preview(kind, cr, w, h, t, look, full=False):
    theme, dark = look
    p, r, images = progress(t), 0 if full else 10, SPLASH_DIR % kind
    if kind == orka.SPLASH_DEFAULT:
        end = look_end(theme, dark)
        rounded(cr, 0, 0, w, h, r)
        cr.clip()
        size = max(w / 16, h / 9)
        put(cr, images + "background%s.jpg" % end, w / 2 - size * 8, h / 2 - size * 4.5, size * 16, size * 9)
        draw_fill(cr, w, h, images + "logo-dim%s.png" % end, images + "logo-full%s.png" % end, p,
                  h * (0.278 if full else 0.36), t)
        return
    gradient(cr, w, h, [(at, themed_hex(color, theme, dark)) for at, color in SKY[dark]], r)
    draw_surfacing(cr, w, h, p, h / 1080 * (1 if full else 1.7), images + "logo%s.png" % look_end(theme, dark), 180,
                   (images + "glow%s.png" % look_end(theme), 640),
                   0.35 + 0.4 * p if dark else 0.10 + 0.15 * p, themed_hex("#e4e0ff" if dark else "#4038e0", theme, dark))


BOOT_LOGO = [
    (r'                   ###        ', r''),
    (r'             ,,,   ### ,,     ', r''),
    (r'             ###,,#######     ', r''),
    (r'         ,,,##########""      ', r'   ____       __         __    _'),
    (r'   ,,,##########"  ###        ', r'  / __ \_____/ /______ _/ /   (_)___  __  ___  __'),
    (r'#######""""  ###   ###        ', r' / / / / ___/ //_/ __ `/ /   / / __ \/ / / / |/_/'),
    (r'"""",,,,,,,,,###,,,###,,,,,,  ', r'/ /_/ / /  / ,< / /_/ / /___/ / / / / /_/ />  <'),
    (r'    ########################  ', r'\____/_/  /_/|_|\__,_/_____/_/_/ /_/\__,_/_/|_|'),
    (r'    """""""""###"""###""""""  ', r''),
    (r'                   ###        ', r'  OrkaLinux @ORKA_VERSION@ "@ORKA_CODENAME@"  -  by _inc0gnit0'),
    (r'                   ###        ', r''),
]
BOOT_LINES = ["Started systemd-journald.service - Journal Service.",
              "Reached target local-fs.target - Local File Systems.",
              "Started NetworkManager.service - Network Manager.",
              "Started bluetooth.service - Bluetooth service.",
              "Started ufw.service - Uncomplicated firewall.",
              "Started power-profiles-daemon.service - Power Profiles daemon.",
              "Reached target graphical.target - Graphical Interface.",
              "Started sddm.service - Simple Desktop Display Manager."]


def draw_boot_preview(kind, cr, w, h, t, theme="trench", full=False):
    if kind != "text":
        folder = BOOT_DIR + orkatheme.boot(kind, theme) + "/"
        gradient(cr, w, h, [(at, orkatheme.shift(rgb, theme, lift=False)) for at, rgb in enumerate(BOOT_BG[kind])],
                 0 if full else 10)
        s = h / 1080 * (1 if full else 1.5)
        if kind == "orkalinux-fill":
            draw_fill(cr, w, h, folder + "fill-0.png", folder + "fill-30.png", progress(t), 420 * s)
            return
        put(cr, folder + "water.png", 0, h * WATERLINE, w, h - h * WATERLINE)
        draw_surfacing(cr, w, h, progress(t), s, folder + "logo.png", 240, (folder + "glow.png", 320),
                       0.35 + 0.65 * progress(t), themed_hex("#e4e0ff", theme, True))
        return
    import cairo
    rounded(cr, 0, 0, w, h, 0 if full else 10)
    cr.set_source_rgb(0, 0, 0)
    cr.fill_preserve()
    cr.clip()
    k = min(w / 960, h / 600) if full else min(w / 760, h / 446)
    cr.scale(k, k)
    options = cairo.FontOptions()
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    options.set_hint_style(cairo.HINT_STYLE_NONE)
    options.set_antialias(cairo.ANTIALIAS_GRAY)
    cr.set_font_options(options)

    def write(col, row, text, color, bold=False):
        cr.select_font_face("Monospace", cairo.FONT_SLANT_NORMAL,
                            cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(100)
        cr.set_font_size(900 / cr.text_extents("M" * 10).x_advance * 10)
        cr.set_source_rgb(*color)
        cr.move_to(18 + col * 9, 27 + row * 20)
        cr.show_text(text)

    white, grey, blue, green = (1, 1, 1), (0.80, 0.80, 0.80), (0.40, 0.40, 1), (0.25, 0.80, 0.40)
    for row, (mark, name) in enumerate(BOOT_LOGO):
        write(0, row, mark, blue, True)
        write(29, row, name, white, True)
    shown = int((t * 2.5) % (len(BOOT_LINES) + 4))
    for i, text in enumerate(BOOT_LINES[:shown]):
        write(0, 12 + i, "[", grey)
        write(3, 12 + i, "OK", green)
        write(7, 12 + i, "] " + text, grey)


def current_layout():
    """Który układ jest teraz na pulpicie. Poznaję po samych panelach, więc działa
    też wtedy, gdy ktoś zmienił je poza programem; własny układ = żaden."""
    out = orka.plasma_read("""
var all = [];
var ps = panels();
for (var i = 0; i < ps.length; i++) {
    var types = [];
    var ws = ps[i].widgets();
    for (var k = 0; k < ws.length; k++) { types.push(String(ws[k].type)); }
    all.push({edge: String(ps[i].location), fit: String(ps[i].lengthMode) !== "fill",
              floating: ps[i].floating === true, types: types});
}
print(JSON.stringify(all));
""")
    try:
        ps = json.loads(out)
    except (TypeError, ValueError):
        return None
    edges = sorted(p["edge"] for p in ps)
    if edges == ["bottom"] * 3 and all(p["fit"] for p in ps):
        return "archipelago"
    if edges == ["bottom", "top"]:
        return "harbor"
    if edges == ["left"]:
        return "mast"
    if edges == ["bottom"]:
        p = ps[0]
        if p["fit"]:
            return None
        if "org.kde.plasma.panelspacer" in p["types"]:
            return "horizon"
        if "org.kde.plasma.taskmanager" in p["types"]:
            return "anchor"
        if p["floating"] and "org.kde.plasma.icontasks" in p["types"]:
            return "plasma"
    return None


def current_wallpaper():
    out = orka.plasma_read("""
var d = desktops()[0];
d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
print(String(d.readConfig("Image")));
""")
    if out is None:
        return None
    path = out.strip().replace("file://", "", 1) or DEFAULT_WALL
    return os.path.realpath(path.split("/contents/")[0])


def current_accent():
    if orka.kread("kdeglobals", ["General"], "accentColorFromWallpaper", "false") == "true":
        return "auto"
    try:
        rgb = [int(x) for x in orka.kread("kdeglobals", ["General"], "AccentColor").split(",")[:3]]
        found = "#%02x%02x%02x" % tuple(rgb)
    except (ValueError, TypeError):
        return "theme"
    return next((color for color in ACCENTS if color.lower() == found), found)


def current_login_theme():
    try:
        with open(SDDM_CONF, encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("Current="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return "breeze"


def text_boot():
    for p in ("/etc/default/grub", "/etc/kernel/cmdline"):
        try:
            with open(p, encoding="utf-8") as f:
                for line in f:
                    if "plymouth.enable=0" in line and not line.lstrip().startswith("#"):
                        return True
        except OSError:
            pass
    return False


def current_text_level():
    if not text_boot():
        return None
    for p in ("/etc/default/grub", "/etc/kernel/cmdline"):
        try:
            with open(p, encoding="utf-8") as f:
                for line in f:
                    if line.lstrip().startswith("#") or "plymouth.enable=0" not in line:
                        continue
                    words = line.replace('"', " ").split()
                    if "quiet" in words and "systemd.show_status=true" in words:
                        return "status"
                    return "quiet" if "quiet" in words else "all"
        except OSError:
            pass
    return "all"


TEXT_LEVELS = ("quiet", "status", "all")
GRUB_BG_SIZE = (1920, 1080)


def current_boot_theme():
    if text_boot():
        return "text"
    try:
        with open("/etc/plymouth/plymouthd.conf", encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("Theme="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return "orkalinux"


def current_boot():
    name = current_boot_theme()
    if name == "text":
        return name, current_text_level(), None
    screen, color = orkatheme.boot_parts(name)
    return screen, None, color


def wallpaper_file(path):
    if not os.path.isdir(path):
        return path
    dark = os.path.join(path, "contents/images_dark")
    folder = dark if orka.is_dark_mode() and os.path.isdir(dark) else os.path.join(path, "contents/images")
    images = glob.glob(os.path.join(folder, "*"))
    return max(images, key=os.path.getsize) if images else path


def wallpaper_packages():
    lang = orka.system_lang()
    seen = set()
    found = []
    dirs = [DEFAULT_WALL] + sorted(glob.glob("/usr/share/wallpapers/*")) + sorted(glob.glob(online.FOLDER + "/*"))
    for path in dirs:
        real = os.path.realpath(path)
        if real in seen or not os.path.isdir(real):
            continue
        seen.add(real)
        name = os.path.basename(path)
        author = ""
        try:
            with open(os.path.join(real, "metadata.json"), encoding="utf-8") as f:
                plugin = json.load(f).get("KPlugin", {})
                name = plugin.get("Name[%s]" % lang, plugin.get("Name", name)).removesuffix(" OrkaLinux")
                authors = plugin.get("Authors") or []
                author = ", ".join(a.get("Name", "") for a in authors if a.get("Name"))
        except (OSError, ValueError, AttributeError):
            pass
        sub = "images_dark" if orka.is_dark_mode() and os.path.isdir(os.path.join(real, "contents/images_dark")) else "images"
        images = glob.glob(os.path.join(real, "contents", sub, "*"))
        if not images:
            continue

        def width(p):
            try:
                return int(os.path.basename(p).split("x")[0])
            except ValueError:
                return 99999
        found.append((real, name, author, min(images, key=width)))
    return found


class FullPreview(Gtk.Window):

    def __init__(self, parent, draw, hint):
        super().__init__(title=parent.get_title())
        self.set_transient_for(parent)
        self.set_modal(True)
        self.draw_it, self.hint = draw, hint
        self.start = None
        self.t = 0.0
        area = Gtk.DrawingArea()
        area.connect("draw", self.on_draw)
        area.add_tick_callback(self.on_tick)
        self.add(area)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.KEY_PRESS_MASK)
        self.connect("button-press-event", lambda *_: self.destroy() or True)
        self.connect("key-press-event", lambda *_: self.destroy() or True)
        self.set_default_size(1280, 720)
        self.fullscreen()
        self.show_all()

    def on_tick(self, area, clock):
        now = clock.get_frame_time() / 1_000_000
        if self.start is None:
            self.start = now
        self.t = now - self.start
        area.queue_draw()
        return GLib.SOURCE_CONTINUE

    def on_draw(self, area, cr):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        cr.set_source_rgb(0, 0, 0)
        cr.paint()
        cr.save()
        self.draw_it(cr, w, h, self.t)
        cr.restore()
        alpha = max(0.0, min(1.0, 5 - self.t))
        if alpha <= 0:
            return
        layout = area.create_pango_layout(self.hint)
        tw, th = layout.get_pixel_size()
        cr.translate((w - tw) / 2 - 18, h * 0.9 - th / 2 - 9)
        rounded(cr, 0, 0, tw + 36, th + 18, (th + 18) / 2)
        cr.set_source_rgba(0.03, 0.04, 0.12, 0.82 * alpha)
        cr.fill()
        cr.move_to(18, 9)
        cr.set_source_rgba(1, 1, 1, alpha)
        PangoCairo.show_layout(cr, layout)


class OrkaWyglad(orka.PagedWindow):
    def __init__(self):
        t = orka.Texts(TEXTS)
        super().__init__("orka-wyglad", t["title"], t["subtitle"], "orka-wyglad")
        self.t = t
        self.now = {"theme": orkatheme.current(), "frame": orka.theme_windows(), "layout": None, "mode": orka.is_dark_mode(),
                    "accent": current_accent(), "wall": current_wallpaper(),
                    "login": current_login_theme(), "boot": current_boot(), "splash": orka.current_splash(),
                    "grub": None}
        self.picks = {}
        self.boot_follows = self.now["boot"][2] not in (None, "trench") and self.now["boot"][2] == self.now["theme"]
        self.last_pick = None
        self.busy = False
        self.build_apply_bar()
        self.add_page("themes", self.t["p_themes"], "themes", self.page_themes(), self.t["p_themes_sub"])
        self.add_page("layout", self.t["p_layout"], "layout", self.page_layout(), self.t["p_layout_sub"])
        self.add_page("colors", self.t["p_colors"], "colors", self.page_colors(), self.t["p_colors_sub"])
        self.add_page("wall", self.t["p_wall"], "wall", self.page_wallpaper(), self.t["p_wall_sub"])
        self.add_page("fx", self.t["p_fx"], "fx", self.page_effects(), self.t["p_fx_sub"])
        self.add_page("login", self.t["p_login"], "login", self.page_login(), self.t["p_login_sub"])
        self.add_page("boot", self.t["p_boot"], "boot", self.page_boot(), self.t["p_boot_sub"])
        self.show_all()
        self.refresh_marks()
        if sys.argv[1:] == ["wall-online"]:
            self.show_page("wall")
            self.show_online(scroll=True)


    def build_apply_bar(self):
        self.apply_bar = Gtk.Revealer()
        self.apply_bar.set_transition_type(Gtk.RevealerTransitionType.SLIDE_UP)
        bar = Gtk.Box(spacing=10)
        bar.get_style_context().add_class("applybar")
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.set_valign(Gtk.Align.CENTER)
        self.todo_title = orka.label(self.t["todo"], "todo")
        self.todo_text = orka.label("", "todo-sub")
        self.todo_text.set_ellipsize(3)
        texts.pack_start(self.todo_title, False, False, 0)
        texts.pack_start(self.todo_text, False, False, 0)
        bar.pack_start(texts, True, True, 0)
        self.btn_preview = orka.button(self.t["preview"], "ghost", self.show_preview)
        self.btn_undo = orka.button(self.t["undo"], "ghost", self.undo_picks)
        self.btn_apply = orka.button(self.t["apply"], "primary", self.apply_picks)
        for b in (self.btn_preview, self.btn_undo, self.btn_apply):
            b.set_valign(Gtk.Align.CENTER)
            bar.pack_start(b, False, False, 0)
        self.apply_bar.add(bar)
        self.root_box.pack_end(self.apply_bar, False, False, 0)

    def chosen(self, key):
        return self.picks.get(key, self.now[key])

    def look(self):
        return self.chosen("theme") or "trench", self.chosen("mode")

    def pick(self, key, value):
        if self.busy:
            return
        self.drop_grub_file(key)
        if value == self.now[key]:
            self.picks.pop(key, None)
        else:
            self.picks[key] = value
            self.last_pick = key
        self.refresh_marks()

    def drop_grub_file(self, key="grub"):
        old = self.picks.get("grub")
        if key == "grub" and old and old != "reset":
            try:
                os.remove(old)
            except OSError:
                pass

    def undo_picks(self):
        self.drop_grub_file()
        self.picks.clear()
        self.refresh_marks()

    def pick_name(self, key, value):
        """Co pokazać na pasku, np. "Logowanie: Terminal"."""
        t = self.t
        if key == "theme":
            return t["theme"], t["t_" + value]
        if key == "frame":
            return t["frame"], t["frame_theme" if value else "frame_plain"]
        if key == "layout":
            return t["p_layout"], t["l_" + value]
        if key == "mode":
            return t["mode"], t["dark" if value else "light"]
        if key == "accent":
            return t["accent"], {"auto": t["accent_auto"], "theme": t["accent_theme"]}.get(value, value)
        if key == "wall":
            return t["p_wall"], self.wall_names.get(value, os.path.basename(value))
        if key == "login":
            return t["p_login"], t[dict(LOGIN_THEMES + [("breeze", "lg_breeze")]).get(value, "p_login")]
        if key == "boot":
            screen, level, color = value
            more = "tl_" + level if level else "t_" + color if (color, self.now["boot"][2]) != ("trench", "trench") else None
            return t["p_boot"], t[dict(BOOT_THEMES)[screen]] + (" (%s)" % t[more] if more else "")
        if key == "splash":
            return t["splash"], t[dict(SPLASHES)[value]]
        return t["grub_bg"], t["grub_reset"] if value == "reset" else t["picked"]

    def refresh_marks(self):
        self.mark_theme("theme", self.theme_tiles)
        for _btn, _badges, area in list(self.theme_tiles.values()) + list(self.login_tiles.values()):
            area.queue_draw()
        self.mark_checks()
        self.mark_theme("layout", self.layout_tiles)
        self.mark_theme("login", self.login_tiles)
        self.mark_theme("boot", self.boot_tiles, lambda v: v[0])
        self.mark_theme("splash", self.splash_tiles)
        for value, btn in self.mode_buttons.items():
            self.set_class(btn, "selected", value == self.chosen("mode"))
        for value, btn in self.accent_buttons.items():
            self.set_class(btn, "selected", value == self.chosen("accent"))
        for path, btn in self.wall_tiles.items():
            self.set_class(btn, "selected", path == self.chosen("wall"))
        self.mark_levels(self.chosen("boot")[1])
        if self.last_pick not in self.picks:
            self.last_pick = next(reversed(self.picks), None)
        self.todo_title.set_text(self.t["busy" if self.busy else "todo"])
        self.todo_text.set_text("  ·  ".join("%s: %s" % self.pick_name(k, self.picks[k]) for k in ORDER if k in self.picks))
        self.btn_preview.set_visible(self.preview_key() is not None)
        for b in (self.btn_undo, self.btn_apply):
            b.set_sensitive(not self.busy)
        self.apply_bar.set_reveal_child(bool(self.picks))

    @staticmethod
    def set_class(widget, name, on):
        ctx = widget.get_style_context()
        (ctx.add_class if on else ctx.remove_class)(name)

    def preview_key(self):
        can = [k for k in reversed(self.picks) if k in PAGE_OF and self.picks[k] != "reset"]
        page = self.stack.get_visible_child_name()
        here = [k for k in can if PAGE_OF[k] == page]
        if self.last_pick in here:
            return self.last_pick
        if not here and page in ("login", "boot") and ("theme" in self.picks or "mode" in self.picks):
            return "login" if page == "login" else "splash"
        return here[0] if here else self.last_pick if self.last_pick in can else can[0] if can else None

    def show_preview(self):
        key = self.preview_key()
        if key is None:
            return
        value = self.chosen(key)
        look = self.look()
        if key == "login":
            def draw(cr, w, h, t): draw_login_preview(value, cr, w, h, look, True)
        elif key == "boot":
            def draw(cr, w, h, t): draw_boot_preview(value[0], cr, w, h, t, value[2], True)
        elif key == "splash":
            def draw(cr, w, h, t): draw_splash_preview(value, cr, w, h, t, look, True)
        else:
            if key == "theme":
                path = os.path.join(LARGE, theme_picture(value, self.chosen("mode")))
            elif key == "layout":
                path = os.path.join(LARGE, "layout-%s.jpg" % value)
            elif key == "wall":
                path = wallpaper_file(value)
            else:
                path = value

            def draw(cr, w, h, t): draw_picture(path, cr, w, h, 0)
        FullPreview(self, draw, self.t["preview_hint"])

    def apply_picks(self):
        if self.busy or not self.picks:
            return
        picks = dict(self.picks)
        if "layout" in picks and not self.confirm(self.t["layout_q"], self.t["layout_q2"],
                                                  self.t["change"], self.t["cancel"]):
            return
        failed = []
        accent = picks.get("accent")
        if "frame" in picks:
            orka.set_theme_windows(picks["frame"], self.now["theme"] if "theme" not in picks else None)
            self.now["frame"] = self.picks.pop("frame")
            del picks["frame"]
        if "theme" in picks or "mode" in picks or accent == "theme":
            if orka.apply_look(self.chosen("theme") or "trench", self.chosen("mode"),
                               (lambda: self.set_accent(accent)) if accent not in (None, "theme") else None,
                               accent == "theme"):
                if "theme" in picks and not accent:
                    self.now["accent"] = "theme"
                for key in ("theme", "mode", "accent"):
                    if key in picks:
                        self.now[key] = self.picks.pop(key)
                        del picks[key]
                if self.now["theme"] is None:
                    self.now["theme"] = "trench"
            else:
                failed += [self.pick_name(key, picks.pop(key))[0] for key in ("theme", "mode") if key in picks]
        for key, func in (("accent", self.set_accent), ("wall", self.set_wallpaper),
                          ("splash", orka.set_splash), ("layout", self.set_layout)):
            if key not in picks:
                continue
            if func(picks[key]):
                self.now[key] = picks[key]
                self.picks.pop(key, None)
            else:
                failed.append(self.pick_name(key, picks[key])[0])
        commands = []
        if "login" in picks:
            commands.append(["login", picks["login"]])
        if "boot" in picks:
            screen, level, color = picks["boot"]
            commands.append(["boot", screen, level] if level else ["boot", orkatheme.boot(screen, color)])
        if "grub" in picks:
            commands.append(["grubbg", picks["grub"]])
        if commands:
            line = " && ".join(shlex.join(["sudo", HELPER] + c) for c in commands)
            self.busy = orka.run_in_terminal(self, line, self.t, self.root_done)
        self.refresh_marks()
        if failed:
            self.message(self.t["failed"], ", ".join(failed) + ". " + self.t["failed_plasma"], Gtk.MessageType.ERROR)

    def root_done(self):
        """Terminal się zamknął. Sprawdzam, co się naprawdę zmieniło: jak ktoś go zamknął
        albo pomylił hasło, wybór zostaje na pasku."""
        self.busy = False
        self.now["login"] = current_login_theme()
        self.now["boot"] = current_boot()
        for key in ("login", "boot"):
            if self.picks.get(key) == self.now[key]:
                self.picks.pop(key)
        self.drop_grub_file()
        self.picks.pop("grub", None)
        self.refresh_marks()
        return False


    def page_themes(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        columns = 4 if orka.screen_room()[0] >= 900 else 2
        self.theme_tiles = {}
        for i, name in enumerate(orkatheme.THEMES):
            tile = self.theme_tile("t_" + name, lambda cr, w, h, n=name: draw_picture(
                os.path.join(PREVIEWS, theme_picture(n, self.chosen("mode"))), cr, w, h),
                lambda n=name: self.pick_theme(n), live=True)
            keep_ratio(tile[2], 3 / 4, 150)
            self.theme_tiles[name] = tile
            grid.attach(tile[0], i % columns, i // columns, 1, 1)
        page.pack_start(grid, False, False, 0)
        checks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.check_lock = False
        self.theme_wall = self.check("theme_wall", self.on_theme_wall, checks)
        self.theme_wall.set_active(True)
        self.theme_frame = self.check("theme_frame", self.on_theme_frame, checks)
        self.theme_boot = self.check("theme_boot", self.on_theme_boot, checks)
        page.pack_start(checks, False, False, 0)
        page.pack_start(orka.label(self.t["theme_note"], "dim", wrap=True), False, False, 0)
        return page

    def check(self, key, callback, box):
        button = Gtk.CheckButton()
        text = orka.label(self.t[key], wrap=True)
        button.add(text)
        button.connect("toggled", lambda b: None if self.check_lock else callback(b.get_active()))
        box.pack_start(button, False, False, 0)
        return button

    def mark_checks(self):
        theme = self.look()[0]
        screen, _level, color = self.chosen("boot")
        self.check_lock = True
        self.theme_frame.set_active(self.chosen("frame") or theme == "trench")
        self.theme_frame.set_sensitive(theme != "trench" and not self.busy)
        self.theme_boot.set_active(screen != "text" and color == theme)
        self.theme_boot.set_sensitive(screen != "text" and self.now["boot"][2] != theme and not self.busy and not orka.IS_LIVE)
        self.check_lock = False

    def pick_theme(self, name):
        if self.busy:
            return
        ours = [os.path.realpath(orkatheme.wallpaper(n)) for n in orkatheme.THEMES]
        if name != self.now["theme"] and self.theme_wall.get_active():
            self.pick("wall", os.path.realpath(orkatheme.wallpaper(name)))
        elif self.picks.get("wall") in ours:
            self.picks.pop("wall")
        if name == "trench":
            self.picks.pop("frame", None)
        self.color_boot(name)
        self.pick("theme", name)

    def color_boot(self, theme):
        screen, _level, _color = self.chosen("boot")
        if screen != "text" and not orka.IS_LIVE:
            self.pick("boot", (screen, None, theme if self.boot_follows or screen != self.now["boot"][0] else self.now["boot"][2]))

    def on_theme_frame(self, on):
        self.pick("frame", on)

    def on_theme_boot(self, on):
        self.boot_follows = on
        self.color_boot(self.look()[0])

    def on_look_changed(self):
        super().on_look_changed()
        self.now["theme"] = orkatheme.current()
        self.now["frame"] = orka.theme_windows()
        self.now["mode"] = orka.is_dark_mode()
        self.now["wall"] = current_wallpaper()
        self.now["accent"] = current_accent()
        for key in ("theme", "frame", "mode", "wall", "accent"):
            if key in self.picks and self.picks[key] == self.now[key]:
                self.picks.pop(key)
        if self.wall_dark != self.now["mode"]:
            self.wall_dark = self.now["mode"]
            waiting = bool(self.wall_queue)
            self.wall_queue = wallpaper_packages()
            if self.wall_queue and not waiting:
                GLib.idle_add(self.load_next_wallpaper)
        self.refresh_marks()

    def on_theme_wall(self, _on):
        if "theme" in self.picks:
            self.pick_theme(self.picks["theme"])


    def page_layout(self):
        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        self.layout_tiles = {}
        for i, kind in enumerate(LAYOUTS):
            tile = self.theme_tile("l_" + kind, lambda cr, w, h, k=kind: draw_picture(
                os.path.join(PREVIEWS, "layout-%s.jpg" % k), cr, w, h),
                lambda k=kind: self.pick("layout", k), live=True)
            keep_ratio(tile[2])
            self.layout_tiles[kind] = tile
            grid.attach(tile[0], i % 2, i // 2, 1, 1)
        GLib.idle_add(self.refresh_layout)
        return grid

    def refresh_layout(self):
        self.now["layout"] = current_layout()
        self.refresh_marks()
        return False

    def set_layout(self, kind):
        return orka.plasma_script(JS_COMMON + LAYOUTS[kind])


    def page_colors(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        page.pack_start(orka.label(self.t["mode"], "section"), False, False, 0)
        modes = Gtk.Box(spacing=14, homogeneous=True)
        self.mode_buttons = {}
        for dark in (True, False):
            btn = Gtk.Button()
            btn.get_style_context().add_class("tile")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            area = Gtk.DrawingArea()
            area.set_size_request(220, 110)
            area.connect("draw", self.draw_mode_preview, dark)
            box.pack_start(area, False, False, 0)
            box.pack_start(orka.label(self.t["dark" if dark else "light"], "tile-name", xalign=0.5), False, False, 0)
            btn.add(box)
            btn.connect("clicked", lambda *_, d=dark: self.pick("mode", d))
            modes.pack_start(btn, True, True, 0)
            self.mode_buttons[dark] = btn
        page.pack_start(modes, False, False, 0)

        page.pack_start(orka.label(self.t["accent"], "section"), False, False, 6)
        row = Gtk.FlowBox()
        row.set_selection_mode(Gtk.SelectionMode.NONE)
        row.set_max_children_per_line(10)
        self.accent_buttons = {}
        for color in ACCENTS:
            self.accent_buttons[color] = self.swatch(color)
            row.add(self.accent_buttons[color])
        auto = orka.button(self.t["accent_auto"], "ghost", self.pick, "accent", "auto")
        theme = orka.button(self.t["accent_theme"], "ghost", self.pick, "accent", "theme")
        css = Gtk.CssProvider()
        css.load_from_data(b"button { border-radius: 22px; border-width: 3px; min-height: 36px; padding: 0 16px; }")
        for key, btn in (("theme", theme), ("auto", auto)):
            self.accent_buttons[key] = btn
            btn.get_style_context().add_provider(css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
            row.add(btn)
        page.pack_start(row, False, False, 0)
        return page

    def draw_mode_preview(self, area, cr, dark):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        bg = (0.09, 0.10, 0.17) if dark else (0.93, 0.94, 0.98)
        fg = (0.93, 0.93, 0.98) if dark else (0.10, 0.11, 0.17)
        side = (0.13, 0.14, 0.24) if dark else (0.86, 0.88, 0.96)
        cr.set_source_rgb(*orka.themed(bg, dark))
        cr.rectangle(0, 0, w, h)
        cr.fill()
        cr.set_source_rgb(*orka.themed(side, dark))
        cr.rectangle(0, 0, w * 0.28, h)
        cr.fill()
        for i in range(4):
            cr.set_source_rgba(*fg, 0.8 if i == 0 else 0.35)
            cr.rectangle(w * 0.34, 16 + i * 20, w * (0.55 - i * 0.08), 8)
            cr.fill()
        cr.set_source_rgb(*orka.themed((0.31, 0.35, 0.94), dark))
        cr.rectangle(w * 0.34, h - 26, 60, 14)
        cr.fill()

    def swatch(self, color):
        btn = Gtk.Button()
        btn.set_size_request(44, 44)
        btn.set_tooltip_text(color)
        css = Gtk.CssProvider()
        css.load_from_data((
            "button { background-image: none; background-color: %s; border-radius: 22px;"
            " border: 3px solid rgba(255,255,255,0.15); min-width: 36px; min-height: 36px; }"
            " button:hover { border-color: rgba(255,255,255,0.6); }"
            " button.selected { border-color: #ffffff; box-shadow: 0 0 0 2px %s; }" % (color, color)).encode())
        btn.get_style_context().add_provider(css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        btn.connect("clicked", lambda *_: self.pick("accent", color))
        return btn

    def set_accent(self, color):
        if color == "auto":
            ok = orka.kwrite("kdeglobals", ["General"], "accentColorFromWallpaper", True)
        else:
            orka.kwrite("kdeglobals", ["General"], "accentColorFromWallpaper", False)
            try:
                ok = subprocess.run(["plasma-apply-colorscheme", "--accent-color", color],
                                    capture_output=True, timeout=30).returncode == 0
            except (OSError, subprocess.SubprocessError):
                ok = False
            rgb = ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))
            ok = orka.kwrite("kdeglobals", ["General"], "AccentColor", rgb) or ok
        GLib.timeout_add(400, orka.palette_changed)
        return ok


    def page_wallpaper(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        top = Gtk.Box(spacing=12)
        self.lock_too = Gtk.CheckButton(label=self.t["lock_too"])
        self.lock_too.set_active(True)
        top.pack_start(self.lock_too, False, False, 0)
        top.pack_end(orka.button(self.t["own_wall"], "ghost", self.pick_own_wallpaper), False, False, 0)
        page.pack_start(top, False, False, 0)

        self.wall_box = Gtk.FlowBox()
        self.wall_box.set_selection_mode(Gtk.SelectionMode.NONE)
        self.wall_box.set_max_children_per_line(4)
        self.wall_box.set_min_children_per_line(2)
        self.wall_box.set_column_spacing(12)
        self.wall_box.set_row_spacing(12)
        self.wall_box.set_homogeneous(True)
        page.pack_start(self.wall_box, False, False, 0)
        self.wall_queue = wallpaper_packages()
        self.wall_dark = orka.is_dark_mode()
        self.wall_tiles = {}
        self.wall_names = {}
        GLib.idle_add(self.load_next_wallpaper)
        page.pack_start(self.online_section(), False, False, 8)
        return page

    def load_next_wallpaper(self):
        if not self.wall_queue:
            return GLib.SOURCE_REMOVE
        path, name, author, image = self.wall_queue.pop(0)
        try:
            picture = orka.file_image(image, 200, 112, False)
        except GLib.Error:
            return GLib.SOURCE_CONTINUE
        if path in self.wall_tiles:
            box = self.wall_tiles[path].get_child()
            box.get_children()[0].destroy()
            box.pack_start(picture, False, False, 0)
            box.reorder_child(picture, 0)
            picture.show()
            return GLib.SOURCE_CONTINUE
        btn = Gtk.Button()
        btn.get_style_context().add_class("tile")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.pack_start(picture, False, False, 0)
        lab = orka.label(name, "tile-name", xalign=0.5)
        lab.set_ellipsize(3)
        lab.set_max_width_chars(24)
        box.pack_start(lab, False, False, 0)
        if author:
            by = orka.label(self.t["by"].format(a=author), "tile-desc", xalign=0.5)
            by.set_ellipsize(3)
            by.set_max_width_chars(28)
            box.pack_start(by, False, False, 0)
        btn.add(box)
        btn.connect("clicked", lambda *_: self.pick("wall", path))
        self.wall_tiles[path] = btn
        self.wall_names[path] = name
        self.set_class(btn, "selected", path == self.chosen("wall"))
        btn.show_all()
        self.keep_place(lambda: self.wall_box.add(btn))
        return GLib.SOURCE_CONTINUE

    def keep_place(self, change):
        width = self.wall_box.get_allocated_width()
        before = self.wall_box.get_preferred_height_for_width(width)[1]
        change()
        moved = self.wall_box.get_preferred_height_for_width(width)[1] - before
        if moved and self.online_shown:
            place = self.wall_box.get_ancestor(Gtk.ScrolledWindow).get_vadjustment()
            place.set_upper(place.get_upper() + max(0, moved))
            place.set_value(place.get_value() + moved)


    def online_section(self):
        """Karta "Więcej tapet". Łączy się z GitHubem dopiero po kliknięciu Pokaż."""
        online.clean_temp()
        self.closed = False
        self.connect("destroy", lambda *_: setattr(self, "closed", True))
        self.online_queue = []
        self.online_busy = False
        self.online_shown = False
        self.online_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        row = Gtk.Box(spacing=14)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.pack_start(orka.label(self.t["on_title"], "big"), False, False, 0)
        self.online_info = orka.label(self.t["on_text"], "dim", wrap=True)
        texts.pack_start(self.online_info, False, False, 0)
        row.pack_start(texts, True, True, 0)
        self.online_btn = orka.button(self.t["on_show"], "ghost", self.show_online)
        self.online_btn.set_valign(Gtk.Align.CENTER)
        row.pack_end(self.online_btn, False, False, 0)
        self.online_box.pack_start(orka.card(row), False, False, 0)
        return self.online_box

    def show_online(self, scroll=False):
        self.online_btn.set_sensitive(False)
        self.online_info.set_text(self.t["on_load"])

        def work():
            try:
                groups, error = online.load(), None
            except ValueError:
                groups, error = [], "on_bad"
            except OSError:
                groups, error = [], "on_off"
            GLib.idle_add(self.online_ready, groups, error, scroll)
        threading.Thread(target=work, daemon=True).start()

    def online_ready(self, groups, error, scroll):
        if self.closed:
            return
        if error or not groups:
            self.online_info.set_text(self.t[error or "on_bad"])
            self.online_btn.set_label(self.t["on_again"])
            self.online_btn.set_sensitive(True)
        else:
            self.online_info.set_text(self.t["on_text"])
            self.online_btn.set_no_show_all(True)
            self.online_btn.hide()
            pictures = []
            for names, walls in groups:
                self.online_box.pack_start(orka.label(online.name_of(names, self.t.lang), "section"), False, False, 0)
                flow = Gtk.FlowBox()
                flow.set_selection_mode(Gtk.SelectionMode.NONE)
                flow.set_max_children_per_line(4)
                flow.set_min_children_per_line(2)
                flow.set_column_spacing(12)
                flow.set_row_spacing(12)
                flow.set_homogeneous(True)
                for wall in walls:
                    tile, picture = self.online_tile(wall)
                    flow.add(tile)
                    pictures.append((wall, picture))
                self.online_box.pack_start(flow, False, False, 0)
            self.online_box.show_all()
            self.online_shown = True
            for _ in range(4):
                threading.Thread(target=self.load_previews, args=(pictures,), daemon=True).start()
        if scroll:
            GLib.timeout_add(200, self.scroll_to_online)

    def scroll_to_online(self):
        if self.wall_queue and not self.closed:
            return GLib.SOURCE_CONTINUE
        if not self.closed:
            view = self.online_box.get_ancestor(Gtk.ScrolledWindow)
            _x, y = self.online_box.translate_coordinates(view.get_child().get_child(), 0, 0) or (0, 0)
            view.get_vadjustment().set_value(y)
        return GLib.SOURCE_REMOVE

    def load_previews(self, pictures):
        while not self.closed:
            try:
                wall, place = pictures.pop(0)
            except IndexError:
                return
            try:
                GLib.idle_add(self.set_preview, place, online.preview(wall))
            except (OSError, ValueError):
                pass

    def set_preview(self, place, path):
        if self.closed:
            return
        try:
            picture = orka.file_image(path, 200, 112, False)
        except GLib.Error:
            return
        place.add(picture)
        picture.show()

    def online_tile(self, wall):
        name = online.name_of(wall["name"], self.t.lang)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.get_style_context().add_class("online")
        place = Gtk.Box()
        place.set_size_request(200, 112)
        place.set_halign(Gtk.Align.CENTER)
        box.pack_start(place, False, False, 0)
        size = orka.human_size(online.size_of(wall))
        author = wall.get("author")
        for text, cls in ((name, "tile-name"),
                          (self.t["by"].format(a=author) + "  ·  " + size if author else size, "tile-desc")):
            lab = orka.label(text, cls, xalign=0.5)
            lab.set_ellipsize(3)
            lab.set_max_width_chars(26)
            box.pack_start(lab, False, False, 0)
        actions = Gtk.Box(spacing=6)
        actions.set_halign(Gtk.Align.CENTER)
        actions.set_size_request(-1, 32)
        box.pack_start(actions, False, False, 2)
        self.online_actions(wall, name, actions)
        return box, place

    def online_actions(self, wall, name, actions):
        for child in actions.get_children():
            child.destroy()
        path = online.place(wall)
        if path is None:
            actions.pack_start(orka.button(self.t["on_get"], "small", self.get_online, wall, name, actions), False, False, 0)
        else:
            actions.pack_start(orka.button(self.t["on_use"], "small", self.pick, "wall", path), False, False, 0)
            if online.removable(path):
                actions.pack_start(orka.button(self.t["on_del"], "small", self.delete_online, wall, name, actions, path),
                                   False, False, 0)
            else:
                actions.pack_start(orka.label(self.t["on_sys"], "tile-desc"), False, False, 0)
        actions.show_all()

    def get_online(self, wall, name, actions):
        for child in actions.get_children():
            child.destroy()
        bar = Gtk.ProgressBar()
        bar.set_valign(Gtk.Align.CENTER)
        bar.set_size_request(150, -1)
        actions.pack_start(bar, False, False, 0)
        actions.show_all()
        self.online_queue.append((wall, name, actions, bar))
        self.next_online()

    def next_online(self):
        if self.online_busy or not self.online_queue or self.closed:
            return
        self.online_busy = True
        wall, name, actions, bar = self.online_queue.pop(0)

        def work():
            try:
                online.download(wall, lambda part: GLib.idle_add(self.online_progress, bar, part), lambda: self.closed)
                error = None
            except online.Stopped:
                return
            except (OSError, ValueError) as problem:
                error = str(problem)
            GLib.idle_add(self.online_done, wall, name, actions, error)
        threading.Thread(target=work, daemon=True).start()

    def online_progress(self, bar, part):
        if not self.closed:
            bar.set_fraction(part)

    def online_done(self, wall, name, actions, error):
        if self.closed:
            return
        self.online_busy = False
        self.online_actions(wall, name, actions)
        path = online.place(wall)
        if path and path not in self.wall_tiles:
            self.add_wallpapers()
        self.next_online()
        if error:
            self.message(self.t["on_fail"].format(n=name), self.t["on_fail2"], Gtk.MessageType.ERROR, error)

    def add_wallpapers(self):
        waiting = bool(self.wall_queue)
        known = set(self.wall_tiles) | {w[0] for w in self.wall_queue}
        self.wall_queue += [w for w in wallpaper_packages() if w[0] not in known]
        if self.wall_queue and not waiting:
            GLib.idle_add(self.load_next_wallpaper)

    def delete_online(self, wall, name, actions, path):
        if not self.confirm(self.t["on_del_q"].format(n=name), self.t["on_del_q2"], self.t["on_del"],
                            self.t["cancel"], danger=True):
            return
        self.leave_wallpaper(path)
        try:
            online.remove(path)
        except OSError as problem:
            self.message(self.t["failed"], None, Gtk.MessageType.ERROR, str(problem))
        else:
            tile = self.wall_tiles.pop(path, None)
            if tile:
                self.keep_place(tile.get_parent().destroy)
            if self.picks.get("wall") == path:
                self.picks.pop("wall")
            if self.now["wall"] == path:
                self.now["wall"] = os.path.realpath(DEFAULT_WALL)
        self.online_actions(wall, name, actions)
        self.refresh_marks()

    def leave_wallpaper(self, path):
        orka.plasma_script("""
var ds = desktops();
for (var i = 0; i < ds.length; i++) {
    ds[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    if (String(ds[i].readConfig("Image")).indexOf(%s) >= 0) ds[i].writeConfig("Image", %s);
}
""" % (json.dumps(path + "/"), json.dumps("file://" + DEFAULT_WALL + "/")))
        groups = ["Greeter", "Wallpaper", "org.kde.image", "General"]
        if path + "/" in orka.kread("kscreenlockerrc", groups, "Image", "") + "/":
            orka.kwrite("kscreenlockerrc", groups, "Image", "file://" + DEFAULT_WALL + "/")

    def pick_own_wallpaper(self):
        dialog = Gtk.FileChooserDialog(title=self.t["pick_image"], transient_for=self,
                                       action=Gtk.FileChooserAction.OPEN)
        dialog.add_button(self.t["cancel"], Gtk.ResponseType.CANCEL)
        dialog.add_button(self.t["ok"], Gtk.ResponseType.OK)
        filt = Gtk.FileFilter()
        filt.set_name(self.t["images"])
        filt.add_mime_type("image/*")
        dialog.add_filter(filt)
        pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
        if pictures:
            dialog.set_current_folder(pictures)
        if dialog.run() == Gtk.ResponseType.OK:
            self.pick("wall", os.path.realpath(dialog.get_filename()))
        dialog.destroy()

    def set_wallpaper(self, path):
        url = "file://" + path + ("/" if os.path.isdir(path) else "")
        js = """
var ds = desktops();
for (var i = 0; i < ds.length; i++) {
    ds[i].wallpaperPlugin = "org.kde.image";
    ds[i].currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    ds[i].writeConfig("Image", %s);
}
""" % json.dumps(url)
        if not orka.plasma_script(js):
            return False
        if self.lock_too.get_active():
            orka.kwrite("kscreenlockerrc", ["Greeter", "Wallpaper", "org.kde.image", "General"], "Image", url)
        return True


    def theme_tile(self, key, draw, on_click, live=False):
        """Kafelek z podglądem, nazwą, opisem i znaczkami "Używany" i "Wybrany"."""
        btn = Gtk.Button()
        btn.get_style_context().add_class("tile")
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        area = Gtk.DrawingArea()
        area.set_size_request(240, 140)
        area.connect("draw", lambda a, cr: draw(cr, a.get_allocated_width(), a.get_allocated_height()))
        box.pack_start(area, False, False, 0)
        name = Gtk.Box(spacing=8)
        name.pack_start(orka.label(self.t[key], "tile-name"), False, False, 0)
        badges = []
        for text, cls in (("in_use", "badge-ok"), ("picked", "badge")):
            badge = orka.label(self.t[text], cls)
            badge.set_valign(Gtk.Align.CENTER)
            badge.set_no_show_all(True)
            name.pack_start(badge, False, False, 0)
            badges.append(badge)
        box.pack_start(name, False, False, 0)
        box.pack_start(orka.label(self.t[key + "_d"], "tile-desc", wrap=True), False, False, 0)
        btn.add(box)
        btn.set_sensitive(live or not orka.IS_LIVE)
        btn.connect("clicked", lambda *_: on_click())
        return btn, badges, area

    def mark_theme(self, key, tiles, part=lambda v: v):
        """Ramka jest na wybranym kafelku, a "Używany" na tym, który działa teraz."""
        now = part(self.now[key])
        chosen = part(self.chosen(key))
        for name, (btn, badges, _area) in tiles.items():
            badges[0].set_visible(name == now)
            badges[1].set_visible(name == chosen and name != now)
            self.set_class(btn, "selected", name == chosen)

    def page_login(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        self.login_tiles = {}
        themes = list(LOGIN_THEMES)
        if self.now["login"] == "breeze":
            themes.append(("breeze", "lg_breeze"))
        for i, (name, key) in enumerate(themes):
            tile = self.theme_tile(key, lambda cr, w, h, n=name: draw_login_preview(n, cr, w, h, self.look()),
                                   lambda n=name: self.pick("login", n))
            keep_ratio(tile[2])
            self.login_tiles[name] = tile
            grid.attach(tile[0], i % 2, i // 2, 1, 1)
        page.pack_start(grid, False, False, 0)
        page.pack_start(orka.label(self.t["login_note"], "dim", wrap=True), False, False, 0)
        if orka.IS_LIVE:
            page.pack_start(orka.label(self.t["live_only_installed"], "dim", wrap=True), False, False, 0)
        return page

    def page_boot(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        self.boot_tiles = {}
        self.boot_t = 0.0
        for i, (name, key) in enumerate(BOOT_THEMES):
            tile = self.theme_tile(key, lambda cr, w, h, n=name: draw_boot_preview(n, cr, w, h, self.boot_t, self.boot_color(n)),
                                   lambda n=name: self.pick("boot", (n, "all", None) if n == "text" else (n, None, self.look()[0])))
            self.boot_tiles[name] = tile
            tile[2].add_tick_callback(self.on_boot_tick)
            grid.attach(tile[0], i % 2, i // 2, 1, 1)
        page.pack_start(grid, False, False, 0)

        page.pack_start(orka.label(self.t["splash"], "section"), False, False, 0)
        page.pack_start(orka.label(self.t["splash_d"], "dim", wrap=True), False, False, 0)
        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        self.splash_tiles = {}
        for i, (name, key) in enumerate(SPLASHES):
            tile = self.theme_tile(key, lambda cr, w, h, n=name: draw_splash_preview(n, cr, w, h, self.boot_t, self.look()),
                                   lambda n=name: self.pick("splash", n))
            tile[0].set_sensitive(True)
            tile[2].add_tick_callback(self.on_boot_tick)
            self.splash_tiles[name] = tile
            grid.attach(tile[0], i, 0, 1, 1)
        page.pack_start(grid, False, False, 0)

        page.pack_start(orka.label(self.t["txt_level"], "section"), False, False, 0)
        row = Gtk.Box(spacing=8)
        self.level_buttons = {}
        self.level_lock = False
        for key in TEXT_LEVELS:
            b = Gtk.ToggleButton(label=self.t["tl_" + key])
            b.get_style_context().add_class("tab")
            b.set_sensitive(not orka.IS_LIVE)
            b.connect("toggled", self.on_level_toggled, key)
            self.level_buttons[key] = b
            row.pack_start(b, False, False, 0)
        page.pack_start(row, False, False, 0)
        page.pack_start(orka.label(self.t["txt_level_d"], "dim", wrap=True), False, False, 0)

        page.pack_start(orka.label(self.t["grub_bg"], "section"), False, False, 0)
        if os.path.isdir("/boot/grub") or orka.IS_LIVE:
            row = Gtk.Box(spacing=8)
            pick = Gtk.Button(label=self.t["grub_pick"])
            pick.get_style_context().add_class("primary")
            pick.connect("clicked", lambda *_: self.pick_grub_bg())
            reset = Gtk.Button(label=self.t["grub_reset"])
            reset.get_style_context().add_class("ghost")
            reset.connect("clicked", lambda *_: self.pick("grub", "reset"))
            for b in (pick, reset):
                b.set_sensitive(not orka.IS_LIVE)
                row.pack_start(b, False, False, 0)
            page.pack_start(row, False, False, 0)
            page.pack_start(orka.label(self.t["grub_bg_d"], "dim", wrap=True), False, False, 0)
        else:
            page.pack_start(orka.label(self.t["grub_none"], "dim", wrap=True), False, False, 0)
        if orka.IS_LIVE:
            page.pack_start(orka.label(self.t["live_only_installed"], "dim", wrap=True), False, False, 0)
        return page

    def boot_color(self, name):
        screen, _level, color = self.chosen("boot")
        return color if name == screen and color else self.look()[0]

    def mark_levels(self, level):
        self.level_lock = True
        for key, b in self.level_buttons.items():
            b.set_active(key == level)
        self.level_lock = False

    def on_level_toggled(self, button, key):
        if self.level_lock:
            return
        self.mark_levels(key)
        self.pick("boot", ("text", key, None))

    def pick_grub_bg(self):
        dialog = Gtk.FileChooserDialog(title=self.t["pick_grub"], transient_for=self,
                                       action=Gtk.FileChooserAction.OPEN)
        dialog.add_button(self.t["cancel"], Gtk.ResponseType.CANCEL)
        dialog.add_button(self.t["ok"], Gtk.ResponseType.OK)
        filt = Gtk.FileFilter()
        filt.set_name(self.t["images"])
        filt.add_mime_type("image/*")
        dialog.add_filter(filt)
        pictures = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES)
        if pictures:
            dialog.set_current_folder(pictures)
        path = dialog.get_filename() if dialog.run() == Gtk.ResponseType.OK else None
        dialog.destroy()
        if not path:
            return
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file(path)
            pb = pb.apply_embedded_orientation() or pb
            w, h = GRUB_BG_SIZE
            scale = max(w / pb.get_width(), h / pb.get_height())
            sw, sh = max(w, round(pb.get_width() * scale)), max(h, round(pb.get_height() * scale))
            pb = pb.scale_simple(sw, sh, GdkPixbuf.InterpType.BILINEAR)
            pb = pb.new_subpixbuf((sw - w) // 2, (sh - h) // 2, w, h)
            fd, tmp = tempfile.mkstemp(prefix="orka-grub-", suffix=".png")
            os.close(fd)
            pb.savev(tmp, "png", [], [])
        except GLib.Error:
            self.message(self.t["failed"], self.t["grub_bad"], Gtk.MessageType.ERROR)
            return
        self.pick("grub", tmp)

    def on_boot_tick(self, widget, clock):
        self.boot_t = clock.get_frame_time() / 1_000_000
        widget.queue_draw()
        return GLib.SOURCE_CONTINUE


    def page_effects(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        effects = [
            ("wobblywindowsEnabled", "fx_wobbly", False),
            ("magiclampEnabled", "fx_lamp", False),
            ("blurEnabled", "fx_blur", True),
            ("translucencyEnabled", "fx_move", False),
        ]
        for key, text, default in effects:
            row = Gtk.Box(spacing=14)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            texts.pack_start(orka.label(self.t[text], "big"), False, False, 0)
            texts.pack_start(orka.label(self.t[text + "_d"], "dim"), False, False, 0)
            row.pack_start(texts, True, True, 0)
            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            current = orka.kread("kwinrc", ["Plugins"], key, "true" if default else "false")
            switch.set_active(current.lower() == "true")
            switch.connect("notify::active", self.on_effect, key)
            row.pack_end(switch, False, False, 0)
            page.pack_start(orka.card(row), False, False, 0)

        speed_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        speed_box.pack_start(orka.label(self.t["speed"], "big"), False, False, 0)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 3, 1)
        scale.set_draw_value(False)
        for i, key in enumerate(("s_off", "s_fast", "s_normal", "s_slow")):
            scale.add_mark(i, Gtk.PositionType.BOTTOM, self.t[key])
        try:
            factor = float(orka.kread("kdeglobals", ["KDE"], "AnimationDurationFactor", "1"))
        except ValueError:
            factor = 1.0
        scale.set_value(min(range(4), key=lambda i: abs(SPEEDS[i] - factor)))
        scale.connect("value-changed", self.on_speed)
        speed_box.pack_start(scale, False, False, 0)
        page.pack_start(orka.card(speed_box), False, False, 6)
        return page

    def on_effect(self, switch, _param, key):
        on = switch.get_active()
        orka.kwrite("kwinrc", ["Plugins"], key, on)
        orka.kwin_effect(key[:-len("Enabled")], on)

    def on_speed(self, scale):
        pos = int(round(scale.get_value()))
        if abs(scale.get_value() - pos) > 0.01:
            scale.set_value(pos)
            return
        orka.kwrite("kdeglobals", ["KDE"], "AnimationDurationFactor", SPEEDS[pos])
        orka.kwin_reconfigure()


if __name__ == "__main__":
    OrkaWyglad()
    orka.run()
