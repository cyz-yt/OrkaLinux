import QtQuick
import "../orkalinux-common"

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: look.pick("#04051a", "#f6f7ff")
    readonly property var look: core.look
    readonly property string kind: (look.theme !== "trench" ? "-" + look.theme : "") + (look.light ? "-light" : "")
    readonly property real s: Math.max(0.6, Math.min(2, Math.min(height / 1080, width / 1500)))
    property bool leaving: false
    readonly property real formOpacity: leaving ? 0 : 1

    Core {
        id: core
        onAccepted: root.leaving = true
    }

    Image {
        anchors.fill: parent
        source: root.look.background
        fillMode: Image.PreserveAspectCrop
    }
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: root.look.pick("#a604051a", "#a6f6f7ff") }
            GradientStop { position: 0.5; color: root.look.pick("#5904051a", "#8cf6f7ff") }
            GradientStop { position: 1.0; color: root.look.pick("#b304051a", "#d9f6f7ff") }
        }
    }
    Image {
        anchors.fill: parent
        source: "file:///usr/share/plasma/look-and-feel/org.orkalinux.desktop/contents/splash/images/background" + root.kind + ".jpg"
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        opacity: root.leaving ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 350 } }
    }

    Item {
        id: logo
        readonly property real big: Math.round(root.height * 0.278)
        height: root.leaving ? big : 210 * root.s
        width: height * 777 / 600
        x: (root.width - width) / 2
        y: root.leaving ? Math.round(root.height * 0.46 - big / 2) : 0.22 * root.height
        Behavior on height { NumberAnimation { duration: 350; easing.type: Easing.InOutQuad } }
        Behavior on y { NumberAnimation { duration: 350; easing.type: Easing.InOutQuad } }
        Image {
            anchors.centerIn: parent
            width: parent.width * 1077 / 777
            height: parent.height * 1.5
            source: "images/logo-glow" + (root.look.theme !== "trench" ? "-" + root.look.theme : "") + ".png"
            visible: !root.look.light
            opacity: root.leaving ? 0 : 0.65
            Behavior on opacity { NumberAnimation { duration: 350 } }
        }
        Image {
            anchors.fill: parent
            source: "images/logo-dim" + root.kind + ".png"
            mipmap: true
        }
        Image {
            anchors.fill: parent
            source: "images/logo-full" + root.kind + ".png"
            mipmap: true
            opacity: root.leaving ? 0 : 1
            Behavior on opacity { NumberAnimation { duration: 350 } }
        }
    }

    Item {
        anchors.fill: parent
        opacity: root.formOpacity
        Behavior on opacity { NumberAnimation { duration: 250 } }

        Row {
            x: 44 * root.s
            y: 34 * root.s
            spacing: 14 * root.s
            Text { id: hour; text: core.time; color: root.look.text; font.pixelSize: 22 * root.s }
            Text { anchors.baseline: hour.baseline; text: core.day; color: root.look.pick("#a9adea", "#4a5090"); font.pixelSize: 17 * root.s }
        }

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: 0.22 * root.height + 262 * root.s
            spacing: 20 * root.s
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: core.t.hello.arg(core.userReal) + (core.userCount > 1 ? "  ▾" : "")
                color: root.look.text
                font.pixelSize: 24 * root.s
                MouseArea { anchors.fill: parent; onClicked: core.nextUser() }
            }
            PasswordField { anchors.horizontalCenter: parent.horizontalCenter; core: core; s: root.s }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: core.status.length > 0 ? core.status : " "
                color: core.statusColor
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
}
