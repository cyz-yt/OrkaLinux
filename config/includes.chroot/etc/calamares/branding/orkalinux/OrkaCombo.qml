import io.calamares.ui 1.0

import QtQuick 2.15
import QtQuick.Window 2.15
import QtQuick.Controls.Basic as C

Item {
    id: root
    property string label: ""
    property alias model: box.model
    property alias textRole: box.textRole
    property alias valueRole: box.valueRole
    property alias count: box.count
    property int current: -1
    property string fallback: ""
    signal picked(int index)

    function indexOfValue(v) { return box.indexOfValue(v); }
    function valueAt(i) { return box.valueAt(i); }
    function textAt(i) { return box.textAt(i); }

    readonly property color accent: Branding.styleString(Branding.SidebarBackgroundCurrent)
    readonly property color textColor: "#eceefa"
    readonly property color mutedColor: "#a0a6c4"

    implicitWidth: 260
    implicitHeight: caption.visible ? 62 : 40

    Text {
        id: caption
        visible: text !== ""
        width: parent.width
        text: root.label
        color: root.mutedColor
        font.pointSize: 9.5
        elide: Text.ElideRight
    }
    C.ComboBox {
        id: box
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 40
        onActivated: (index) => { root.picked(index); sync(); }
        onCountChanged: sync()
        Component.onCompleted: sync()

        function sync() { currentIndex = root.current; }
        Connections {
            target: root
            function onCurrentChanged() { box.sync() }
        }

        property string typed: ""
        Timer {
            id: typedReset
            interval: 1200
            onTriggered: box.typed = ""
        }
        Keys.priority: Keys.BeforeItem
        Keys.onPressed: (event) => {
            if (!event.text || event.text < "!" || event.modifiers & (Qt.ControlModifier | Qt.AltModifier))
                return;
            event.accepted = true;
            typed += event.text.toLowerCase();
            typedReset.restart();
            for (var i = 0; i < count; i++) {
                if (textAt(i).toLowerCase().indexOf(typed) !== 0)
                    continue;
                if (popup.visible) {
                    while (highlightedIndex < i && highlightedIndex < count - 1)
                        incrementCurrentIndex();
                    while (highlightedIndex > i)
                        decrementCurrentIndex();
                } else {
                    root.picked(i);
                }
                break;
            }
        }

        contentItem: Text {
            leftPadding: 16
            rightPadding: 34
            text: box.currentIndex < 0 && root.fallback ? root.fallback : box.displayText
            color: root.textColor
            font.pointSize: 10.5
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        indicator: Canvas {
            x: box.width - width - 16
            y: (box.height - height) / 2
            width: 12
            height: 7
            onPaint: {
                var c = getContext("2d");
                c.reset();
                c.strokeStyle = root.mutedColor;
                c.lineWidth = 2;
                c.moveTo(1, 1);
                c.lineTo(6, 6);
                c.lineTo(11, 1);
                c.stroke();
            }
        }
        background: Rectangle {
            radius: 12
            color: "#181b32"
            border.width: 1
            border.color: box.hovered || box.activeFocus || box.popup.visible ? root.accent : "#2c3156"
        }
        delegate: C.ItemDelegate {
            id: row
            required property int index
            width: ListView.view ? ListView.view.width : 0
            height: 34
            highlighted: box.highlightedIndex === index
            contentItem: Text {
                leftPadding: 6
                text: box.textAt(row.index)
                color: row.highlighted ? "#ffffff" : root.textColor
                font.pointSize: 10.5
                font.bold: box.currentIndex === row.index
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }
            background: Rectangle {
                radius: 8
                color: row.highlighted ? root.accent : "transparent"
            }
        }
        popup: C.Popup {
            property real below: 400
            readonly property real wanted: Math.min(contentItem.implicitHeight + 12, 260)
            readonly property bool upwards: below < Math.min(wanted, 180)
            onAboutToShow: below = box.Window.height - box.mapToItem(null, 0, box.height).y - 10
            y: upwards ? -height - 6 : box.height + 6
            width: box.width
            height: upwards ? wanted : Math.min(wanted, below)
            padding: 6
            contentItem: ListView {
                clip: true
                implicitHeight: contentHeight
                model: box.popup.visible ? box.delegateModel : null
                currentIndex: box.highlightedIndex
                highlightMoveDuration: 0
                boundsBehavior: Flickable.StopAtBounds
                C.ScrollBar.vertical: C.ScrollBar { policy: C.ScrollBar.AsNeeded }
            }
            background: Rectangle {
                radius: 12
                color: "#181b32"
                border.width: 1
                border.color: "#3a4070"
            }
        }
    }
}
