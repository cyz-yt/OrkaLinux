
import QtQuick 2.0;
import calamares.slideshow 1.0;
import io.calamares.ui 1.0

Presentation
{
    id: presentation

    readonly property string lang: {
        var b = ViewManager.backLabel.replace("&", "").trim();
        var known = { "Wstecz": "pl", "Zurück": "de", "Précédent": "fr", "Atrás": "es", "Retroceder": "es",
                      "Indietro": "it", "Voltar": "pt", "Назад": "uk" };
        return known[b] || "en";
    }

    readonly property var texts: ({
        "en": [
            ["Welcome to OrkaLinux", "Sit back, the installer does the rest. It usually takes a few minutes, depending on your disk. Then restart, pick your look, and OrkaLinux Hello will show you around."],
            ["Your desktop, your layout", "Six panel layouts to pick from: Plasma, Archipelago, Horizon, Harbor, Anchor and Mast. Change them in OrkaLinux Appearance with one click. Your apps and files stay as they are."],
            ["Shortcuts worth knowing", "Meta is the key with the Windows logo. Meta+E opens your files, Meta+V shows everything you copied, Meta+L locks the screen and Meta+W shows all windows at once. Meta+. opens emoji."],
            ["Just start typing", "Open the menu and type. It finds apps, files and settings, does the maths and converts units, for example 5 miles or 20 USD in EUR. Enter opens the first result."],
            ["Orka Game Booster", "It turns on when your game starts: more performance, no notifications, and FPS on the screen if you want it. When you quit, everything goes back. It finds games from Steam, Lutris and Heroic by itself."],
            ["Orka Drop", "Send photos and files between your phone and computer. Open Orka Drop, scan the code with the phone's camera and that's it. No app, no account and no cable, just the same Wi-Fi."],
            ["Drivers and Windows games", "Got an NVIDIA card? OrkaLinux Center picks and installs the right driver. Steam runs most Windows games through Proton, and Bottles opens other Windows programs."],
            ["Double-click works", "Downloaded an .exe? Double-click it and OrkaLinux opens it in Bottles, or offers to install Bottles first. A .deb file opens in Discover, where you install it with one button."],
            ["Thousands of apps", "Discover comes with Flathub built in. Hello also has a ready list under More software: Steam, OBS, GIMP, Spotify, VS Code, Claude and more. Tick what you need and install it all at once."],
            ["New to Linux?", "There's no C: drive here. Your things live in your home folder: Downloads, Pictures, Documents. Get programs from Discover instead of looking for installers on websites."],
            ["Windows in order", "Drag a window to the edge and it takes half of the screen, in the corner a quarter. With Meta+T you make your own layout, then hold Shift while dragging to drop windows into it."],
            ["Everything in one place", "OrkaLinux Center shows what's inside your computer. It also has drivers, the firewall, the kernel and cleanup. Something not working? It collects the logs into one file."],
            ["Screenshots and recordings", "Press Print to take a screenshot. You pick an area, a window or the whole screen, and you can draw on it right away. The same program, Spectacle, also records video."],
            ["Updates without the hassle", "One button in Center updates the system and your apps. Security fixes and OrkaLinux fixes install by themselves. When a new version comes out, Hello tells you what changed."],
            ["Your phone on the desktop", "KDE Connect shows phone notifications on the computer, pauses music when someone calls and turns the phone into a touchpad. Install KDE Connect on the phone and pair them."],
            ["Go back in time", "OrkaLinux Backup makes restore points, for example every day and before updates. If something breaks, pick a day and go back. Your own files in the home folder are left alone."],
            ["Hard to break", "Won't start? Choose OrkaLinux Recovery in the boot menu. It repairs startup, the kernel and packages. This USB stick can also install the system again and keep your files."],
            ["Safe from the start", "The firewall is on from the first start. If you chose encryption, nobody reads your disk without the password, even after taking it out of the computer. Don't lose that password."],
            ["Made by one person", "OrkaLinux is made by _inc0gnit0. Found a bug, have an idea or just want to talk? Join the Discord, the link is in Hello. Every message helps the next version."],
            ["Almost done", "When the installer finishes, restart and take out the USB stick. First you pick how the system looks. After you log in, start with Hello: apps and drivers are there. Thanks for choosing OrkaLinux!"]
        ],
        "pl": [
            ["Witaj w OrkaLinux", "Rozsiądź się, resztę zrobi instalator. Zwykle trwa to kilka minut, zależnie od dysku. Potem uruchom ponownie i wybierz wygląd, a OrkaLinux Hello pokaże ci, co i gdzie."],
            ["Pulpit po twojemu", "Sześć układów panelu do wyboru: Plasma, Archipelag, Horyzont, Zatoka, Kotwica i Maszt. Zmienisz je jednym kliknięciem w Wyglądzie systemu OrkaLinux. Programy i pliki zostają bez zmian."],
            ["Skróty, które warto znać", "Meta to klawisz z logo Windowsa. Meta+E otwiera pliki, Meta+V pokazuje wszystko, co było kopiowane, Meta+L blokuje ekran, a Meta+W pokazuje wszystkie okna naraz. Meta+. otwiera emotki."],
            ["Po prostu zacznij pisać", "Otwórz menu i pisz. Znajdzie programy, pliki i ustawienia, policzy działanie i przeliczy jednostki, na przykład 5 mil albo 20 USD na PLN. Enter otwiera pierwszy wynik."],
            ["Orka Game Booster", "Włącza się razem z grą: więcej wydajności, zero powiadomień i FPS na ekranie, jeśli chcesz. Po wyjściu z gry wszystko wraca. Gry ze Steama, Lutrisa i Heroica znajduje sam."],
            ["Orka Drop", "Przesyłaj zdjęcia i pliki między telefonem a komputerem. Otwórz Orka Drop, zeskanuj kod aparatem w telefonie i gotowe. Bez aplikacji, konta i kabla, wystarczy to samo Wi-Fi."],
            ["Sterowniki i gry z Windowsa", "Masz kartę NVIDIA? Centrum OrkaLinux dobierze i zainstaluje sterownik. Steam uruchamia większość gier z Windowsa przez Protona, a inne programy z Windowsa otworzysz w Bottles."],
            ["Dwuklik działa", "Masz pobrany plik .exe? Kliknij go dwa razy, a OrkaLinux otworzy go w Bottles albo najpierw zaproponuje instalację Bottles. Plik .deb otworzy się w Discoverze i zainstalujesz go jednym przyciskiem."],
            ["Tysiące programów", "Discover ma od razu Flathuba. W Hello, w Dodatkowych programach, czeka gotowa lista: Steam, OBS, GIMP, Spotify, VS Code, Claude i inne. Zaznaczasz, co chcesz, i instalujesz za jednym razem."],
            ["Pierwszy raz na Linuksie?", "Nie ma tu dysku C:. Twoje rzeczy są w katalogu domowym: Pobrane, Obrazy, Dokumenty. Programy bierz z Discovera, zamiast szukać instalatorów po stronach."],
            ["Okna pod kontrolą", "Przeciągnij okno do krawędzi, a zajmie pół ekranu, w rogu ćwierć. Pod Meta+T zrobisz własny układ, a potem wrzucasz w niego okna, trzymając Shift przy przeciąganiu."],
            ["Wszystko w jednym miejscu", "Centrum OrkaLinux pokazuje, co masz w komputerze. Są tam też sterowniki, zapora, jądro i sprzątanie. Coś nie działa? Zbierze logi do jednego pliku."],
            ["Zrzuty i nagrywanie ekranu", "Zrzut ekranu zrobisz klawiszem Print. Wybierasz obszar, okno albo cały ekran i od razu możesz po nim rysować. Ten sam program, Spectacle, nagrywa też wideo."],
            ["Aktualizacje bez kombinowania", "Jeden przycisk w Centrum aktualizuje system i programy. Poprawki bezpieczeństwa i poprawki OrkaLinux instalują się same. Gdy wyjdzie nowa wersja, Hello powie, co się zmieniło."],
            ["Telefon na pulpicie", "KDE Connect pokazuje powiadomienia z telefonu, zatrzymuje muzykę, gdy ktoś dzwoni, i zamienia telefon w touchpad. Zainstaluj KDE Connect w telefonie i sparuj urządzenia."],
            ["Cofnij czas", "Kopia zapasowa OrkaLinux robi punkty przywracania, na przykład codziennie i przed aktualizacjami. Coś się zepsuło? Wybierasz dzień i wracasz. Twoich plików w katalogu domowym nie rusza."],
            ["Trudno go zepsuć", "System nie wstaje? Wybierz OrkaLinux Recovery w menu startowym. Naprawi start, jądro i paczki. Ten pendrive umie też zainstalować system od nowa i zachować twoje pliki."],
            ["Bezpiecznie od początku", "Zapora działa od pierwszego startu. Jeśli włączone jest szyfrowanie, nikt nie odczyta dysku bez hasła, nawet po wyjęciu go z komputera. Tylko nie zgub tego hasła."],
            ["Robi to jedna osoba", "OrkaLinux robi _inc0gnit0. Masz błąd do zgłoszenia, pomysł albo chcesz po prostu pogadać? Wpadnij na Discorda, link jest w Hello. Każda wiadomość pomaga zrobić lepszą następną wersję."],
            ["Już prawie", "Gdy instalator skończy, uruchom ponownie i wyjmij pendrive'a. Najpierw wybierzesz, jak ma wyglądać system. Po zalogowaniu zacznij od Hello: są tam programy i sterowniki. Dzięki za wybranie OrkaLinux!"]
        ],
        "de": [
            ["Willkommen bei OrkaLinux", "Lehn dich zurück, der Installer macht den Rest. Das dauert meist ein paar Minuten, je nach Festplatte. Danach startest du neu und wählst das Aussehen, und OrkaLinux Hello zeigt dir alles."],
            ["Dein Desktop, dein Layout", "Sechs Leisten-Layouts stehen zur Wahl. In OrkaLinux Aussehen wechselst du sie mit einem Klick. Deine Programme und Dateien bleiben, wie sie sind."],
            ["Praktische Tastenkürzel", "Meta ist die Taste mit dem Windows-Logo. Meta+E öffnet deine Dateien, Meta+V zeigt alles, was du kopiert hast, Meta+L sperrt den Bildschirm und Meta+W zeigt alle Fenster auf einmal. Meta+. öffnet Emojis."],
            ["Einfach lostippen", "Öffne das Menü und tippe. Es findet Programme, Dateien und Einstellungen, rechnet und wandelt Einheiten um, zum Beispiel 5 Meilen oder 20 USD in EUR. Enter öffnet den ersten Treffer."],
            ["Orka Game Booster", "Er startet mit deinem Spiel: mehr Leistung, keine Benachrichtigungen und auf Wunsch FPS auf dem Bildschirm. Danach ist alles wieder wie vorher. Spiele aus Steam, Lutris und Heroic findet er selbst."],
            ["Orka Drop", "Schick Fotos und Dateien zwischen Handy und Computer hin und her. Öffne Orka Drop, scanne den Code mit der Handykamera, fertig. Keine App, kein Konto, kein Kabel, nur dasselbe WLAN."],
            ["Treiber und Windows-Spiele", "Du hast eine NVIDIA-Karte? Das OrkaLinux Zentrum installiert den passenden Treiber. Steam startet die meisten Windows-Spiele über Proton, andere Windows-Programme öffnest du mit Bottles."],
            ["Doppelklick genügt", "Eine .exe heruntergeladen? Doppelklicke sie, und OrkaLinux öffnet sie in Bottles oder bietet an, Bottles zu installieren. Eine .deb-Datei öffnet sich in Discover, dort installierst du sie mit einem Knopf."],
            ["Tausende Programme", "Discover hat Flathub schon dabei. In Hello wartet unter Weitere Programme eine fertige Liste: Steam, OBS, GIMP, Spotify, VS Code, Claude und mehr. Ankreuzen und alles auf einmal installieren."],
            ["Neu bei Linux?", "Hier gibt es kein Laufwerk C:. Deine Sachen liegen im persönlichen Ordner: Downloads, Bilder, Dokumente. Programme holst du aus Discover, statt auf Webseiten nach Installern zu suchen."],
            ["Ordnung bei den Fenstern", "Zieh ein Fenster an den Rand, und es füllt den halben Bildschirm, in der Ecke ein Viertel. Mit Meta+T baust du ein eigenes Raster und legst Fenster mit gedrückter Umschalttaste hinein."],
            ["Alles an einem Ort", "Das OrkaLinux Zentrum zeigt, was in deinem Computer steckt. Dazu kommen Treiber, Firewall, Kernel und Aufräumen. Etwas geht nicht? Es sammelt die Logs in einer Datei."],
            ["Screenshots und Aufnahmen", "Mit der Druck-Taste machst du einen Screenshot. Du wählst einen Bereich, ein Fenster oder alles und kannst gleich darauf zeichnen. Dasselbe Programm, Spectacle, nimmt auch Videos auf."],
            ["Updates ohne Stress", "Ein Knopf im Zentrum aktualisiert System und Programme. Sicherheitsupdates und OrkaLinux-Korrekturen installieren sich selbst. Kommt eine neue Version, zeigt dir Hello, was neu ist."],
            ["Dein Handy am Desktop", "KDE Connect zeigt Handy-Benachrichtigungen am Computer, pausiert die Musik bei Anrufen und macht das Handy zum Touchpad. Installiere KDE Connect auf dem Handy und kopple beide."],
            ["Zurück in der Zeit", "OrkaLinux Sicherung erstellt Wiederherstellungspunkte, zum Beispiel täglich und vor Updates. Etwas ist kaputt? Tag auswählen und zurückgehen. Deine eigenen Dateien bleiben unberührt."],
            ["Schwer kaputtzukriegen", "Das System startet nicht? Wähle OrkaLinux Recovery im Startmenü. Es repariert Start, Kernel und Pakete. Dieser USB-Stick kann das System auch neu installieren und deine Dateien behalten."],
            ["Von Anfang an sicher", "Die Firewall läuft ab dem ersten Start. Mit Verschlüsselung liest niemand deine Festplatte ohne das Passwort, auch nicht, wenn sie ausgebaut wird. Verlier dieses Passwort nicht."],
            ["Von einer Person gemacht", "OrkaLinux kommt von _inc0gnit0. Einen Fehler gefunden, eine Idee oder Lust zu reden? Komm auf den Discord, der Link ist in Hello. Jede Nachricht hilft der nächsten Version."],
            ["Fast fertig", "Wenn der Installer fertig ist, starte neu und zieh den USB-Stick ab. Zuerst wählst du, wie das System aussehen soll. Nach dem Anmelden beginnst du am besten mit Hello: Dort sind Programme und Treiber. Danke, dass du OrkaLinux nutzt!"]
        ],
        "fr": [
            ["Bienvenue dans OrkaLinux", "Installe-toi confortablement, l'installateur fait le reste. Ça prend en général quelques minutes, selon ton disque. Ensuite, redémarre, choisis l'apparence et OrkaLinux Hello te fera visiter."],
            ["Ton bureau, ta disposition", "Six dispositions de barre au choix. Tu les changes en un clic dans Apparence OrkaLinux. Tes applis et tes fichiers restent comme ils sont."],
            ["Des raccourcis utiles", "Meta, c'est la touche avec le logo Windows. Meta+E ouvre tes fichiers, Meta+V montre tout ce que tu as copié, Meta+L verrouille l'écran et Meta+W montre toutes les fenêtres. Meta+. ouvre les émojis."],
            ["Tape, tout simplement", "Ouvre le menu et tape. Il trouve les applis, les fichiers et les réglages, fait les calculs et convertit les unités, par exemple 5 miles ou 20 USD en EUR. Entrée ouvre le premier résultat."],
            ["Orka Game Booster", "Il s'active avec ton jeu : plus de performances, pas de notifications et les FPS à l'écran si tu veux. Quand tu quittes, tout redevient normal. Il trouve seul les jeux de Steam, Lutris et Heroic."],
            ["Orka Drop", "Envoie des photos et des fichiers entre ton téléphone et l'ordinateur. Ouvre Orka Drop, scanne le code avec le téléphone et c'est tout. Sans appli, sans compte, sans câble, juste le même Wi-Fi."],
            ["Pilotes et jeux Windows", "Tu as une carte NVIDIA ? Le Centre OrkaLinux installe le bon pilote. Steam lance la plupart des jeux Windows grâce à Proton, et Bottles ouvre les autres programmes Windows."],
            ["Un double-clic suffit", "Tu as téléchargé un .exe ? Double-clique dessus : OrkaLinux l'ouvre dans Bottles, ou propose d'abord d'installer Bottles. Un fichier .deb s'ouvre dans Discover et s'installe avec un bouton."],
            ["Des milliers d'applis", "Discover inclut déjà Flathub. Hello propose aussi une liste toute prête dans Plus de logiciels : Steam, OBS, GIMP, Spotify, VS Code, Claude et d'autres. Coche ce qu'il te faut et installe tout d'un coup."],
            ["Première fois sous Linux ?", "Il n'y a pas de disque C: ici. Tes affaires sont dans ton dossier personnel : Téléchargements, Images, Documents. Prends les programmes dans Discover au lieu de chercher des installeurs sur le web."],
            ["Des fenêtres bien rangées", "Glisse une fenêtre vers le bord et elle prend la moitié de l'écran, dans un coin le quart. Avec Meta+T tu crées ta grille, puis tu y déposes les fenêtres en gardant Maj enfoncée."],
            ["Tout au même endroit", "Le Centre OrkaLinux montre ce qu'il y a dans ton ordinateur. Il y a aussi les pilotes, le pare-feu, le noyau et le nettoyage. Un souci ? Il réunit les journaux dans un seul fichier."],
            ["Captures et vidéos d'écran", "La touche Impr. écran fait une capture. Tu choisis une zone, une fenêtre ou tout l'écran, et tu peux dessiner dessus. Le même programme, Spectacle, enregistre aussi des vidéos."],
            ["Des mises à jour simples", "Un bouton du Centre met à jour le système et les applis. Les correctifs de sécurité et ceux d'OrkaLinux s'installent tout seuls. Quand une nouvelle version sort, Hello te dit ce qui a changé."],
            ["Ton téléphone sur le bureau", "KDE Connect affiche les notifications du téléphone, met la musique en pause quand on t'appelle et transforme le téléphone en pavé tactile. Installe KDE Connect sur le téléphone et associe-les."],
            ["Remonte le temps", "Sauvegarde OrkaLinux crée des points de restauration, par exemple chaque jour et avant les mises à jour. Quelque chose a cassé ? Choisis un jour et reviens en arrière. Tes fichiers personnels ne bougent pas."],
            ["Difficile à casser", "Le système ne démarre pas ? Choisis OrkaLinux Recovery dans le menu de démarrage. Il répare le démarrage, le noyau et les paquets. Cette clé USB peut aussi réinstaller le système en gardant tes fichiers."],
            ["En sécurité dès le départ", "Le pare-feu est actif dès le premier démarrage. Avec le chiffrement, personne ne lit ton disque sans le mot de passe, même sorti de l'ordinateur. Ne perds pas ce mot de passe."],
            ["Fait par une seule personne", "OrkaLinux est fait par _inc0gnit0. Un bug, une idée ou juste envie de parler ? Viens sur le Discord, le lien est dans Hello. Chaque message aide la prochaine version."],
            ["Presque fini", "Quand l'installateur a terminé, redémarre et retire la clé USB. Tu choisiras d'abord l'apparence du système. Une fois connecté, commence par Hello : les applis et les pilotes y sont. Merci d'avoir choisi OrkaLinux !"]
        ],
        "es": [
            ["Bienvenido a OrkaLinux", "Ponte cómodo, el instalador hace el resto. Suele tardar unos minutos, según el disco. Después reinicia, elige el aspecto y OrkaLinux Hello te enseñará dónde está todo."],
            ["Tu escritorio, tu diseño", "Hay seis diseños de panel para elegir. Se cambian con un clic en OrkaLinux Appearance. Tus aplicaciones y archivos se quedan como están."],
            ["Atajos que conviene saber", "Meta es la tecla con el logo de Windows. Meta+E abre tus archivos, Meta+V muestra todo lo que has copiado, Meta+L bloquea la pantalla y Meta+W muestra todas las ventanas. Meta+. abre los emojis."],
            ["Empieza a escribir", "Abre el menú y escribe. Encuentra aplicaciones, archivos y ajustes, hace cálculos y convierte unidades, por ejemplo 5 millas o 20 USD en EUR. Intro abre el primer resultado."],
            ["Orka Game Booster", "Se activa con tu juego: más rendimiento, sin notificaciones y los FPS en pantalla si quieres. Al salir, todo vuelve a como estaba. Encuentra solo los juegos de Steam, Lutris y Heroic."],
            ["Orka Drop", "Pasa fotos y archivos entre el teléfono y el ordenador. Abre Orka Drop, escanea el código con la cámara del teléfono y listo. Sin aplicación, sin cuenta y sin cable, solo la misma Wi-Fi."],
            ["Controladores y juegos de Windows", "¿Tienes una tarjeta NVIDIA? OrkaLinux Center instala el controlador correcto. Steam abre la mayoría de juegos de Windows con Proton, y Bottles abre otros programas de Windows."],
            ["El doble clic funciona", "¿Has descargado un .exe? Haz doble clic y OrkaLinux lo abre en Bottles, o te ofrece instalar Bottles antes. Un archivo .deb se abre en Discover y se instala con un botón."],
            ["Miles de aplicaciones", "Discover ya trae Flathub. En Hello también hay una lista preparada: Steam, OBS, GIMP, Spotify, VS Code, Claude y más. Marca lo que necesites e instálalo todo de una vez."],
            ["¿Primera vez en Linux?", "Aquí no hay disco C:. Tus cosas están en tu carpeta personal: Descargas, Imágenes, Documentos. Coge los programas de Discover en vez de buscar instaladores por la web."],
            ["Ventanas en orden", "Arrastra una ventana al borde y ocupa media pantalla, en la esquina un cuarto. Con Meta+T creas tu propia cuadrícula y luego sueltas las ventanas en ella manteniendo Mayús."],
            ["Todo en un solo sitio", "OrkaLinux Center muestra lo que hay en tu ordenador. También tiene controladores, cortafuegos, kernel y limpieza. ¿Algo falla? Reúne los registros en un solo archivo."],
            ["Capturas y grabaciones", "La tecla Impr Pant hace una captura. Eliges una zona, una ventana o toda la pantalla, y puedes dibujar encima. El mismo programa, Spectacle, también graba vídeo."],
            ["Actualizaciones sin complicaciones", "Un botón en Center actualiza el sistema y las aplicaciones. Los parches de seguridad y los de OrkaLinux se instalan solos. Cuando sale una versión nueva, Hello te cuenta qué ha cambiado."],
            ["Tu teléfono en el escritorio", "KDE Connect muestra las notificaciones del teléfono, pausa la música cuando te llaman y convierte el teléfono en un panel táctil. Instala KDE Connect en el teléfono y vincúlalos."],
            ["Vuelve atrás en el tiempo", "OrkaLinux Backup crea puntos de restauración, por ejemplo cada día y antes de actualizar. ¿Algo se ha roto? Elige un día y vuelve atrás. Tus archivos personales no se tocan."],
            ["Difícil de romper", "¿No arranca? Elige OrkaLinux Recovery en el menú de arranque. Repara el arranque, el kernel y los paquetes. Esta memoria USB también puede reinstalar el sistema y conservar tus archivos."],
            ["Seguro desde el principio", "El cortafuegos está activo desde el primer arranque. Con el cifrado, nadie lee tu disco sin la contraseña, ni sacándolo del ordenador. No pierdas esa contraseña."],
            ["Hecho por una sola persona", "OrkaLinux lo hace _inc0gnit0. ¿Un fallo, una idea o solo ganas de charlar? Pásate por Discord, el enlace está en Hello. Cada mensaje ayuda a la próxima versión."],
            ["Casi listo", "Cuando termine el instalador, reinicia y saca la memoria USB. Primero eliges el aspecto del sistema. Al iniciar sesión, empieza por Hello: ahí están las aplicaciones y los controladores. ¡Gracias por elegir OrkaLinux!"]
        ],
        "it": [
            ["Benvenuto in OrkaLinux", "Mettiti comodo, l'installer fa il resto. Di solito ci vogliono pochi minuti, a seconda del disco. Poi riavvia, scegli l'aspetto e OrkaLinux Hello ti mostrerà dove si trova tutto."],
            ["Il tuo desktop, a modo tuo", "Ci sono sei disposizioni del pannello tra cui scegliere. Le cambi con un clic in OrkaLinux Appearance. Le tue app e i tuoi file restano come sono."],
            ["Scorciatoie utili", "Meta è il tasto con il logo di Windows. Meta+E apre i tuoi file, Meta+V mostra tutto quello che hai copiato, Meta+L blocca lo schermo e Meta+W mostra tutte le finestre. Meta+. apre le emoji."],
            ["Inizia a scrivere", "Apri il menu e scrivi. Trova programmi, file e impostazioni, fa i calcoli e converte le unità, per esempio 5 miglia o 20 USD in EUR. Invio apre il primo risultato."],
            ["Orka Game Booster", "Si attiva insieme al gioco: più prestazioni, niente notifiche e gli FPS sullo schermo, se vuoi. Quando esci, tutto torna come prima. Trova da solo i giochi di Steam, Lutris e Heroic."],
            ["Orka Drop", "Passa foto e file tra telefono e computer. Apri Orka Drop, inquadra il codice con la fotocamera del telefono e basta. Niente app, account o cavi, solo lo stesso Wi-Fi."],
            ["Driver e giochi Windows", "Hai una scheda NVIDIA? OrkaLinux Center installa il driver giusto. Steam avvia la maggior parte dei giochi Windows con Proton, e Bottles apre gli altri programmi Windows."],
            ["Il doppio clic funziona", "Hai scaricato un .exe? Fai doppio clic e OrkaLinux lo apre in Bottles, oppure ti propone prima di installarlo. Un file .deb si apre in Discover e si installa con un pulsante."],
            ["Migliaia di app", "Discover include già Flathub. In Hello c'è anche una lista pronta: Steam, OBS, GIMP, Spotify, VS Code, Claude e altro. Spunta quello che ti serve e installa tutto in una volta."],
            ["Prima volta su Linux?", "Qui non c'è il disco C:. Le tue cose sono nella cartella personale: Scaricati, Immagini, Documenti. Prendi i programmi da Discover invece di cercare installer sui siti."],
            ["Finestre in ordine", "Trascina una finestra sul bordo e occupa metà schermo, nell'angolo un quarto. Con Meta+T crei la tua griglia, poi ci metti le finestre tenendo premuto Maiusc."],
            ["Tutto in un posto", "OrkaLinux Center mostra cosa c'è nel tuo computer. Trovi anche driver, firewall, kernel e pulizia. Qualcosa non va? Raccoglie i log in un unico file."],
            ["Schermate e registrazioni", "Il tasto Stamp fa una schermata. Scegli un'area, una finestra o tutto lo schermo e puoi disegnarci sopra. Lo stesso programma, Spectacle, registra anche video."],
            ["Aggiornamenti senza pensieri", "Un pulsante in Center aggiorna il sistema e le app. Le correzioni di sicurezza e quelle di OrkaLinux si installano da sole. Quando esce una nuova versione, Hello ti dice cosa è cambiato."],
            ["Il telefono sul desktop", "KDE Connect mostra le notifiche del telefono, mette in pausa la musica quando ti chiamano e trasforma il telefono in un touchpad. Installa KDE Connect sul telefono e associali."],
            ["Torna indietro nel tempo", "OrkaLinux Backup crea punti di ripristino, per esempio ogni giorno e prima degli aggiornamenti. Si è rotto qualcosa? Scegli un giorno e torna indietro. I tuoi file personali non vengono toccati."],
            ["Difficile da rompere", "Non si avvia? Scegli OrkaLinux Recovery nel menu di avvio. Ripara l'avvio, il kernel e i pacchetti. Questa chiavetta USB può anche reinstallare il sistema e conservare i tuoi file."],
            ["Al sicuro dall'inizio", "Il firewall è attivo dal primo avvio. Con la cifratura nessuno legge il tuo disco senza password, neanche togliendolo dal computer. Non perdere quella password."],
            ["Fatto da una sola persona", "OrkaLinux è fatto da _inc0gnit0. Hai trovato un bug, hai un'idea o vuoi solo parlare? Passa su Discord, il link è in Hello. Ogni messaggio aiuta la prossima versione."],
            ["Quasi finito", "Quando l'installer ha finito, riavvia e togli la chiavetta USB. Prima scegli l'aspetto del sistema. Dopo l'accesso parti da Hello: app e driver sono lì. Grazie per aver scelto OrkaLinux!"]
        ],
        "pt": [
            ["Boas-vindas ao OrkaLinux", "Relaxe, o instalador faz o resto. Normalmente leva alguns minutos, dependendo do disco. Depois reinicie, escolha a aparência, e o OrkaLinux Hello vai mostrar onde fica cada coisa."],
            ["Sua área de trabalho, seu layout", "São seis layouts de painel para escolher. Troque com um clique no OrkaLinux Appearance. Seus aplicativos e arquivos ficam como estão."],
            ["Atalhos que valem a pena", "Meta é a tecla com o logo do Windows. Meta+E abre seus arquivos, Meta+V mostra tudo o que você copiou, Meta+L bloqueia a tela e Meta+W mostra todas as janelas. Meta+. abre os emojis."],
            ["É só digitar", "Abra o menu e digite. Ele encontra programas, arquivos e configurações, faz contas e converte unidades, por exemplo 5 milhas ou 20 USD em BRL. Enter abre o primeiro resultado."],
            ["Orka Game Booster", "Ele liga junto com o jogo: mais desempenho, sem notificações e FPS na tela, se você quiser. Ao sair, tudo volta ao que era. Encontra sozinho os jogos da Steam, do Lutris e do Heroic."],
            ["Orka Drop", "Passe fotos e arquivos entre o celular e o computador. Abra o Orka Drop, escaneie o código com a câmera do celular e pronto. Sem app, sem conta e sem cabo, só o mesmo Wi-Fi."],
            ["Drivers e jogos de Windows", "Tem placa NVIDIA? O OrkaLinux Center instala o driver certo. A Steam roda a maioria dos jogos de Windows com o Proton, e o Bottles abre outros programas de Windows."],
            ["Clique duplo funciona", "Baixou um .exe? Dê um clique duplo e o OrkaLinux abre no Bottles, ou oferece instalar o Bottles antes. Um arquivo .deb abre no Discover e você instala com um botão."],
            ["Milhares de aplicativos", "O Discover já vem com o Flathub. O Hello também tem uma lista pronta: Steam, OBS, GIMP, Spotify, VS Code, Claude e mais. Marque o que precisar e instale tudo de uma vez."],
            ["Primeira vez no Linux?", "Aqui não existe disco C:. Suas coisas ficam na pasta pessoal: Downloads, Imagens, Documentos. Pegue os programas no Discover em vez de procurar instaladores em sites."],
            ["Janelas em ordem", "Arraste uma janela até a borda e ela ocupa metade da tela, no canto um quarto. Com Meta+T você cria sua própria grade e depois solta as janelas nela segurando Shift."],
            ["Tudo em um só lugar", "O OrkaLinux Center mostra o que há no seu computador. Também tem drivers, firewall, kernel e limpeza. Algo não funciona? Ele junta os logs em um único arquivo."],
            ["Capturas e gravações", "A tecla Print tira uma captura. Você escolhe uma área, uma janela ou a tela toda, e pode desenhar em cima. O mesmo programa, Spectacle, também grava vídeo."],
            ["Atualizações sem dor de cabeça", "Um botão no Center atualiza o sistema e os aplicativos. As correções de segurança e do OrkaLinux se instalam sozinhas. Quando sai uma versão nova, o Hello conta o que mudou."],
            ["Seu celular no desktop", "O KDE Connect mostra as notificações do celular, pausa a música quando alguém liga e transforma o celular em touchpad. Instale o KDE Connect no celular e emparelhe os dois."],
            ["Volte no tempo", "O OrkaLinux Backup cria pontos de restauração, por exemplo todo dia e antes das atualizações. Algo quebrou? Escolha um dia e volte. Seus arquivos pessoais não são tocados."],
            ["Difícil de quebrar", "Não liga? Escolha o OrkaLinux Recovery no menu de inicialização. Ele repara a inicialização, o kernel e os pacotes. Este pendrive também pode reinstalar o sistema e manter seus arquivos."],
            ["Seguro desde o início", "O firewall já vem ligado. Com a criptografia, ninguém lê seu disco sem a senha, nem tirando ele do computador. Não perca essa senha."],
            ["Feito por uma pessoa só", "O OrkaLinux é feito por _inc0gnit0. Achou um bug, tem uma ideia ou só quer conversar? Passe no Discord, o link está no Hello. Cada mensagem ajuda a próxima versão."],
            ["Quase lá", "Quando o instalador terminar, reinicie e tire o pendrive. Primeiro você escolhe a aparência do sistema. Depois de entrar, comece pelo Hello: aplicativos e drivers estão lá. Obrigado por escolher o OrkaLinux!"]
        ],
        "uk": [
            ["Вітаємо в OrkaLinux", "Влаштовуйтеся зручніше, встановлювач зробить решту. Зазвичай це займає кілька хвилин, залежно від диска. Потім перезапустіть, виберіть вигляд, і OrkaLinux Hello покаже, що де."],
            ["Стільниця на ваш смак", "Є шість варіантів панелі. Їх можна змінити одним клацанням в OrkaLinux Appearance. Ваші програми й файли залишаться без змін."],
            ["Корисні скорочення", "Meta це клавіша з логотипом Windows. Meta+E відкриває файли, Meta+V показує все скопійоване, Meta+L блокує екран, а Meta+W показує всі вікна разом. Meta+. відкриває емодзі."],
            ["Просто почніть писати", "Відкрийте меню й пишіть. Воно знайде програми, файли й налаштування, порахує приклад і переведе одиниці, наприклад 5 миль або 20 USD в UAH. Enter відкриває перший результат."],
            ["Orka Game Booster", "Вмикається разом із грою: більше продуктивності, жодних сповіщень і FPS на екрані, якщо хочете. Після виходу все повертається назад. Ігри зі Steam, Lutris і Heroic знаходить сам."],
            ["Orka Drop", "Передавайте фото й файли між телефоном і комп'ютером. Відкрийте Orka Drop, відскануйте код камерою телефона, і готово. Без програми, акаунта й кабелю, потрібен лише той самий Wi-Fi."],
            ["Драйвери та ігри з Windows", "Маєте відеокарту NVIDIA? OrkaLinux Center встановить потрібний драйвер. Steam запускає більшість ігор для Windows через Proton, а Bottles відкриває інші програми для Windows."],
            ["Подвійний клік працює", "Завантажили .exe? Клацніть двічі, і OrkaLinux відкриє його в Bottles або спершу запропонує встановити Bottles. Файл .deb відкриється в Discover, де його можна встановити однією кнопкою."],
            ["Тисячі програм", "Discover одразу має Flathub. У Hello також є готовий список: Steam, OBS, GIMP, Spotify, VS Code, Claude та інші. Позначте потрібне і встановіть усе за один раз."],
            ["Вперше на Linux?", "Тут немає диска C:. Ваші речі лежать у домашній теці: Завантаження, Зображення, Документи. Програми беріть у Discover, а не шукайте інсталятори на сайтах."],
            ["Порядок із вікнами", "Перетягніть вікно до краю, і воно займе пів екрана, у кут чверть. Через Meta+T можна зробити власну сітку, а потім кидати в неї вікна, тримаючи Shift."],
            ["Усе в одному місці", "OrkaLinux Center показує, що є у вашому комп'ютері. Там також драйвери, брандмауер, ядро й очищення. Щось не працює? Він збере журнали в один файл."],
            ["Знімки й запис екрана", "Клавіша Print робить знімок. Можна вибрати ділянку, вікно або весь екран і одразу щось домалювати. Та сама програма, Spectacle, записує й відео."],
            ["Оновлення без клопоту", "Одна кнопка в Center оновлює систему й програми. Виправлення безпеки та виправлення OrkaLinux встановлюються самі. Коли вийде нова версія, Hello розповість, що змінилося."],
            ["Телефон на стільниці", "KDE Connect показує сповіщення з телефона, ставить музику на паузу під час дзвінка й робить із телефона тачпад. Встановіть KDE Connect на телефон і з'єднайте пристрої."],
            ["Поверніться в минуле", "OrkaLinux Backup створює точки відновлення, наприклад щодня і перед оновленнями. Щось зламалося? Виберіть день і поверніться. Ваші власні файли не зачіпаються."],
            ["Важко зламати", "Система не запускається? Виберіть OrkaLinux Recovery у меню запуску. Він полагодить запуск, ядро й пакунки. Ця флешка також може встановити систему заново і зберегти ваші файли."],
            ["Безпечно від початку", "Брандмауер працює з першого запуску. Якщо ввімкнено шифрування, ніхто не прочитає диск без пароля, навіть вийнявши його з комп'ютера. Не загубіть цей пароль."],
            ["Робить одна людина", "OrkaLinux робить _inc0gnit0. Знайшли помилку, маєте ідею чи просто хочете поговорити? Заходьте в Discord, посилання є в Hello. Кожне повідомлення допомагає наступній версії."],
            ["Майже готово", "Коли встановлювач закінчить, перезапустіть комп'ютер і вийміть флешку. Спершу виберете вигляд системи. Після входу почніть з Hello: там програми й драйвери. Дякуємо, що вибрали OrkaLinux!"]
        ]
    })
    readonly property int count: 20
    readonly property int shown: Math.max(0, Math.min(count - 1, currentSlide))

    onShownChanged: if (activatedInCalamares) autoplay.restart()
    Timer {
        id: autoplay
        interval: 15000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.shown === presentation.count - 1 ? presentation.currentSlide = 1
                                                                  : presentation.goToNextSlide()
    }

    Rectangle {
        anchors.fill: parent
        color: "#0b0d1f"
        z: -3
    }

    Item {
        anchors.fill: parent
        clip: true
        z: -2
        Repeater {
            model: presentation.count
            Image {
                anchors.fill: parent
                readonly property int away: Math.abs(index - presentation.shown)
                readonly property bool near: away <= 1 || away >= presentation.count - 2
                source: near ? "slide" + (index + 1) + ".jpg" : ""
                asynchronous: true
                fillMode: Image.PreserveAspectCrop
                horizontalAlignment: Image.AlignRight
                smooth: true
                transformOrigin: Item.Right
                opacity: index === presentation.shown ? 1 : 0
                scale: index === presentation.shown ? 1.05 : 1
                Behavior on opacity { NumberAnimation { duration: 900; easing.type: Easing.InOutQuad } }
                Behavior on scale { NumberAnimation { duration: index === presentation.shown ? 15500 : 900 } }
            }
        }
    }

    Repeater {
        model: presentation.count
        Column {
            readonly property bool active: index === presentation.shown
            x: Math.max(32, presentation.width * 0.055) + (active ? 0 : -24)
            y: (presentation.height - height) / 2 - 10
            width: Math.max(250, presentation.width * 0.36)
            spacing: 14
            opacity: active ? 1 : 0
            Behavior on opacity {
                SequentialAnimation {
                    PauseAnimation { duration: active ? 300 : 0 }
                    NumberAnimation { duration: active ? 600 : 250 }
                }
            }
            Behavior on x {
                SequentialAnimation {
                    PauseAnimation { duration: 300 }
                    NumberAnimation { duration: 600; easing.type: Easing.OutCubic }
                }
            }

            Text {
                width: parent.width
                text: presentation.texts[presentation.lang][index][0]
                color: "#ffffff"
                font.pointSize: presentation.width < 800 ? 21 : 26
                font.bold: true
                wrapMode: Text.WordWrap
            }
            Text {
                width: parent.width
                text: presentation.texts[presentation.lang][index][1]
                color: "#c3c8e6"
                font.pointSize: 12.5
                lineHeight: 1.3
                wrapMode: Text.WordWrap
            }
        }
    }

    Row {
        x: Math.max(32, presentation.width * 0.055)
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 26
        spacing: 6
        Repeater {
            model: presentation.count
            Rectangle {
                width: index === presentation.shown ? 20 : 6
                height: 6
                radius: 3
                color: index === presentation.shown ? "#ffffff" : "#55ffffff"
                Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
            }
        }
    }

    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }
    Slide { }

    function onActivate() { presentation.currentSlide = 0; }
    function onLeave() { }
}
