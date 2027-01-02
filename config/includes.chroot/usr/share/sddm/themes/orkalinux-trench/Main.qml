import QtQuick
import "../orkalinux-common"

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: deep.shade("#04051a")
    readonly property real s: Math.max(0.6, Math.min(2, Math.min(height / 1080, width / 1500)))

    Core { id: core }
    Look { id: deep; light: false }
    readonly property bool light: core.look.light

    Image {
        readonly property real cx: 0.6163
        readonly property real cy: 0.535
        width: Math.max(root.width * 2.35, root.height * 2.35 * 16 / 9)
        height: width * 9 / 16
        x: root.width / 2 - cx * width
        y: root.height / 2 - cy * height
        source: core.look.background
        asynchronous: true
    }
    Rectangle { anchors.fill: parent; color: deep.shade("#2602031a"); visible: !root.light }
    Rectangle {
        anchors.fill: parent
        visible: root.light
        gradient: Gradient {
            GradientStop { position: 0.80; color: core.look.shade("#00f6f7ff") }
            GradientStop { position: 1.0; color: core.look.shade("#c0f6f7ff") }
        }
    }

    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        y: (root.height - height) / 2 + 10 * root.s
        spacing: 0
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: core.time
            color: "#ffffff"
            font.pixelSize: 104 * root.s
            font.weight: Font.Light
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: core.day
            color: deep.shade(root.light ? "#e6e8ff" : "#b9bcf0")
            font.pixelSize: 19 * root.s
        }
        Item { width: 1; height: 30 * root.s }
        Avatar { anchors.horizontalCenter: parent.horizontalCenter; core: core; look: deep; width: 92 * root.s }
        Item { width: 1; height: 10 * root.s }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: core.userReal + (core.userCount > 1 ? "  ▾" : "")
            color: "#ffffff"
            font.pixelSize: 21 * root.s
            MouseArea { anchors.fill: parent; onClicked: core.nextUser() }
        }
        Item { width: 1; height: 16 * root.s }
        PasswordField { anchors.horizontalCenter: parent.horizontalCenter; core: core; look: deep; s: root.s }
        Item { width: 1; height: 10 * root.s }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: core.status.length > 0 ? core.status : " "
            color: root.light ? "#ffffff" : core.statusColor
            font.pixelSize: 15 * root.s
        }
    }

    SessionRow {
        core: core; s: root.s
        anchors { left: parent.left; bottom: parent.bottom; leftMargin: 32 * root.s; bottomMargin: 30 * root.s }
    }
    PowerRow {
        core: core; s: root.s
        anchors { right: parent.right; bottom: parent.bottom; rightMargin: 32 * root.s; bottomMargin: 30 * root.s }
    }
}
