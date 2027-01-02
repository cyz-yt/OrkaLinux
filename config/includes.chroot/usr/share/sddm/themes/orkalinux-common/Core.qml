import QtQuick
import "Day.js" as Day

Item {
    id: core
    property var input: null            // pole hasła motywu
    property alias look: colors          // kolory: ciemne albo jasne
    Look { id: colors }
    signal rejected()
    signal accepted()

    readonly property string lang: {
        var ui = Qt.locale().uiLanguages
        return (ui && ui.length ? ui[0] : Qt.locale().name).substring(0, 2)
    }
    readonly property var uiLocale: {
        var ui = Qt.locale().uiLanguages
        return ui && ui.length ? Qt.locale(ui[0].replace("-", "_")) : Qt.locale()
    }
    readonly property var texts: ({
        "pl": { password: "Hasło", failed: "Złe hasło, spróbuj jeszcze raz", hello: "Cześć, %1", user: "użytkownik", session: "sesja",
                keyboard: "klawiatura", suspend: "Uśpij", reboot: "Uruchom ponownie", shutdown: "Wyłącz", caps: "Caps Lock jest włączony", checking: "Sprawdzam…" },
        "de": { password: "Passwort", failed: "Falsches Passwort, versuch es nochmal", hello: "Hallo, %1", user: "Benutzer", session: "Sitzung",
                keyboard: "Tastatur", suspend: "Standby", reboot: "Neu starten", shutdown: "Ausschalten", caps: "Feststelltaste ist an", checking: "Wird geprüft…" },
        "fr": { password: "Mot de passe", failed: "Mauvais mot de passe, réessaie", hello: "Salut, %1", user: "utilisateur", session: "session",
                keyboard: "clavier", suspend: "Veille", reboot: "Redémarrer", shutdown: "Éteindre", caps: "Verr. Maj est activé", checking: "Vérification…" },
        "es": { password: "Contraseña", failed: "Contraseña incorrecta, inténtalo otra vez", hello: "Hola, %1", user: "usuario", session: "sesión",
                keyboard: "teclado", suspend: "Suspender", reboot: "Reiniciar", shutdown: "Apagar", caps: "Bloq Mayús está activado", checking: "Comprobando…" },
        "it": { password: "Password", failed: "Password sbagliata, riprova", hello: "Ciao, %1", user: "utente", session: "sessione",
                keyboard: "tastiera", suspend: "Sospendi", reboot: "Riavvia", shutdown: "Spegni", caps: "Il blocco maiuscole è attivo", checking: "Verifica…" },
        "pt": { password: "Senha", failed: "Senha errada, tente de novo", hello: "Olá, %1", user: "usuário", session: "sessão",
                keyboard: "teclado", suspend: "Suspender", reboot: "Reiniciar", shutdown: "Desligar", caps: "Caps Lock está ativado", checking: "Verificando…" },
        "uk": { password: "Пароль", failed: "Неправильний пароль, спробуйте ще раз", hello: "Привіт, %1", user: "користувач", session: "сеанс",
                keyboard: "клавіатура", suspend: "Сон", reboot: "Перезапустити", shutdown: "Вимкнути", caps: "Caps Lock увімкнено", checking: "Перевірка…" },
        "en": { password: "Password", failed: "Wrong password, try again", hello: "Hello, %1", user: "user", session: "session",
                keyboard: "keyboard", suspend: "Sleep", reboot: "Restart", shutdown: "Shut down", caps: "Caps Lock is on", checking: "Checking…" }
    })
    readonly property var t: texts[lang] !== undefined ? texts[lang] : texts["en"]

    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    readonly property int userCount: users.count
    readonly property int sessionCount: sessions.count
    property string userName: ""
    property string userReal: ""
    property string userIcon: ""
    property string sessionName: ""
    readonly property int layoutCount: keyboard.layouts ? keyboard.layouts.length : 0
    readonly property string layoutName: layoutCount > 1 && keyboard.layouts[keyboard.currentLayout]
        ? String(keyboard.layouts[keyboard.currentLayout].shortName).toUpperCase() : ""

    function nextUser() {
        if (busy || users.count < 2)
            return
        userIndex = (userIndex + 1) % users.count
        failed = false
        focusInput()
    }
    function nextSession() {
        if (sessions.count > 1)
            sessionIndex = (sessionIndex + 1) % sessions.count
        focusInput()
    }
    function nextLayout() {
        if (layoutCount > 1)
            keyboard.currentLayout = (keyboard.currentLayout + 1) % layoutCount
        focusInput()
    }
    function power(act) {
        if (act === 0 && sddm.canSuspend) sddm.suspend()
        else if (act === 1 && sddm.canReboot) sddm.reboot()
        else if (act === 2 && sddm.canPowerOff) sddm.powerOff()
    }
    function focusInput() {
        if (input)
            input.forceActiveFocus()
    }

    Repeater {
        id: users
        model: userModel
        Item {
            property bool current: index === core.userIndex
            function pick() {
                core.userName = model.name
                core.userReal = (model.realName && model.realName.length > 0) ? model.realName : model.name
                core.userIcon = model.icon ? String(model.icon) : ""
            }
            onCurrentChanged: if (current) pick()
            Component.onCompleted: if (current) pick()
        }
    }
    Repeater {
        id: sessions
        model: sessionModel
        Item {
            property bool current: index === core.sessionIndex
            onCurrentChanged: if (current) core.sessionName = model.name
            Component.onCompleted: if (current) core.sessionName = model.name
        }
    }

    property bool failed: false
    property bool busy: false
    readonly property string status: busy ? t.checking : (failed ? t.failed : (keyboard.capsLock ? t.caps : ""))
    readonly property color statusColor: busy ? look.soft : (failed ? look.bad : look.warn)

    function login() {
        if (busy || !input)
            return
        busy = true
        failed = false
        sddm.login(userName, input.text, sessionIndex)
    }
    Connections {
        target: sddm
        function onLoginFailed() {
            core.busy = false
            core.failed = true
            core.input.text = ""
            core.focusInput()
            core.rejected()
        }
        function onLoginSucceeded() { core.accepted() }
    }

    property date now: new Date()
    readonly property string time: now.toLocaleTimeString(Qt.locale(), "HH:mm")
    readonly property string day: Day.full(now, uiLocale, lang)
    Timer {
        interval: 1000; running: true; repeat: true
        onTriggered: core.now = new Date()
    }
}
