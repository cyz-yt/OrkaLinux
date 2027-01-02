import QtQuick

Rectangle {
    property var core
    property var look: core.look
    height: width
    radius: width / 2
    color: look.hover
    border.color: look.pick("#59ffffff", "#664f58c8")
    border.width: 1
    Canvas {
        anchors.fill: parent
        anchors.margins: 2
        readonly property string fallback: "file:///usr/share/orkalinux/avatar.png"
        readonly property string src: core.userIcon.length > 0
            ? (core.userIcon.indexOf("file:") === 0 ? core.userIcon : "file://" + core.userIcon) : fallback
        onSrcChanged: { loadImage(src); requestPaint() }
        onImageLoaded: requestPaint()
        Component.onCompleted: { loadImage(fallback); loadImage(src) }
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            var img = (isImageLoaded(src) && !isImageError(src)) ? src : fallback
            if (!isImageLoaded(img))
                return
            ctx.beginPath()
            ctx.arc(width / 2, height / 2, width / 2, 0, 2 * Math.PI)
            ctx.closePath()
            ctx.clip()
            ctx.drawImage(img, 0, 0, width, height)
        }
    }
    MouseArea {
        anchors.fill: parent
        enabled: core.userCount > 1
        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
        onClicked: core.nextUser()
    }
}
