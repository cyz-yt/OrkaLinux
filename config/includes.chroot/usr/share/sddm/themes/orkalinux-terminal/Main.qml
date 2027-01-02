import QtQuick
import "../orkalinux-common"
import "../orkalinux-common/Day.js" as Day

Rectangle {
    id: root
    width: 1920
    height: 1080
    readonly property real s: Math.max(0.6, Math.min(2, Math.min(height / 1080, width / 1700)))
    readonly property string mono: "monospace"
    gradient: Gradient {
        GradientStop { position: 0.0; color: root.look.pick("#05061f", "#f6f7ff") }
        GradientStop { position: 0.4; color: root.look.pick("#080a28", "#f6f7ff") }
        GradientStop { position: 1.0; color: root.look.pick("#03041a", "#f6f7ff") }
    }

    Image {
        anchors.fill: parent
        source: root.look.background
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }
    Rectangle {
        anchors.fill: parent
        color: root.look.pick("#d004051a", "#e0f6f7ff")
    }

    Core { id: core }
    readonly property var look: core.look

    readonly property var art: [
        "   ____       __         __    _",
        "  / __ \\_____/ /______ _/ /   (_)___  __  ___  __",
        " / / / / ___/ //_/ __ `/ /   / / __ \\/ / / / |/_/",
        "/ /_/ / /  / ,< / /_/ / /___/ / / / / /_/ />  <",
        "\\____/_/  /_/|_|\\__,_/_____/_/_/ /_/\\__,_/_/|_|"
    ]
    function artColor(p) {
        var a = root.look.light ? [[0, 112, 196], [88, 66, 226], [178, 44, 204]] : [[63, 183, 255], [122, 92, 255], [224, 92, 255]]
        var i = p < 0.55 ? 0 : 1
        var k = i === 0 ? p / 0.55 : (p - 0.55) / 0.45
        var c = "#"
        for (var j = 0; j < 3; j++)
            c += ("0" + Math.round(a[i][j] + (a[i + 1][j] - a[i][j]) * k).toString(16)).slice(-2)
        return root.look.shade(c)
    }

    Column {
        x: 120 * root.s
        y: 110 * root.s
        spacing: 0
        Canvas {
            id: banner
            readonly property real cell: metrics.advanceWidth / 10
            readonly property real line: 26 * root.s
            width: Math.ceil(cell * 50)
            height: line * 5 + 10 * root.s
            onCellChanged: requestPaint()
            Connections {
                target: root.look
                function onLightChanged() { banner.requestPaint() }
                function onThemeChanged() { banner.requestPaint() }
            }
            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                ctx.font = "bold " + Math.round(22 * root.s) + "px " + root.mono
                ctx.textBaseline = "top"
                for (var y = 0; y < root.art.length; y++)
                    for (var x = 0; x < root.art[y].length; x++) {
                        ctx.fillStyle = root.artColor(x / 49)
                        ctx.fillText(root.art[y].charAt(x), x * cell, y * line)
                    }
            }
        }
        TextMetrics {
            id: metrics
            font.family: root.mono
            font.pixelSize: Math.round(22 * root.s)
            font.bold: true
            text: "MMMMMMMMMM"
        }
        Item { width: 1; height: 28 * root.s }
        Line { text: "@ORKA_NAME@ @ORKA_VERSION@ \"@ORKA_CODENAME@\"  ·  build @ORKA_BUILD@  ·  tty1"; color: root.look.pick("#8086c4", "#5a609c") }
        Line { text: Day.short(core.now, core.uiLocale, core.lang); color: root.look.pick("#8086c4", "#5a609c") }
        Item { width: 1; height: 34 * root.s }
        Row {
            Line { text: "orkalinux"; color: root.look.pick("#7dffb0", "#0f7a47") }
            Line { text: " login: " }
            Line { text: core.userName; color: root.look.text; font.bold: true }
        }
        Row {
            Line { id: ask; text: core.t.password.toLowerCase() + (core.lang === "fr" ? " : " : ": ") }
            TextInput {
                id: password
                width: Math.max(contentWidth + 20 * root.s, 40 * root.s)
                height: ask.height
                verticalAlignment: TextInput.AlignVCenter
                echoMode: TextInput.Password
                passwordCharacter: "●"
                color: root.look.text
                font.family: root.mono
                font.pixelSize: 22 * root.s
                focus: true
                readOnly: core.busy
                onTextChanged: if (text.length > 0) core.failed = false
                Component.onCompleted: { core.input = password; forceActiveFocus() }
                cursorDelegate: Rectangle {
                    width: 13 * root.s
                    color: root.look.pick("#8f86ff", "#5a50e6")
                    SequentialAnimation on opacity {
                        running: true; loops: Animation.Infinite
                        PropertyAction { value: 1 }
                        PauseAnimation { duration: 550 }
                        PropertyAction { value: 0 }
                        PauseAnimation { duration: 450 }
                    }
                }
                Keys.onPressed: function(event) {
                    var done = true
                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) core.login()
                    else if (event.key === Qt.Key_F1) core.nextUser()
                    else if (event.key === Qt.Key_F2) core.nextSession()
                    else if (event.key === Qt.Key_F3) core.nextLayout()
                    else if (event.key === Qt.Key_F10) core.power(0)
                    else if (event.key === Qt.Key_F11) core.power(1)
                    else if (event.key === Qt.Key_F12) core.power(2)
                    else done = false
                    event.accepted = done
                }
            }
        }
        Line { text: core.status.length > 0 ? core.status : " "; color: core.statusColor }
    }
    MouseArea { anchors.fill: parent; z: -1; onClicked: core.focusInput() }

    Rectangle {
        x: 120 * root.s
        width: root.width - 240 * root.s
        anchors.bottom: keys.top
        anchors.bottomMargin: 20 * root.s
        height: 1
        color: root.look.pick("#22ffffff", "#2e3a40b0")
    }
    Row {
        id: keys
        x: 120 * root.s
        width: root.width - 240 * root.s
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 66 * root.s
        readonly property var entries: [
            { key: "F1", label: core.t.user, on: core.userCount > 1, act: function() { core.nextUser() } },
            { key: "F2", label: core.t.session + ": " + core.sessionName, on: true, act: function() { core.nextSession() } },
            { key: "F3", label: core.t.keyboard + ": " + core.layoutName, on: core.layoutName.length > 0, act: function() { core.nextLayout() } },
            { key: "F10", label: core.t.suspend.toLowerCase(), on: sddm.canSuspend, act: function() { core.power(0) } },
            { key: "F11", label: core.t.reboot.toLowerCase(), on: sddm.canReboot, act: function() { core.power(1) } },
            { key: "F12", label: core.t.shutdown.toLowerCase(), on: sddm.canPowerOff, act: function() { core.power(2) } }
        ].filter(function(e) { return e.on })
        spacing: Math.max(16 * root.s, (width - used) / Math.max(1, entries.length - 1))
        property real used: 0
        function measure() {
            var sum = 0
            for (var i = 0; i < children.length; i++)
                if (children[i].isKey) sum += children[i].width
            used = sum
        }
        Repeater {
            model: keys.entries
            onItemAdded: keys.measure()
            Row {
                readonly property bool isKey: true
                spacing: 9 * root.s
                onWidthChanged: keys.measure()
                Rectangle {
                    width: keyText.implicitWidth + 18 * root.s
                    height: keyText.implicitHeight + 4 * root.s
                    radius: 5 * root.s
                    color: keyMouse.containsMouse ? root.look.shade("#aa6257ff") : root.look.pick("#556257ff", "#e06257ff")
                    Text {
                        id: keyText
                        anchors.centerIn: parent
                        text: modelData.key
                        color: "#ffffff"
                        font { family: root.mono; pixelSize: 18 * root.s; bold: true }
                    }
                    MouseArea {
                        id: keyMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: modelData.act()
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: modelData.label
                    color: root.look.pick("#a7abe6", "#4a5090")
                    font { family: root.mono; pixelSize: 18 * root.s }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: modelData.act() }
                }
            }
        }
    }

    component Line: Text {
        color: root.look.pick("#c9ccf7", "#262b5e")
        font.family: root.mono
        font.pixelSize: 22 * root.s
        height: 34 * root.s
        verticalAlignment: Text.AlignVCenter
    }
}
