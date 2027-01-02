import io.calamares.core 1.0
import io.calamares.ui 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.3
import QtQuick.Controls.Basic as C

Rectangle {
    id: page
    color: "#0f1120"

    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)
    readonly property color textColor: "#eceefa"
    readonly property color mutedColor: "#a0a6c4"
    readonly property color errorColor: "#ff6b7d"
    readonly property color warnColor: "#ffb547"
    readonly property color okColor: "#3ddc97"

    readonly property string lang: {
        var b = ViewManager.backLabel.replace("&", "").trim();
        var known = { "Wstecz": "pl", "Zurück": "de", "Précédent": "fr", "Atrás": "es", "Retroceder": "es",
                      "Indietro": "it", "Voltar": "pt", "Назад": "uk" };
        return known[b] || "en";
    }
    readonly property var texts: ({
        "en": ["Welcome to %1!", "A few questions and it's yours. Nothing changes on the disk until the last step.", "Language",
               "This computer isn't ready yet", "Fix what's on the list and open the installer again.",
               "You can install, but check this first", "None of this blocks the installation.",
               "This computer is ready", "Everything %1 needs is here. Click Next.", "Checking this computer…"],
        "pl": ["Witaj w %1!", "Kilka pytań i gotowe. Do ostatniego kroku nic się nie zmienia na dysku.", "Język",
               "Ten komputer nie jest jeszcze gotowy", "Popraw to, co jest na liście, i otwórz instalator jeszcze raz.",
               "Możesz instalować, ale najpierw zerknij tutaj", "Nic z tego nie blokuje instalacji.",
               "Ten komputer jest gotowy", "Jest wszystko, czego potrzebuje %1. Kliknij Dalej.", "Sprawdzam komputer…"],
        "de": ["Willkommen bei %1!", "Ein paar Fragen und fertig. Bis zum letzten Schritt ändert sich nichts auf der Festplatte.", "Sprache",
               "Dieser Computer ist noch nicht bereit", "Behebe, was auf der Liste steht, und öffne das Installationsprogramm noch einmal.",
               "Du kannst installieren, schau aber erst hier", "Nichts davon verhindert die Installation.",
               "Dieser Computer ist bereit", "Alles, was %1 braucht, ist da. Klick auf Weiter.", "Ich prüfe den Computer…"],
        "fr": ["Bienvenue dans %1 !", "Quelques questions et c'est prêt. Rien ne change sur le disque avant la dernière étape.", "Langue",
               "Cet ordinateur n'est pas encore prêt", "Règle ce qui est dans la liste, puis rouvre l'installateur.",
               "Tu peux installer, mais regarde d'abord ceci", "Rien de tout ça ne bloque l'installation.",
               "Cet ordinateur est prêt", "Tout ce qu'il faut à %1 est là. Clique sur Suivant.", "Vérification de l'ordinateur…"],
        "es": ["¡Te damos la bienvenida a %1!", "Unas preguntas y listo. Nada cambia en el disco hasta el último paso.", "Idioma",
               "Este ordenador aún no está listo", "Arregla lo que hay en la lista y vuelve a abrir el instalador.",
               "Puedes instalar, pero mira esto antes", "Nada de esto impide la instalación.",
               "Este ordenador está listo", "Tiene todo lo que %1 necesita. Pulsa Siguiente.", "Comprobando el ordenador…"],
        "it": ["Ti diamo il benvenuto in %1!", "Qualche domanda ed è fatta. Sul disco non cambia nulla fino all'ultimo passo.", "Lingua",
               "Questo computer non è ancora pronto", "Sistema quello che c'è nell'elenco e riapri il programma di installazione.",
               "Puoi installare, ma prima guarda qui", "Niente di tutto questo blocca l'installazione.",
               "Questo computer è pronto", "C'è tutto quello che serve a %1. Fai clic su Avanti.", "Controllo il computer…"],
        "pt": ["Boas-vindas ao %1!", "Algumas perguntas e pronto. Nada muda no disco até a última etapa.", "Idioma",
               "Este computador ainda não está pronto", "Resolva o que está na lista e abra o instalador de novo.",
               "Dá para instalar, mas veja isto antes", "Nada disso impede a instalação.",
               "Este computador está pronto", "Tem tudo de que o %1 precisa. Clique em Próximo.", "Verificando o computador…"],
        "uk": ["Вітаємо в %1!", "Кілька запитань — і готово. До останнього кроку на диску нічого не змінюється.", "Мова",
               "Цей комп'ютер ще не готовий", "Виправте те, що в списку, і відкрийте встановлювач ще раз.",
               "Встановлювати можна, але спершу гляньте сюди", "Ніщо з цього не заважає встановленню.",
               "Цей комп'ютер готовий", "Є все, що потрібно для %1. Натисніть «Вперед».", "Перевіряю комп'ютер…"]
    })
    readonly property var tr: texts[lang] || texts["en"]
    readonly property string system: Branding.string(Branding.VersionedName)

    readonly property bool blocked: !config.requirementsModel.satisfiedMandatory
    readonly property bool warned: !blocked && !config.requirementsModel.satisfiedRequirements
    readonly property bool checking: !blocked && !ViewManager.nextEnabled
    readonly property color stateColor: blocked ? errorColor : (warned ? warnColor : (checking ? accent : okColor))

    function reloadProblems() {
        problems.model = null;
        problems.model = config.unsatisfiedRequirements;
    }
    Connections {
        target: config
        function onLocaleIndexChanged() { Qt.callLater(page.reloadProblems) }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 40
        anchors.rightMargin: 40
        anchors.topMargin: 24
        anchors.bottomMargin: 22
        spacing: 0

        Image {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredHeight: page.blocked || page.warned ? 60 : 104
            Layout.preferredWidth: Layout.preferredHeight * 1.3
            source: "file:/" + Branding.imagePath(Branding.ProductWelcome)
            fillMode: Image.PreserveAspectFit
            smooth: true
            mipmap: true
        }
        Text {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 12
            text: page.tr[0].arg(page.system)
            color: page.textColor
            font.pointSize: 21
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            Layout.topMargin: 4
            horizontalAlignment: Text.AlignHCenter
            text: page.tr[1]
            color: page.mutedColor
            font.pointSize: 10.5
            wrapMode: Text.WordWrap
        }

        RowLayout {
            Layout.alignment: Qt.AlignHCenter
            Layout.topMargin: 20
            spacing: 14

            Text {
                text: page.tr[2]
                color: page.mutedColor
                font.pointSize: 10.5
            }
            OrkaCombo {
                Layout.preferredWidth: 340
                textRole: "label"
                model: config.languagesModel
                current: config.localeIndex
                onPicked: (index) => config.localeIndex = index
            }
        }

        Item { Layout.fillHeight: true; Layout.maximumHeight: 34; Layout.minimumHeight: 12 }

        Rectangle {
            id: card
            Layout.alignment: Qt.AlignHCenter
            Layout.fillWidth: true
            Layout.maximumWidth: 640
            Layout.preferredHeight: Math.min(cardBox.implicitHeight + 32, 300)
            Layout.fillHeight: false
            radius: 16
            color: "#181b32"
            border.width: 1
            border.color: page.blocked || page.warned ? Qt.rgba(page.stateColor.r, page.stateColor.g, page.stateColor.b, 0.55) : "#2c3156"

            ColumnLayout {
                id: cardBox
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 14

                    Rectangle {
                        Layout.preferredWidth: 38
                        Layout.preferredHeight: 38
                        radius: 19
                        color: Qt.rgba(page.stateColor.r, page.stateColor.g, page.stateColor.b, 0.18)
                        Canvas {
                            id: sign
                            anchors.fill: parent
                            property string kind: page.blocked || page.warned ? "!" : (page.checking ? "." : "v")
                            property color ink: page.stateColor
                            onKindChanged: requestPaint()
                            onInkChanged: requestPaint()
                            onPaint: {
                                var c = getContext("2d");
                                c.reset();
                                c.strokeStyle = ink;
                                c.fillStyle = ink;
                                c.lineWidth = 3;
                                c.lineCap = "round";
                                c.lineJoin = "round";
                                c.beginPath();
                                if (kind === "v") {
                                    c.moveTo(12, 20);
                                    c.lineTo(17, 25);
                                    c.lineTo(27, 14);
                                    c.stroke();
                                } else if (kind === "!") {
                                    c.moveTo(19, 11);
                                    c.lineTo(19, 21);
                                    c.stroke();
                                    c.beginPath();
                                    c.arc(19, 27, 2, 0, 2 * Math.PI);
                                    c.fill();
                                } else {
                                    for (var i = 0; i < 3; i++) {
                                        c.beginPath();
                                        c.arc(12 + 7 * i, 19, 2, 0, 2 * Math.PI);
                                        c.fill();
                                    }
                                }
                            }
                        }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 2
                        Text {
                            Layout.fillWidth: true
                            text: page.blocked ? page.tr[3] : (page.warned ? page.tr[5] : (page.checking ? page.tr[9] : page.tr[7]))
                            color: page.textColor
                            font.pointSize: 12
                            font.bold: true
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            Layout.fillWidth: true
                            visible: !page.checking
                            text: page.blocked ? page.tr[4] : (page.warned ? page.tr[6] : page.tr[8].arg(page.system))
                            color: page.mutedColor
                            font.pointSize: 10
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                ListView {
                    id: problems
                    visible: page.blocked || page.warned
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    implicitHeight: visible ? contentHeight : 0
                    clip: true
                    spacing: 8
                    boundsBehavior: Flickable.StopAtBounds
                    model: config.unsatisfiedRequirements
                    C.ScrollBar.vertical: C.ScrollBar { policy: C.ScrollBar.AsNeeded }
                    delegate: Rectangle {
                        id: item
                        required property bool mandatory
                        required property string negatedText
                        width: ListView.view.width
                        height: line.implicitHeight + 20
                        radius: 10
                        color: item.mandatory ? "#2a1628" : "#2b2316"

                        Rectangle {
                            id: dot
                            x: 14
                            anchors.verticalCenter: parent.verticalCenter
                            width: 8
                            height: 8
                            radius: 4
                            color: item.mandatory ? page.errorColor : page.warnColor
                        }
                        Text {
                            id: line
                            anchors.left: dot.right
                            anchors.leftMargin: 12
                            anchors.right: parent.right
                            anchors.rightMargin: 14
                            anchors.verticalCenter: parent.verticalCenter
                            text: item.negatedText
                            color: page.textColor
                            font.pointSize: 10.5
                            wrapMode: Text.WordWrap
                        }
                    }
                }
            }
        }

        Item { Layout.fillHeight: true }
    }
}
