import io.calamares.ui 1.0

import QtQuick 2.15

Rectangle {
    id: knob
    property bool on: false
    width: 44
    height: 24
    radius: 12
    color: on ? Branding.styleString(Branding.SidebarBackgroundCurrent) : "#3a4070"
    Behavior on color { ColorAnimation { duration: 150 } }
    Rectangle {
        x: knob.on ? knob.width - width - 3 : 3
        anchors.verticalCenter: parent.verticalCenter
        width: 18
        height: 18
        radius: 9
        color: "#ffffff"
        Behavior on x { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
    }
}
