import QtQuick
import "file:///usr/share/orkalinux/lib/orkatheme.js" as Theme

Item {
    id: look
    visible: false
    readonly property string dir: "/usr/share/desktop-base/orkalinux-theme/"
    readonly property bool ours: String(config.background).indexOf(dir) === 0
    readonly property bool system: ours && mode.item !== null && mode.item.light === true
    readonly property string theme: ours && mode.item !== null ? Theme.known(mode.item.theme) : "trench"
    property bool light: system

    readonly property string background: theme !== "trench" ? Theme.wallpaper(theme, system)
        : (system ? dir + "wallpaper/contents/images/3840x2160.jpg" : config.background)
    readonly property string icons: "file:///usr/share/icons/" + (light ? "breeze" : "breeze-dark") + "/actions/22/"

    function shade(color) { return Theme.tint(color, theme, !light) }
    function pick(dark, bright) { return shade(light ? bright : dark) }
    readonly property color text: pick("#ffffff", "#14183a")
    readonly property color soft: pick("#c9ccf5", "#3f467c")      // data, sesja, podpowiedzi
    readonly property color button: pick("#dfe1ff", "#262b5e")    // napisy na przyciskach
    readonly property color hover: pick("#33ffffff", "#264f58f0")
    readonly property color chip: pick("#1fffffff", "#144f58f0")
    readonly property color field: pick("#24ffffff", "#c8ffffff")
    readonly property color line: pick("#40ffffff", "#554f58c8")
    readonly property color focused: pick("#b38a93ff", "#c04f58f0")
    readonly property color accent: shade("#6257ff")    // wypełnione przyciski
    readonly property color accentHover: shade("#7a70ff")
    readonly property color ink: Theme.ink(theme, light)          // napis na nich
    readonly property color bad: light ? "#c4264a" : "#ff8098"
    readonly property color warn: light ? "#8a5a00" : "#ffc857"

    Loader { id: mode; source: "file:///var/lib/orkalinux/login/Mode.qml" }
}
