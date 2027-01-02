import QtQuick

Row {
    id: row
    property var core
    property var look: core.look
    property real s: 1
    spacing: 12 * s
    Repeater {
        model: [
            { label: row.core.t.suspend, icon: "system-suspend", can: sddm.canSuspend, act: 0 },
            { label: row.core.t.reboot, icon: "system-reboot", can: sddm.canReboot, act: 1 },
            { label: row.core.t.shutdown, icon: "system-shutdown", can: sddm.canPowerOff, act: 2 }
        ]
        IconButton {
            visible: modelData.can
            look: row.look
            s: row.s
            icon: modelData.icon
            label: modelData.label
            onClicked: row.core.power(modelData.act)
        }
    }
}
