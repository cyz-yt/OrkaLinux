import io.calamares.ui 1.0

import QtQuick 2.15
import QtQuick.Controls.Basic as C

Item {
    id: root
    property string label: ""
    property string hint: ""
    property string problem: ""
    property string value: ""
    property bool secret: false
    property alias text: field.text
    property alias input: field
    signal typed(string text)

    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)

    implicitWidth: 260
    implicitHeight: (root.label !== "" ? 22 : 0) + 40 + (note.visible ? note.implicitHeight + 4 : 0)

    onValueChanged: if (field.text !== value) field.text = value
    Component.onCompleted: field.text = value

    Text {
        visible: root.label !== ""
        width: parent.width
        text: root.label
        color: "#a0a6c4"
        font.pointSize: 9.5
        elide: Text.ElideRight
    }
    C.TextField {
        id: field
        y: root.label !== "" ? 22 : 0
        width: parent.width
        height: 40
        leftPadding: 16
        rightPadding: 16
        color: "#eceefa"
        placeholderText: root.hint
        placeholderTextColor: "#5a6088"
        selectionColor: root.accent
        selectedTextColor: "#ffffff"
        font.pointSize: 10.5
        echoMode: root.secret ? TextInput.Password : TextInput.Normal
        inputMethodHints: root.secret ? Qt.ImhSensitiveData | Qt.ImhNoPredictiveText : Qt.ImhNone
        verticalAlignment: TextInput.AlignVCenter
        selectByMouse: true
        onTextEdited: root.typed(text)
        background: Rectangle {
            radius: 12
            color: "#13152a"
            border.width: 1
            border.color: root.problem !== "" ? "#ff6b7d" : (field.activeFocus || field.hovered ? root.accent : "#2c3156")
        }
    }
    Text {
        id: note
        visible: root.problem !== ""
        y: field.y + field.height + 4
        width: parent.width
        text: root.problem
        color: "#ff6b7d"
        font.pointSize: 9
        wrapMode: Text.WordWrap
    }
}
