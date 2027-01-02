import QtQuick 2.15
import QtQuick.Controls.Basic as C

OrkaPage {
    id: page
    texts: ({
        "en": ["Ready to install?", "Take a last look. After Install there's no way back for the disk."],
        "pl": ["Instalujemy?", "Rzuć okiem ostatni raz. Po kliknięciu Zainstaluj zmian na dysku nie da się cofnąć."],
        "de": ["Bereit zum Installieren?", "Schau noch einmal drüber. Danach lassen sich die Änderungen auf der Festplatte nicht rückgängig machen."],
        "fr": ["On installe ?", "Jette un dernier coup d'œil. Ensuite, les changements sur le disque sont définitifs."],
        "es": ["¿Instalamos?", "Échale un último vistazo. Después, los cambios en el disco no se pueden deshacer."],
        "it": ["Installiamo?", "Dai un'ultima occhiata. Dopo, le modifiche al disco non si possono annullare."],
        "pt": ["Vamos instalar?", "Dê uma última olhada. Depois disso, as mudanças no disco não têm volta."],
        "uk": ["Встановлюємо?", "Погляньте востаннє. Після цього зміни на диску не скасувати."]
    })

    property var choices: []
    Component.onCompleted: {
        var out = [], files = ["orka-bootloader.qml"];
        for (var i = 0; i < files.length; i++) {
            var c = Qt.createComponent(files[i]);
            var o = c.status === Component.Ready ? c.createObject(page, { visible: false }) : null;
            if (o)
                out.push(o);
        }
        choices = out;
    }
    function readable(message) {
        var text = String(message || "").trim();
        var m = /<strong>([\w-]+)<\/strong>\.?$/.exec(text);
        for (var i = 0; m && i < choices.length; i++)
            for (var k = 0; k < choices[i].items.length; k++)
                if (choices[i].items[k].id === m[1])
                    return choices[i].tr[2 + 2 * k];
        return text.replace(/(Model klawiatury[\s\S]*)Model klawiatury/, "$1Układ klawiatury");
    }

    ListView {
        id: list
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width, 760)
        clip: true
        spacing: 10
        boundsBehavior: Flickable.StopAtBounds
        model: config.summaryModel
        C.ScrollBar.vertical: C.ScrollBar { policy: C.ScrollBar.AsNeeded }

        delegate: Rectangle {
            id: card
            required property var model
            readonly property string body: page.readable(card.model.message)
            width: ListView.view.width - 14
            height: visible ? box.implicitHeight + 28 : 0
            visible: body !== ""
            radius: 16
            color: page.cardColor
            border.width: 1
            border.color: page.cardBorder

            Column {
                id: box
                x: 18
                y: 14
                width: parent.width - 36
                spacing: 5
                Text {
                    width: parent.width
                    text: card.model.title
                    color: page.textColor
                    font.pointSize: 11.5
                    font.bold: true
                    wrapMode: Text.WordWrap
                }
                Text {
                    width: parent.width
                    text: card.body
                    textFormat: Text.AutoText
                    color: page.mutedColor
                    font.pointSize: 10
                    lineHeight: 1.15
                    wrapMode: Text.WordWrap
                }
            }
        }
    }
}
