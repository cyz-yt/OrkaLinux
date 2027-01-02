import QtQuick
import "file:///usr/share/orkalinux/lib/orkatheme.js" as Theme

Rectangle {
    id: root
    property int stage
    property real level: Math.max(0, Math.min(stage, 6)) / 6
    property real phase: 0
    readonly property real s: height / 1080
    SystemPalette { id: palette }
    readonly property bool light: palette.window.hslLightness > 0.5
    readonly property string theme: Theme.fromWindow(palette.window)
    readonly property string tone: theme === "trench" ? "" : "-" + theme
    readonly property string picture: "images/logo" + tone + (light ? "-light" : "") + ".png"
    readonly property real waterline: Math.round(height * 0.593)

    function shade(color) { return Theme.tint(color, theme, !light) }
    function pick(dark, bright) { return shade(light ? bright : dark) }

    Behavior on level {
        NumberAnimation { duration: 900; easing.type: Easing.InOutQuad }
    }
    NumberAnimation on phase {
        from: 0; to: 2 * Math.PI; duration: 3000
        loops: Animation.Infinite; running: true
    }

    gradient: Gradient {
        GradientStop { position: 0.0; color: root.pick("#02030f", "#ffffff") }
        GradientStop { position: 0.593; color: root.pick("#0a1048", "#d3d9ff") }
        GradientStop { position: 0.594; color: root.pick("#0b1150", "#c2caff") }
        GradientStop { position: 0.8; color: root.pick("#050828", "#e2e6ff") }
        GradientStop { position: 1.0; color: root.pick("#02030f", "#f8f9ff") }
    }

    Item {
        id: sky
        width: root.width
        height: root.waterline
        clip: true

        Image {
            source: "images/glow" + root.tone + ".png"
            width: 1240 * root.s
            height: 640 * root.s
            x: (root.width - width) / 2
            y: root.waterline - height / 2
            opacity: root.light ? 0.10 + 0.15 * root.level : 0.35 + 0.4 * root.level
        }
        Image {
            id: logo
            source: root.picture
            height: Math.round(210 * root.s)
            width: Math.round(height * 777 / 600)
            smooth: true
            mipmap: true
            x: Math.round((root.width - width) / 2)
            y: root.waterline - 24 * root.s - height + (1 - root.level) * 180 * root.s
        }
    }

    Repeater {
        model: 48
        Item {
            readonly property real strip: 5 * root.s
            x: logo.x + Math.sin(index * 1.15 + root.phase) * (2 + index * 0.28) * root.s
            y: root.waterline + index * strip
            width: logo.width
            height: strip * 0.72
            clip: true
            opacity: Math.max(0, 0.42 - index * 0.0085)
            Image {
                source: root.picture
                width: logo.width
                height: logo.height
                mipmap: true
                mirrorVertically: true
                y: root.waterline - (logo.y + logo.height) - index * parent.strip
            }
        }
    }

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        y: root.waterline
        width: 660 * root.s
        height: 1
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0.0; color: root.shade("#003a3f9c") }
            GradientStop { position: 0.5; color: root.shade("#cc3a3f9c") }
            GradientStop { position: 1.0; color: root.shade("#003a3f9c") }
        }
    }
    Repeater {
        model: [ { h: 14, a: 0.16 }, { h: 7, a: 0.3 }, { h: 3, a: 1 } ]
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: root.waterline - height / 2
            width: 660 * root.s * root.level
            height: Math.max(1, modelData.h * root.s)
            opacity: modelData.a
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: root.shade("#007a6bff") }
                GradientStop { position: 0.2; color: index === 2 ? root.pick("#e4e0ff", "#4038e0") : root.shade("#7a6bff") }
                GradientStop { position: 0.8; color: index === 2 ? root.pick("#e4e0ff", "#4038e0") : root.shade("#7a6bff") }
                GradientStop { position: 1.0; color: root.shade("#007a6bff") }
            }
        }
    }
}
