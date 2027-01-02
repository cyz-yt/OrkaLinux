import QtQuick

Rectangle {
    id: field
    property var core
    property var look: core.look
    property real s: 1
    property alias input: password
    width: 340 * s
    height: 52 * s
    radius: height / 2
    color: look.field
    border.color: core.failed ? look.bad : (password.activeFocus ? look.focused : look.line)
    border.width: core.failed ? 2 : 1
    opacity: core.busy ? 0.6 : 1

    transform: Translate { id: shift }
    SequentialAnimation {
        id: shake
        NumberAnimation { target: shift; property: "x"; to: -12 * field.s; duration: 50 }
        NumberAnimation { target: shift; property: "x"; to: 12 * field.s; duration: 70 }
        NumberAnimation { target: shift; property: "x"; to: -8 * field.s; duration: 70 }
        NumberAnimation { target: shift; property: "x"; to: 0; duration: 60 }
    }
    Connections {
        target: field.core
        function onRejected() { shake.restart() }
    }

    TextInput {
        id: password
        anchors.left: parent.left
        anchors.right: go.left
        anchors.leftMargin: 22 * field.s
        anchors.rightMargin: 10 * field.s
        anchors.verticalCenter: parent.verticalCenter
        echoMode: TextInput.Password
        passwordCharacter: "●"
        color: field.look.text
        selectionColor: field.look.accent
        font.pixelSize: 17 * field.s
        clip: true
        focus: true
        readOnly: field.core.busy
        onTextChanged: if (text.length > 0) field.core.failed = false
        Keys.onReturnPressed: field.core.login()
        Keys.onEnterPressed: field.core.login()
        Component.onCompleted: { field.core.input = password; forceActiveFocus() }
    }
    Text {
        anchors.left: password.left
        anchors.verticalCenter: parent.verticalCenter
        visible: password.text.length === 0
        text: field.core.t.password
        color: field.look.soft
        font.pixelSize: 17 * field.s
    }
    Rectangle {
        id: go
        anchors.right: parent.right
        anchors.rightMargin: 7 * field.s
        anchors.verticalCenter: parent.verticalCenter
        width: 38 * field.s
        height: width
        radius: width / 2
        color: goMouse.containsMouse ? field.look.accentHover : field.look.accent
        Text {
            anchors.centerIn: parent
            text: "→"
            color: field.look.ink
            font.pixelSize: 20 * field.s
            font.bold: true
        }
        MouseArea {
            id: goMouse
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: field.core.login()
        }
    }
}
