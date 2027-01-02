import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.3
import QtQuick.Layouts 1.3

Rectangle {
    id: navigationBar
    color: "#0f1120"
    height: 64
    implicitHeight: 64

    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)
    readonly property color strongText: "#fffffe"
    readonly property bool lastStep: ViewManager.currentStepIndex === ViewManager.rowCount() - 1
    property int countdown: -1
    readonly property bool atSummary: ViewManager.currentStepIndex === ViewManager.rowCount() - 3
    readonly property bool installing: ViewManager.currentStepIndex === ViewManager.rowCount() - 2

    property string jobName: ""
    property int jobIndex: 0
    property int jobCount: 0
    Timer {
        interval: 1500
        repeat: true
        triggeredOnStart: true
        running: navigationBar.installing
        onTriggered: navigationBar.readJob()
    }
    function readJob() {
        var x = new XMLHttpRequest();
        x.onreadystatechange = function() {
            if (x.readyState !== XMLHttpRequest.DONE)
                return;
            var t = x.responseText || "";
            var i = t.lastIndexOf("Starting ");
            while (i >= 0) {
                var line = t.substring(i, t.indexOf("\n", i) < 0 ? t.length : t.indexOf("\n", i));
                var m = /^Starting (?:job|EMERGENCY JOB)\s+"?(.*?)"?\s*\(\s*(\d+)\s*\/\s*(\d+)\s*\)/.exec(line);
                if (m) {
                    navigationBar.jobName = m[1].replace(/\.+$/, "");
                    navigationBar.jobIndex = parseInt(m[2]);
                    navigationBar.jobCount = parseInt(m[3]);
                    return;
                }
                i = i > 0 ? t.lastIndexOf("Starting ", i - 1) : -1;
            }
        };
        x.open("GET", "file:///root/.cache/calamares/session.log");
        x.send();
    }
    Connections {
        target: ViewManager
        function onCurrentStepIndexChanged() { navigationBar.cancelCountdown() }
    }
    readonly property string lang: {
        var b = ViewManager.backLabel.replace("&", "").trim();
        var known = { "Wstecz": "pl", "Zurück": "de", "Précédent": "fr", "Atrás": "es", "Retroceder": "es",
                      "Indietro": "it", "Voltar": "pt", "Назад": "uk" };
        return known[b] || "en";
    }
    Timer {
        id: tick
        interval: 1000
        repeat: true
        onTriggered: {
            navigationBar.countdown--;
            if (navigationBar.countdown <= 0) {
                stop();
                navigationBar.countdown = -1;
                ViewManager.next();
            }
        }
    }
    function startOrNext() {
        if (atSummary) {
            alongside = (Global.value("partitionChoices") || {}).install === "alongside";
            countdown = 3;
            tick.start();
        } else {
            ViewManager.next();
        }
    }
    function cancelCountdown() {
        tick.stop();
        countdown = -1;
    }
    readonly property bool counting: countdown >= 0
    readonly property var texts: ({
        "pl": ["Uwaga! Zaraz zmiany trafią na dysk – dane z wybranych partycji znikną na zawsze. Start za %1…", "Anuluj", "Zakończ", "Instalacja trwa. Nie wyłączaj komputera – w tym czasie możesz poczytać, co jest w OrkaLinux.", "Krok %1 z %2: %3"],
        "de": ["Achtung! Gleich wird auf die Festplatte geschrieben – Daten auf den gewählten Partitionen sind dann weg. Start in %1…", "Abbrechen", "Fertig", "Die Installation läuft. Schalte den Computer nicht aus – inzwischen kannst du lesen, was in OrkaLinux steckt.", "Schritt %1 von %2: %3"],
        "fr": ["Attention ! Le disque va être modifié – les données des partitions choisies seront perdues. Début dans %1…", "Annuler", "Terminer", "L'installation est en cours. N'éteins pas l'ordinateur – en attendant, découvre ce qu'il y a dans OrkaLinux.", "Étape %1 sur %2 : %3"],
        "es": ["¡Atención! Los cambios se van a escribir en el disco – los datos de las particiones elegidas se perderán para siempre. Empieza en %1…", "Cancelar", "Finalizar", "La instalación está en marcha. No apagues el ordenador – mientras tanto, mira lo que trae OrkaLinux.", "Paso %1 de %2: %3"],
        "it": ["Attenzione! Le modifiche stanno per essere scritte sul disco – i dati delle partizioni scelte andranno persi per sempre. Inizio tra %1…", "Annulla", "Fine", "L'installazione è in corso. Non spegnere il computer – nel frattempo scopri cosa c'è in OrkaLinux.", "Passo %1 di %2: %3"],
        "pt": ["Atenção! As alterações vão ser gravadas no disco – os dados das partições escolhidas serão perdidos para sempre. Começa em %1…", "Cancelar", "Concluir", "A instalação está em andamento. Não desligue o computador – enquanto isso, veja o que vem no OrkaLinux.", "Etapa %1 de %2: %3"],
        "uk": ["Увага! Зараз зміни буде записано на диск – дані з вибраних розділів зникнуть назавжди. Початок через %1…", "Скасувати", "Завершити", "Триває встановлення. Не вимикайте комп'ютер – тим часом подивіться, що є в OrkaLinux.", "Крок %1 з %2: %3"],
        "en": ["Warning! Changes are about to be written to the disk – data on the chosen partitions will be gone for good. Starting in %1…", "Cancel", "Done", "Installing. Don't turn off the computer – in the meantime, have a look at what's in OrkaLinux.", "Step %1 of %2: %3"]
    })
    readonly property var tr: texts[lang] || texts["en"]
    property bool alongside: false
    readonly property var alongsideTexts: ({
        "pl": "OrkaLinux zainstaluje się obok obecnego systemu. Twoje pliki zostają, tylko nie wyłączaj komputera. Start za %1…",
        "de": "OrkaLinux wird neben dem jetzigen System installiert. Deine Dateien bleiben, schalte nur den Computer nicht aus. Start in %1…",
        "fr": "OrkaLinux va s'installer à côté du système actuel. Tes fichiers restent, n'éteins juste pas l'ordinateur. Début dans %1…",
        "es": "OrkaLinux se va a instalar junto al sistema actual. Tus archivos se quedan, solo no apagues el ordenador. Empieza en %1…",
        "it": "OrkaLinux sarà installato accanto al sistema attuale. I tuoi file restano, basta non spegnere il computer. Inizio tra %1…",
        "pt": "O OrkaLinux vai ser instalado ao lado do sistema atual. Os seus dados ficam, só não desligue o computador. Começa em %1…",
        "uk": "OrkaLinux буде встановлено поруч із поточною системою. Ваші файли залишаться, лише не вимикайте комп'ютер. Початок через %1…",
        "en": "OrkaLinux will be installed next to your current system. Your files stay, just don't turn off the computer. Starting in %1…"
    })
    readonly property string warningText: alongside ? (alongsideTexts[lang] || alongsideTexts["en"]) : tr[0]
    readonly property string cancelLabel: tr[1]
    readonly property string doneLabel: tr[2]
    readonly property string installingText: tr[3]
    readonly property var jobNames: ({
        "en": { "unpackfs": "Copying the system to the disk", "mount": "Connecting the partitions", "luksbootkeyfile": "Setting up disk encryption", "fstab": "Saving the list of partitions", "localecfg": "Setting the language", "displaymanager": "Setting up the login screen", "networkcfg": "Saving network settings", "hwclock": "Setting the clock", "services-systemd": "Turning on system services", "grubcfg": "Configuring the boot menu", "bootloader": "Installing the bootloader", "packages": "Removing the installer from the new system", "plymouthcfg": "Setting up the start screen", "initramfscfg": "Preparing the boot image" },
        "pl": { "unpackfs": "Kopiowanie systemu na dysk", "mount": "Podłączanie partycji", "luksbootkeyfile": "Ustawianie szyfrowania dysku", "fstab": "Zapisywanie listy partycji", "localecfg": "Ustawianie języka", "displaymanager": "Ustawianie ekranu logowania", "networkcfg": "Zapisywanie ustawień sieci", "hwclock": "Ustawianie zegara", "services-systemd": "Włączanie usług systemu", "grubcfg": "Konfiguracja menu startowego", "bootloader": "Instalacja programu rozruchowego", "packages": "Usuwanie instalatora z nowego systemu", "plymouthcfg": "Ustawianie ekranu startowego", "initramfscfg": "Przygotowanie obrazu startowego" },
        "de": { "unpackfs": "System wird auf die Festplatte kopiert", "mount": "Partitionen werden eingebunden", "luksbootkeyfile": "Verschlüsselung wird eingerichtet", "fstab": "Partitionsliste wird gespeichert", "localecfg": "Sprache wird eingestellt", "displaymanager": "Anmeldebildschirm wird eingerichtet", "networkcfg": "Netzwerkeinstellungen werden gespeichert", "hwclock": "Uhr wird gestellt", "services-systemd": "Systemdienste werden aktiviert", "grubcfg": "Startmenü wird konfiguriert", "bootloader": "Bootloader wird installiert", "packages": "Installer wird aus dem neuen System entfernt", "plymouthcfg": "Startbildschirm wird eingerichtet", "initramfscfg": "Startabbild wird vorbereitet" },
        "fr": { "unpackfs": "Copie du système sur le disque", "mount": "Montage des partitions", "luksbootkeyfile": "Configuration du chiffrement du disque", "fstab": "Enregistrement de la liste des partitions", "localecfg": "Réglage de la langue", "displaymanager": "Configuration de l'écran de connexion", "networkcfg": "Enregistrement des paramètres réseau", "hwclock": "Réglage de l'horloge", "services-systemd": "Activation des services système", "grubcfg": "Configuration du menu de démarrage", "bootloader": "Installation du chargeur de démarrage", "packages": "Suppression de l'installateur du nouveau système", "plymouthcfg": "Configuration de l'écran de démarrage", "initramfscfg": "Préparation de l'image de démarrage" },
        "es": { "unpackfs": "Copiando el sistema al disco", "mount": "Montando las particiones", "luksbootkeyfile": "Configurando el cifrado del disco", "fstab": "Guardando la lista de particiones", "localecfg": "Configurando el idioma", "displaymanager": "Configurando la pantalla de inicio de sesión", "networkcfg": "Guardando los ajustes de red", "hwclock": "Ajustando el reloj", "services-systemd": "Activando los servicios del sistema", "grubcfg": "Configurando el menú de arranque", "bootloader": "Instalando el gestor de arranque", "packages": "Quitando el instalador del sistema nuevo", "plymouthcfg": "Configurando la pantalla de arranque", "initramfscfg": "Preparando la imagen de arranque" },
        "it": { "unpackfs": "Copia del sistema sul disco", "mount": "Montaggio delle partizioni", "luksbootkeyfile": "Configurazione della cifratura del disco", "fstab": "Salvataggio dell'elenco delle partizioni", "localecfg": "Impostazione della lingua", "displaymanager": "Configurazione della schermata di accesso", "networkcfg": "Salvataggio delle impostazioni di rete", "hwclock": "Impostazione dell'orologio", "services-systemd": "Attivazione dei servizi di sistema", "grubcfg": "Configurazione del menu di avvio", "bootloader": "Installazione del bootloader", "packages": "Rimozione dell'installer dal nuovo sistema", "plymouthcfg": "Configurazione della schermata di avvio", "initramfscfg": "Preparazione dell'immagine di avvio" },
        "pt": { "unpackfs": "Copiando o sistema para o disco", "mount": "Montando as partições", "luksbootkeyfile": "Configurando a criptografia do disco", "fstab": "Salvando a lista de partições", "localecfg": "Configurando o idioma", "displaymanager": "Configurando a tela de login", "networkcfg": "Salvando as configurações de rede", "hwclock": "Ajustando o relógio", "services-systemd": "Ativando os serviços do sistema", "grubcfg": "Configurando o menu de inicialização", "bootloader": "Instalando o carregador de inicialização", "packages": "Removendo o instalador do novo sistema", "plymouthcfg": "Configurando a tela de inicialização", "initramfscfg": "Preparando a imagem de inicialização" },
        "uk": { "unpackfs": "Копіювання системи на диск", "mount": "Підключення розділів", "luksbootkeyfile": "Налаштування шифрування диска", "fstab": "Збереження списку розділів", "localecfg": "Налаштування мови", "displaymanager": "Налаштування екрана входу", "networkcfg": "Збереження налаштувань мережі", "hwclock": "Налаштування годинника", "services-systemd": "Увімкнення системних служб", "grubcfg": "Налаштування меню завантаження", "bootloader": "Встановлення завантажувача", "packages": "Видалення інсталятора з нової системи", "plymouthcfg": "Налаштування екрана запуску", "initramfscfg": "Підготовка образу запуску" }
    })
    readonly property string statusText: jobCount > 0
        ? tr[4].arg(jobIndex).arg(jobCount).arg((jobNames[lang] || jobNames["en"])[jobName] || jobName) : installingText

    Rectangle {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        height: 1
        color: "#1c1f38"
    }

    component NavButton: Rectangle {
        id: btn
        property string label: ""
        property bool primary: false
        property bool flat: false
        signal clicked()

        implicitWidth: Math.max(110, caption.implicitWidth + 40)
        implicitHeight: 38
        radius: 19
        opacity: enabled ? 1.0 : 0.35
        color: primary ? (mouse.containsMouse ? Qt.lighter(navigationBar.accent, 1.12) : navigationBar.accent)
                       : (mouse.containsMouse && !flat ? "#1f2340" : "transparent")
        border.width: (primary || flat) ? 0 : 1
        border.color: "#3a4070"

        Behavior on color { ColorAnimation { duration: 120 } }

        Text {
            id: caption
            anchors.centerIn: parent
            text: btn.label.replace("&", "")
            color: btn.primary ? "#ffffff" : (btn.flat ? (mouse.containsMouse ? navigationBar.strongText : "#8a90b8") : "#eceefa")
            font.pointSize: 10
            font.bold: btn.primary
        }

        MouseArea {
            id: mouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: btn.enabled
            cursorShape: Qt.PointingHandCursor
            onClicked: btn.clicked()
        }
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 22
        spacing: 10

        NavButton {
            label: ViewManager.quitLabel
            enabled: ViewManager.quitEnabled
            visible: ViewManager.quitVisible && !navigationBar.lastStep && !navigationBar.counting
            onClicked: ViewManager.quit()
        }

        Text {
            visible: navigationBar.installing && !navigationBar.lastStep
            Layout.fillWidth: true
            Layout.leftMargin: 6
            text: navigationBar.statusText
            color: "#a0a6c4"
            font.pointSize: 10
            wrapMode: Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
        }

        Text {
            visible: navigationBar.counting
            Layout.fillWidth: true
            Layout.leftMargin: 6
            text: navigationBar.warningText.arg(navigationBar.countdown)
            color: navigationBar.alongside ? navigationBar.strongText : "#ff5c6c"
            font.pointSize: 10
            font.bold: true
            wrapMode: Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
        }

        Item { Layout.fillWidth: true; visible: !navigationBar.counting && !navigationBar.installing }

        NavButton {
            label: navigationBar.cancelLabel
            primary: true
            visible: navigationBar.counting
            onClicked: navigationBar.cancelCountdown()
        }

        NavButton {
            label: ViewManager.backLabel
            enabled: ViewManager.backEnabled
            visible: ViewManager.backAndNextVisible && !navigationBar.lastStep && !navigationBar.counting
            onClicked: ViewManager.back()
        }

        NavButton {
            label: ViewManager.nextLabel
            primary: true
            enabled: ViewManager.nextEnabled
            visible: ViewManager.backAndNextVisible && !navigationBar.lastStep && !navigationBar.counting
            onClicked: navigationBar.startOrNext()
        }

        NavButton {
            label: navigationBar.doneLabel
            primary: true
            visible: navigationBar.lastStep
            onClicked: ViewManager.quit()
        }
    }
}
