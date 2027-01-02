import QtQuick 2.15
import QtQuick.Layouts 1.3
import QtQuick.Controls.Basic as C

OrkaPage {
    id: page
    texts: ({
        "en": ["Your keyboard", "Pick a layout and type something below to check it.", "Layout", "Variant", "Type here to try it out", "Keyboard model", "Switch layouts with"],
        "pl": ["Twoja klawiatura", "Wybierz układ i wpisz coś na dole, żeby go sprawdzić.", "Układ", "Wariant", "Napisz coś na próbę", "Model klawiatury", "Przełączanie układów"],
        "de": ["Deine Tastatur", "Wähle ein Layout und tippe unten etwas, um es zu testen.", "Layout", "Variante", "Hier zum Testen tippen", "Tastaturmodell", "Layout wechseln mit"],
        "fr": ["Ton clavier", "Choisis une disposition et tape quelque chose en bas pour l'essayer.", "Disposition", "Variante", "Tape ici pour essayer", "Modèle de clavier", "Changer de disposition"],
        "es": ["Tu teclado", "Elige una distribución y escribe algo abajo para probarla.", "Distribución", "Variante", "Escribe aquí para probar", "Modelo de teclado", "Cambiar distribución con"],
        "it": ["La tua tastiera", "Scegli un layout e scrivi qualcosa sotto per provarlo.", "Layout", "Variante", "Scrivi qui per provare", "Modello di tastiera", "Cambio layout"],
        "pt": ["Seu teclado", "Escolha um layout e digite algo embaixo para testar.", "Layout", "Variante", "Digite aqui para testar", "Modelo do teclado", "Alternar layouts com"],
        "uk": ["Ваша клавіатура", "Виберіть розкладку й надрукуйте щось унизу, щоб перевірити.", "Розкладка", "Варіант", "Надрукуйте щось для проби", "Модель клавіатури", "Перемикання розкладок"]
    })
    readonly property var nonLatin: ["af", "am", "ara", "bd", "bg", "bt", "by", "dz", "eg", "et", "ge", "gr", "id", "il", "in", "iq", "ir",
                                     "kg", "kh", "kz", "la", "lk", "ma", "mk", "mm", "mn", "mv", "np", "pk", "rs", "ru", "sy", "th", "tj", "ua"]
    property string layoutKey: ""

    component PickList: Rectangle {
        id: box
        property string title: ""
        property alias model: list.model
        property var keyOf: null

        radius: 16
        color: page.cardColor
        border.width: 1
        border.color: list.activeFocus ? page.accent : page.cardBorder

        Text {
            id: caption
            x: 18
            y: 12
            text: box.title
            color: page.mutedColor
            font.pointSize: 9.5
        }
        ListView {
            id: list
            anchors.fill: parent
            anchors.topMargin: 38
            anchors.margins: 8
            clip: true
            activeFocusOnTab: true
            boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 0
            currentIndex: model ? model.currentIndex : -1
            onCurrentIndexChanged: positionViewAtIndex(currentIndex, ListView.Contain)
            onHeightChanged: positionViewAtIndex(currentIndex, ListView.Center)
            Component.onCompleted: Qt.callLater(function() { list.positionViewAtIndex(list.currentIndex, ListView.Center) })
            C.ScrollBar.vertical: C.ScrollBar { policy: C.ScrollBar.AsNeeded }

            property string typed: ""
            Timer { id: typedReset; interval: 1200; onTriggered: list.typed = "" }
            Keys.onPressed: (event) => {
                if (event.key === Qt.Key_Down || event.key === Qt.Key_Up) {
                    var n = list.currentIndex + (event.key === Qt.Key_Down ? 1 : -1);
                    if (n >= 0 && n < list.count) list.model.currentIndex = n;
                    event.accepted = true;
                } else if (event.text && event.text > " ") {
                    typed += event.text.toLowerCase();
                    typedReset.restart();
                    for (var i = 0; i < list.count; i++) {
                        var label = list.model.data(list.model.index(i, 0), 0);
                        if (String(label).toLowerCase().indexOf(typed) === 0) {
                            list.model.currentIndex = i;
                            break;
                        }
                    }
                    event.accepted = true;
                }
            }
            delegate: Rectangle {
                id: row
                required property int index
                required property var model
                readonly property bool on: ListView.isCurrentItem
                width: ListView.view.width - 10
                height: 32
                radius: 8
                color: on ? page.accent : (mouse.containsMouse ? "#1f2340" : "transparent")
                onOnChanged: if (on && box.keyOf) box.keyOf(row.model.key)
                Component.onCompleted: if (on && box.keyOf) box.keyOf(row.model.key)
                Text {
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 8
                    verticalAlignment: Text.AlignVCenter
                    text: row.model.label
                    color: row.on ? "#ffffff" : page.textColor
                    font.pointSize: 10.5
                    font.bold: row.on
                    elide: Text.ElideRight
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: {
                        list.forceActiveFocus();
                        list.model.currentIndex = row.index;
                    }
                }
            }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16
            PickList {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 1
                title: page.tr[2]
                model: config.keyboardLayoutsModel
                keyOf: function(k) { page.layoutKey = k || ""; }
            }
            PickList {
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.preferredWidth: 1
                title: page.tr[3]
                model: config.keyboardVariantsModel
            }
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 16
            OrkaField {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: page.tr[4]
            }
            OrkaCombo {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: page.tr[5]
                textRole: "label"
                model: config.keyboardModelsModel
                current: config.keyboardModelsModel.currentIndex
                onPicked: (index) => config.keyboardModelsModel.currentIndex = index
            }
            OrkaCombo {
                visible: page.nonLatin.indexOf(page.layoutKey) >= 0
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                label: page.tr[6]
                textRole: "label"
                model: config.keyboardGroupsSwitchersModel
                current: config.keyboardGroupsSwitchersModel.currentIndex
                onPicked: (index) => config.keyboardGroupsSwitchersModel.currentIndex = index
            }
        }
    }
}
