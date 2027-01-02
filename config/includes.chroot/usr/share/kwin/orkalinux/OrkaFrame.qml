import QtQuick
import org.kde.kwin.decoration

Decoration {
    id: root

    property string look: "round"
    property color accent: "#6c78ff"
    property color accentInk: "#ffffff"
    property int radius: 9

    readonly property bool maximized: decoration.client.maximized
    readonly property bool active: decoration.client.active
    readonly property color bar: paint ? paint.titleBarColor : options.titleBarColor
    readonly property color ink: paint ? paint.fontColor : options.fontColor
    readonly property bool dark: 0.3 * bar.r + 0.59 * bar.g + 0.11 * bar.b < 0.5
    readonly property int edge: 64
    readonly property int barHeight: Math.max(34, Math.round(metrics.height) + 14)

    alpha: true

    function setup() {
        borders.setBorders(0);
        borders.setTitle(barHeight);
        maximizedBorders.setBorders(0);
        maximizedBorders.setTitle(barHeight);
        extendedBorders.setAllBorders(0);
        extendedBorders.setBorders(6);
        padding.setAllBorders(edge);
    }

    property QtObject paint: null

    function repaint() {
        var old = paint;
        paint = paintPart.createObject(root);
        if (old)
            old.destroy();
    }

    Component {
        id: paintPart
        DecorationOptions { deco: decoration }
    }

    Connections {
        target: decoration
        function onConfigChanged() { root.repaint(); }
    }

    Component.onCompleted: {
        setup();
        repaint();
    }
    onBarHeightChanged: setup()

    DecorationOptions {
        id: options
        deco: decoration
    }

    FontMetrics {
        id: metrics
        font: options.titleFont
    }

    BorderImage {
        anchors.fill: parent
        visible: !root.maximized
        source: root.radius > 0 ? "shadow-round.png" : "shadow-square.png"
        opacity: root.active ? 1 : 0.6
        border { left: 100; right: 100; top: 100; bottom: 100 }
    }

    Item {
        id: frame
        anchors.fill: parent
        anchors.margins: root.maximized ? 0 : root.edge

        Rectangle {
            visible: !root.maximized
            anchors.fill: parent
            anchors.margins: -1
            topLeftRadius: root.radius > 0 ? root.radius + 1 : 0
            topRightRadius: topLeftRadius
            color: Qt.tint(root.bar, Qt.alpha(root.ink, root.active ? 0.24 : 0.14))
        }

        Rectangle {
            id: bar
            anchors { left: parent.left; right: parent.right; top: parent.top }
            height: root.barHeight
            topLeftRadius: root.maximized ? 0 : root.radius
            topRightRadius: topLeftRadius
            color: root.bar
            Behavior on color { ColorAnimation { duration: 120 } }

            Item {
                id: row
                anchors.fill: parent

                ButtonGroup {
                    id: left
                    anchors { left: parent.left; top: parent.top; leftMargin: root.look === "square" ? 0 : root.look === "dots" ? 9 : 8 }
                    explicitSpacer: 10
                    menuButton: menuPart
                    appMenuButton: appMenuPart
                    minimizeButton: minimizePart
                    maximizeButton: maximizePart
                    keepBelowButton: belowPart
                    keepAboveButton: abovePart
                    helpButton: helpPart
                    shadeButton: shadePart
                    allDesktopsButton: stickyPart
                    closeButton: closePart
                    buttons: options.titleButtonsLeft
                }

                ButtonGroup {
                    id: right
                    anchors { right: parent.right; top: parent.top; rightMargin: root.look === "square" ? 0 : root.look === "dots" ? 9 : 8 }
                    explicitSpacer: 10
                    menuButton: menuPart
                    appMenuButton: appMenuPart
                    minimizeButton: minimizePart
                    maximizeButton: maximizePart
                    keepBelowButton: belowPart
                    keepAboveButton: abovePart
                    helpButton: helpPart
                    shadeButton: shadePart
                    allDesktopsButton: stickyPart
                    closeButton: closePart
                    buttons: options.titleButtonsRight
                }

                Text {
                    readonly property real from: left.width + 18
                    readonly property real to: row.width - right.width - 18
                    readonly property real wanted: Math.min(implicitWidth, Math.max(0, to - from))
                    width: wanted
                    x: Math.round(Math.max(from, Math.min(to - wanted, (row.width - wanted) / 2)))
                    anchors.verticalCenter: parent.verticalCenter
                    text: decoration.client.caption
                    textFormat: Text.PlainText
                    font: options.titleFont
                    color: root.ink
                    elide: Text.ElideRight
                }

                Component.onCompleted: decoration.installTitleItem(row)
            }
        }
    }

    Component { id: closePart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonClose } }
    Component { id: maximizePart; OrkaButton { frame: root; objectName: "maximizeButton"; buttonType: DecorationOptions.DecorationButtonMaximizeRestore } }
    Component { id: minimizePart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonMinimize } }
    Component { id: abovePart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonKeepAbove } }
    Component { id: belowPart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonKeepBelow } }
    Component { id: helpPart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonQuickHelp; visible: decoration.client.providesContextHelp } }
    Component { id: shadePart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonShade } }
    Component { id: stickyPart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonOnAllDesktops } }
    Component { id: appMenuPart; OrkaButton { frame: root; buttonType: DecorationOptions.DecorationButtonApplicationMenu; visible: decoration.client.hasApplicationMenu } }
    Component {
        id: menuPart
        Item {
            width: root.barHeight - 4
            height: root.barHeight
            MenuButton {
                anchors.centerIn: parent
                width: 18
                height: 18
            }
        }
    }
}
