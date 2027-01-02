import QtQuick 2.15
import QtQuick.Layouts 1.3

OrkaPage {
    id: page
    property string standard: ""
    property var items: []
    readonly property bool few: items.length < 4
    readonly property real ratio: few ? 10 / 16 : 9 / 16
    readonly property int columns: few ? items.length : (items.length <= 6 ? 3 : 4)
    readonly property int chosen: {
        for (var i = 0; i < items.length; i++)
            if (items[i].id === config.packageChoice) return i;
        return 0;
    }

    Component.onCompleted: if (config.packageChoice === "") config.packageChoice = standard

    Grid {
        id: grid
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        columns: page.columns
        spacing: 14
        readonly property real room: page.few ? parent.height - 100 : (parent.height - 66 - spacing) / 2 - 42
        readonly property real cardWidth: Math.min((parent.width - spacing * (columns - 1)) / columns,
                                                   room / page.ratio + 12, page.few ? 420 : 300)

        Repeater {
            model: page.items.length
            Rectangle {
                id: card
                readonly property bool on: page.chosen === index
                width: grid.cardWidth
                height: shot.height + 12 + (page.few ? 96 : 34)
                radius: 14
                color: mouse.containsMouse && !on ? "#1f2340" : "#181b32"
                border.width: on ? 2 : 1
                border.color: on ? page.accent : (mouse.containsMouse ? "#3a4070" : "#2c3156")
                activeFocusOnTab: true
                Keys.onSpacePressed: config.packageChoice = page.items[index].id
                Keys.onReturnPressed: config.packageChoice = page.items[index].id
                Behavior on color { ColorAnimation { duration: 120 } }

                Item {
                    id: shot
                    x: 6
                    y: 6
                    width: parent.width - 12
                    height: width * page.ratio
                    clip: true
                    Image {
                        anchors.fill: parent
                        source: "file:///usr/share/orkalinux/calamares/" + page.items[index].image
                        fillMode: Image.PreserveAspectCrop
                        smooth: true
                        mipmap: true
                    }
                    Rectangle {
                        anchors.fill: parent
                        anchors.margins: -4
                        radius: 13
                        color: "transparent"
                        border.width: 4
                        border.color: card.color
                    }
                }
                Row {
                    id: title
                    anchors.top: shot.bottom
                    anchors.topMargin: page.few ? 10 : 7
                    x: 14
                    spacing: 8
                    Rectangle {
                        anchors.verticalCenter: parent.verticalCenter
                        width: 14
                        height: 14
                        radius: 7
                        color: "transparent"
                        border.width: card.on ? 4 : 2
                        border.color: card.on ? page.accent : "#3a4070"
                    }
                    Text {
                        width: card.width - 50
                        text: page.tr[2 + 2 * index]
                        color: page.textColor
                        font.pointSize: page.few ? 12 : 10
                        font.bold: card.on || page.few
                        elide: Text.ElideRight
                    }
                }
                Text {
                    visible: page.few
                    anchors.top: title.bottom
                    anchors.topMargin: 5
                    x: 14
                    width: card.width - 28
                    text: page.tr[3 + 2 * index]
                    color: page.mutedColor
                    font.pointSize: 9.5
                    wrapMode: Text.WordWrap
                    maximumLineCount: 3
                    elide: Text.ElideRight
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: config.packageChoice = page.items[index].id
                }
            }
        }
    }

    Text {
        visible: !page.few
        anchors.top: grid.bottom
        anchors.topMargin: 12
        width: parent.width
        horizontalAlignment: Text.AlignHCenter
        text: page.tr[3 + 2 * page.chosen]
        color: page.mutedColor
        font.pointSize: 10.5
        wrapMode: Text.WordWrap
    }
}
