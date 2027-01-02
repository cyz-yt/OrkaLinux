import QtQuick

Row {
    id: row
    property var core
    property var look: core.look
    property real s: 1
    spacing: 12 * s
    IconButton {
        look: row.look
        s: row.s
        icon: "window"
        label: row.core.sessionName + (row.core.sessionCount > 1 ? "  ▾" : "")
        onClicked: row.core.nextSession()
    }
    IconButton {
        look: row.look
        s: row.s
        visible: row.core.layoutName.length > 0
        icon: "input-keyboard-virtual-show"
        label: row.core.layoutName
        onClicked: row.core.nextLayout()
    }
}
