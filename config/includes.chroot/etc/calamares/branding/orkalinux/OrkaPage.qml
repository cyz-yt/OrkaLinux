import io.calamares.core 1.0
import io.calamares.ui 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.3

Rectangle {
    id: page
    color: "#0f1120"

    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)
    readonly property color textColor: "#eceefa"
    readonly property color mutedColor: "#a0a6c4"
    readonly property color cardColor: "#181b32"
    readonly property color cardBorder: "#2c3156"
    readonly property color errorColor: "#ff6b7d"
    readonly property color warnColor: "#ffb547"
    readonly property color okColor: "#3ddc97"
    readonly property string system: Branding.string(Branding.VersionedName)

    readonly property string lang: {
        var b = ViewManager.backLabel.replace("&", "").trim();
        var known = { "Wstecz": "pl", "Zurück": "de", "Précédent": "fr", "Atrás": "es", "Retroceder": "es",
                      "Indietro": "it", "Voltar": "pt", "Назад": "uk" };
        return known[b] || "en";
    }
    property var texts: ({ "en": ["", ""] })
    readonly property var tr: texts[lang] || texts["en"]

    default property alias content: body.data

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 40
        anchors.rightMargin: 40
        anchors.topMargin: 20
        anchors.bottomMargin: 18
        spacing: 0

        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: page.tr[0]
            color: page.textColor
            font.pointSize: 18
            font.bold: true
            elide: Text.ElideRight
        }
        Text {
            Layout.fillWidth: true
            Layout.topMargin: 2
            horizontalAlignment: Text.AlignHCenter
            text: page.tr[1]
            color: page.mutedColor
            font.pointSize: 10.5
            wrapMode: Text.WordWrap
        }
        Item {
            id: body
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.topMargin: 16
        }
    }
}
