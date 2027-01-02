import QtQuick

Rectangle {
    id: button
    property var look
    property real s: 1
    property string icon: ""
    property string label: ""
    signal clicked()
    height: 36 * s
    width: content.implicitWidth + 24 * s
    radius: height / 2
    color: mouse.containsMouse ? look.hover : "transparent"
    Row {
        id: content
        anchors.centerIn: parent
        spacing: 8 * button.s
        Image {
            anchors.verticalCenter: parent.verticalCenter
            visible: button.icon.length > 0
            width: 18 * button.s
            height: width
            source: button.icon.length > 0 ? button.look.icons + button.icon + ".svg" : ""
            sourceSize.width: 36
            sourceSize.height: 36
        }
        Text {
            anchors.verticalCenter: parent.verticalCenter
            text: button.label
            color: button.look.button
            font.pixelSize: 16 * button.s
        }
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: button.clicked()
    }
}
