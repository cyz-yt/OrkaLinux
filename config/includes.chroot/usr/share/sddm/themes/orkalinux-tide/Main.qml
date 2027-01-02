import QtQuick
import "../orkalinux-common"

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: look.pick("#04051a", "#f6f7ff")
    readonly property var look: core.look
    readonly property real s: Math.max(0.6, Math.min(2, Math.min(height / 1080, width / 1680)))

    Core { id: core }

    Image {
        anchors.fill: parent
        source: root.look.background
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.52; color: root.look.pick("#0004051a", "#00f6f7ff") }
            GradientStop { position: 0.88; color: root.look.pick("#e604051a", "#ecf6f7ff") }
        }
    }

    Text {
        id: clock
        x: 84 * root.s
        y: 24 * root.s
        text: core.time
        color: root.look.pick("#ffffff", "#1b1f5c")
        font.pixelSize: 290 * root.s
        font.weight: Font.Light
        font.letterSpacing: -10 * root.s
        lineHeight: 0.9
    }
    Text {
        x: 104 * root.s
        y: 362 * root.s
        text: core.day
        color: root.look.pick("#d9dbff", "#262b5e")
        font.pixelSize: 32 * root.s
    }

    Item {
        id: bar
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.leftMargin: 92 * root.s
        anchors.rightMargin: 80 * root.s
        anchors.bottomMargin: 64 * root.s
        height: 78 * root.s

        Avatar {
            id: avatar
            core: core
            width: 78 * root.s
        }
        Column {
            id: who
            anchors.left: avatar.right
            anchors.leftMargin: 24 * root.s
            anchors.verticalCenter: parent.verticalCenter
            spacing: 2 * root.s
            width: Math.max(220 * root.s, name.implicitWidth, session.implicitWidth)
            Text {
                id: name
                text: core.userReal + (core.userCount > 1 ? "  ▾" : "")
                color: root.look.text
                font.pixelSize: 25 * root.s
                MouseArea { anchors.fill: parent; onClicked: core.nextUser() }
            }
            Text {
                id: session
                text: core.sessionName + (core.sessionCount > 1 ? "  ▾" : "")
                color: root.look.pick("#aeb1ec", "#4a5090")
                font.pixelSize: 15.5 * root.s
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: core.nextSession() }
            }
        }
        PasswordField {
            id: field
            core: core
            s: root.s
            anchors.left: who.right
            anchors.leftMargin: 24 * root.s
            anchors.verticalCenter: parent.verticalCenter
        }
        Text {
            anchors.left: field.left
            anchors.leftMargin: 22 * root.s
            anchors.bottom: field.top
            anchors.bottomMargin: 8 * root.s
            text: core.status
            color: core.statusColor
            font.pixelSize: 15 * root.s
        }
        Row {
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            spacing: 12 * root.s
            IconButton {
                look: root.look
                s: root.s
                visible: core.layoutName.length > 0
                icon: "input-keyboard-virtual-show"
                label: core.layoutName
                onClicked: core.nextLayout()
            }
            PowerRow { core: core; s: root.s }
        }
    }
}
