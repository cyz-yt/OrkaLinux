import io.calamares.ui 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.3
import QtQuick.Controls.Basic as C

OrkaPage {
    id: page
    readonly property bool failed: (config.failureMessage || "") !== "" || (config.failureDetails || "") !== ""
    texts: ({
        "en": ["", "", "%1 is installed!", "Take out the USB stick when the computer restarts. Then you'll pick how the system looks, and OrkaLinux Hello will show you around.",
               "The installation didn't work", "Close the installer and try again. The details are below.", "Restart now", "Turn this off to stay in the live system."],
        "pl": ["", "", "%1 jest zainstalowany!", "Wyjmij pendrive'a, gdy komputer będzie się uruchamiał ponownie. Potem wybierzesz wygląd systemu, a OrkaLinux Hello pokaże ci, co i gdzie.",
               "Instalacja się nie udała", "Zamknij instalator i spróbuj jeszcze raz. Szczegóły są poniżej.", "Uruchom ponownie teraz", "Wyłącz, żeby zostać w systemie z pendrive'a."],
        "de": ["", "", "%1 ist installiert!", "Zieh den USB-Stick ab, wenn der Computer neu startet. Danach wählst du das Aussehen, und OrkaLinux Hello zeigt dir alles.",
               "Die Installation hat nicht geklappt", "Schließe das Installationsprogramm und versuch es noch einmal. Einzelheiten stehen unten.", "Jetzt neu starten", "Ausschalten, um im Live-System zu bleiben."],
        "fr": ["", "", "%1 est installé !", "Retire la clé USB quand l'ordinateur redémarre. Tu choisiras ensuite l'apparence du système et OrkaLinux Hello te fera visiter.",
               "L'installation a échoué", "Ferme l'installateur et réessaie. Les détails sont en dessous.", "Redémarrer maintenant", "Désactive pour rester dans le système live."],
        "es": ["", "", "¡%1 está instalado!", "Quita el USB cuando el ordenador se reinicie. Después elegirás el aspecto del sistema y OrkaLinux Hello te lo enseñará todo.",
               "La instalación no ha funcionado", "Cierra el instalador y vuelve a intentarlo. Los detalles están abajo.", "Reiniciar ahora", "Desactívalo para quedarte en el sistema del USB."],
        "it": ["", "", "%1 è installato!", "Togli la chiavetta USB quando il computer si riavvia. Poi sceglierai l'aspetto del sistema e OrkaLinux Hello ti farà vedere tutto.",
               "L'installazione non è riuscita", "Chiudi il programma di installazione e riprova. I dettagli sono qui sotto.", "Riavvia ora", "Disattiva per restare nel sistema live."],
        "pt": ["", "", "O %1 está instalado!", "Tire o pendrive quando o computador reiniciar. Depois você escolhe a aparência do sistema, e o OrkaLinux Hello mostra tudo.",
               "A instalação não deu certo", "Feche o instalador e tente de novo. Os detalhes estão abaixo.", "Reiniciar agora", "Desligue para continuar no sistema do pendrive."],
        "uk": ["", "", "%1 встановлено!", "Вийміть флешку, коли комп'ютер перезапускатиметься. Потім виберете вигляд системи, а OrkaLinux Hello усе покаже.",
               "Встановлення не вдалося", "Закрийте встановлювач і спробуйте ще раз. Подробиці нижче.", "Перезапустити зараз", "Вимкніть, щоб лишитися в системі з флешки."]
    })

    property bool reached: false
    Connections {
        target: ViewManager
        function onCurrentStepIndexChanged() {
            if (ViewManager.currentStepIndex === ViewManager.rowCount() - 1)
                page.reached = true;
        }
    }
    Connections {
        target: Qt.application
        function onAboutToQuit() {
            if (page.reached && !page.failed && config.restartNowWanted)
                config.doRestart(true);
        }
    }

    ColumnLayout {
        anchors.centerIn: parent
        width: Math.min(parent.width, 600)
        spacing: 10

        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 84
            Layout.preferredHeight: 84
            radius: 42
            readonly property color ink: page.failed ? page.errorColor : page.okColor
            color: Qt.rgba(ink.r, ink.g, ink.b, 0.18)
            Canvas {
                anchors.fill: parent
                property bool bad: page.failed
                property color ink: parent.ink
                onBadChanged: requestPaint()
                onInkChanged: requestPaint()
                onPaint: {
                    var c = getContext("2d");
                    c.reset();
                    c.strokeStyle = ink;
                    c.lineWidth = 6;
                    c.lineCap = "round";
                    c.lineJoin = "round";
                    c.beginPath();
                    if (bad) {
                        c.moveTo(30, 30); c.lineTo(54, 54);
                        c.moveTo(54, 30); c.lineTo(30, 54);
                    } else {
                        c.moveTo(27, 43); c.lineTo(38, 54); c.lineTo(58, 31);
                    }
                    c.stroke();
                }
            }
        }
        Text {
            Layout.fillWidth: true
            Layout.topMargin: 8
            horizontalAlignment: Text.AlignHCenter
            text: page.failed ? page.tr[4] : page.tr[2].arg(page.system)
            color: page.textColor
            font.pointSize: 21
            font.bold: true
            wrapMode: Text.WordWrap
        }
        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: page.failed ? page.tr[5] : page.tr[3]
            color: page.mutedColor
            font.pointSize: 10.5
            wrapMode: Text.WordWrap
        }

        Rectangle {
            visible: page.failed
            Layout.fillWidth: true
            Layout.topMargin: 10
            Layout.preferredHeight: Math.min(why.implicitHeight + 32, 190)
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: Qt.rgba(page.errorColor.r, page.errorColor.g, page.errorColor.b, 0.55)
            Flickable {
                anchors.fill: parent
                anchors.margins: 16
                clip: true
                contentHeight: why.implicitHeight
                boundsBehavior: Flickable.StopAtBounds
                C.ScrollBar.vertical: C.ScrollBar { policy: C.ScrollBar.AsNeeded }
                Text {
                    id: why
                    width: parent.width - 12
                    text: (config.failureMessage || "") + "\n" + (config.failureDetails || "")
                    textFormat: Text.PlainText
                    color: page.textColor
                    font.pointSize: 10
                    wrapMode: Text.Wrap
                }
            }
        }

        Rectangle {
            id: restart
            visible: !page.failed
            Layout.fillWidth: true
            Layout.topMargin: 14
            Layout.preferredHeight: 66
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: mouse.containsMouse || activeFocus ? page.accent : page.cardBorder
            activeFocusOnTab: true
            function flip() { config.restartNowWanted = !config.restartNowWanted; }
            Keys.onSpacePressed: flip()
            Column {
                x: 18
                width: parent.width - 100
                anchors.verticalCenter: parent.verticalCenter
                spacing: 2
                Text {
                    width: parent.width
                    text: page.tr[6]
                    color: page.textColor
                    font.pointSize: 10.5
                    font.bold: true
                    elide: Text.ElideRight
                }
                Text {
                    width: parent.width
                    text: page.tr[7]
                    color: page.mutedColor
                    font.pointSize: 9.5
                    elide: Text.ElideRight
                }
            }
            OrkaSwitch {
                anchors.right: parent.right
                anchors.rightMargin: 18
                anchors.verticalCenter: parent.verticalCenter
                on: config.restartNowWanted
            }
            MouseArea {
                id: mouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: restart.flip()
            }
        }
    }
}
