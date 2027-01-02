import QtQuick
import QtQuick.Shapes
import org.kde.kwin.decoration

DecorationButton {
    id: button

    property Item frame
    readonly property string look: frame.look
    readonly property bool isClose: buttonType === DecorationOptions.DecorationButtonClose
    readonly property bool isMaximize: buttonType === DecorationOptions.DecorationButtonMaximizeRestore
    readonly property bool isMinimize: buttonType === DecorationOptions.DecorationButtonMinimize
    readonly property bool main: isClose || isMaximize || isMinimize

    height: frame.barHeight
    width: look === "square" ? 44 : look === "dots" ? 23 : 30
    opacity: enabled ? 1 : 0.35

    readonly property color dot: isClose ? "#ff6b6b" : isMinimize ? "#ffc46b" : isMaximize ? "#5fd38a" : frame.ink

    Rectangle {
        id: shape
        anchors.centerIn: parent
        width: button.look === "square" ? parent.width : button.look === "dots" ? 14 : 22
        height: button.look === "square" ? parent.height : width
        radius: button.look === "square" ? 0 : width / 2
        color: {
            if (button.look === "dots") {
                if (!button.main)
                    return Qt.alpha(button.frame.ink, button.toggled ? 0.5 : button.hovered ? 0.35 : 0.2);
                if (!button.frame.active && !button.hovered)
                    return Qt.alpha(button.frame.ink, 0.28);
                return button.pressed ? Qt.darker(button.dot, 1.25) : button.dot;
            }
            if (button.look === "square") {
                if (button.isClose)
                    return button.pressed ? "#a32f3a" : button.hovered ? "#e0505c" : button.frame.active ? "#c8414d" : "transparent";
                return Qt.alpha(button.frame.ink, button.pressed ? 0.26 : button.hovered ? 0.16 : button.toggled ? 0.2 : 0);
            }
            if (button.isClose && (button.frame.active || button.hovered))
                return button.pressed ? Qt.darker(button.frame.accent, 1.25) : button.hovered ? Qt.lighter(button.frame.accent, 1.15) : button.frame.accent;
            return Qt.alpha(button.frame.active ? button.frame.accent : button.frame.ink,
                            button.pressed ? 0.6 : button.hovered ? 0.48 : button.toggled ? 0.55 : button.frame.active ? 0.28 : 0.14);
        }
        Behavior on color { ColorAnimation { duration: 90 } }
    }

    Shape {
        anchors.centerIn: parent
        width: 10
        height: 10
        scale: button.look === "dots" ? 0.72 : button.look === "square" ? 1.05 : 0.95
        visible: button.look !== "dots" || button.hovered || !button.main
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeWidth: button.look === "dots" ? 1.7 : button.look === "square" ? 1.2 : 1.6
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            joinStyle: ShapePath.RoundJoin
            strokeColor: {
                if (button.look === "dots")
                    return button.main ? "#99000000" : button.frame.ink;
                if (button.isClose && (button.frame.active || button.hovered))
                    return button.look === "square" ? "#ffffff" : button.frame.accentInk;
                return button.frame.ink;
            }
            PathSvg {
                path: {
                    switch (button.buttonType) {
                    case DecorationOptions.DecorationButtonClose:
                        return "M 1.4 1.4 L 8.6 8.6 M 8.6 1.4 L 1.4 8.6";
                    case DecorationOptions.DecorationButtonMaximizeRestore:
                        return button.frame.maximized ? "M 5 0.9 L 9.1 5 L 5 9.1 L 0.9 5 Z" : "M 1 6.9 L 5 2.9 L 9 6.9";
                    case DecorationOptions.DecorationButtonMinimize:
                        return "M 1 3.3 L 5 7.3 L 9 3.3";
                    case DecorationOptions.DecorationButtonKeepAbove:
                        return "M 1 5 L 5 1 L 9 5 M 1 9 L 5 5 L 9 9";
                    case DecorationOptions.DecorationButtonKeepBelow:
                        return "M 1 1 L 5 5 L 9 1 M 1 5 L 5 9 L 9 5";
                    case DecorationOptions.DecorationButtonShade:
                        return "M 1 1.5 L 9 1.5 M 1 8.5 L 5 4.5 L 9 8.5";
                    case DecorationOptions.DecorationButtonOnAllDesktops:
                        return "M 1.5 5 A 3.5 3.5 0 1 1 8.5 5 A 3.5 3.5 0 1 1 1.5 5 Z";
                    case DecorationOptions.DecorationButtonQuickHelp:
                        return "M 2.6 3 A 2.4 2.4 0 1 1 5 5.4 L 5 6.6 M 5 9 L 5 9.05";
                    case DecorationOptions.DecorationButtonApplicationMenu:
                        return "M 1 2 L 9 2 M 1 5 L 9 5 M 1 8 L 9 8";
                    }
                    return "";
                }
            }
        }
    }
}
