import QtQuick
import "file:///usr/share/orkalinux/lib/orkatheme.js" as Theme

Rectangle {
    id: root
    property int stage
    property real level: Math.max(0, Math.min(stage, 6)) / 6
    property real phase: 0
    SystemPalette { id: palette }
    readonly property bool light: palette.window.hslLightness > 0.5
    readonly property string theme: Theme.fromWindow(palette.window)
    readonly property string tone: theme === "trench" ? "" : "-" + theme
    readonly property string kind: tone + (light ? "-light" : "")
    color: Theme.tint(light ? "#f6f7ff" : "#04051a", theme, !light)

    Behavior on level {
        NumberAnimation { duration: 900; easing.type: Easing.InOutQuad }
    }
    NumberAnimation on phase {
        from: 0; to: 2 * Math.PI; duration: 2600
        loops: Animation.Infinite; running: true
    }

    Image {
        anchors.fill: parent
        source: "images/background" + root.kind + ".jpg"
        fillMode: Image.PreserveAspectCrop
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0
        NumberAnimation on opacity { from: 0; to: 1; duration: 500; running: true }

        Image {
            anchors.centerIn: logo
            width: logo.width * 1077 / 777
            height: logo.height * 900 / 600
            source: "images/logo-glow" + root.tone + ".png"
            visible: !root.light
            opacity: 0.65 * root.level
        }
        Canvas {
            id: logo
            height: Math.round(root.height * 0.278)
            width: Math.round(height * 777 / 600)
            anchors.horizontalCenter: parent.horizontalCenter
            y: Math.round(root.height * 0.46 - height / 2)

            readonly property url dim: Qt.resolvedUrl("images/logo-dim" + root.kind + ".png")
            readonly property url full: Qt.resolvedUrl("images/logo-full" + root.kind + ".png")
            Component.onCompleted: { loadImage(dim); loadImage(full) }
            onImageLoaded: requestPaint()
            Connections {
                target: root
                function onPhaseChanged() { logo.requestPaint() }
            }
            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                if (!isImageLoaded(dim) || !isImageLoaded(full))
                    return
                ctx.drawImage(dim, 0, 0, width, height)
                var wave = height * 0.03 * Math.min(1, (1 - root.level) * 6)
                var top = height * (1 - root.level)
                ctx.save()
                ctx.beginPath()
                ctx.moveTo(0, height)
                for (var x = 0; x <= width + 6; x += 6)
                    ctx.lineTo(x, top + wave * Math.sin(x / width * 10 + root.phase))
                ctx.lineTo(width + 6, height)
                ctx.closePath()
                ctx.clip()
                ctx.drawImage(full, 0, 0, width, height)
                ctx.restore()
            }
        }
    }
}
