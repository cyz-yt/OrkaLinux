.pragma library

var THEMES = {
    "lagoon": { hue: 193, deep: 215, turn: -0.8, chroma: 1.0, most: 1, lift: 0.17, text: "#031c20", folder: "OrkaLinux-Lagoon" },
    "coral": { hue: 14, deep: 342, turn: 1.0, chroma: 0.86, most: 0.172, lift: 0.06, text: "#ffffff", folder: "OrkaLinux-Coral" },
    "basalt": { hue: 266, deep: 268, turn: 0.0, chroma: 0.30, most: 0.05, lift: 0.0, text: "#ffffff", folder: "OrkaLinux-Basalt" }
}
var WINDOWS = {
    "#011f25": "lagoon", "#e8f3f2": "lagoon",
    "#26141e": "coral", "#f8eeee": "coral",
    "#181b20": "basalt", "#eff0f3": "basalt"
}

function known(name) { return THEMES[name] !== undefined ? name : "trench" }
function fromWindow(color) { return known(WINDOWS[String(color).toLowerCase()]) }

function wallpaper(theme, light) {
    var how = THEMES[theme]
    return how ? "file:///usr/share/wallpapers/" + how.folder + "/contents/" + (light ? "images" : "images_dark") + "/3840x2160.jpg" : ""
}
function ink(theme, light) {
    var how = THEMES[theme]
    return how && !light ? how.text : "#ffffff"
}

function toLinear(v) { return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4) }
function fromLinear(v) { return v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055 }
function linearRgb(light, chroma, hue) {
    var a = chroma * Math.cos(hue * Math.PI / 180), b = chroma * Math.sin(hue * Math.PI / 180)
    var l = Math.pow(light + 0.3963377774 * a + 0.2158037573 * b, 3)
    var m = Math.pow(light - 0.1055613458 * a - 0.0638541728 * b, 3)
    var s = Math.pow(light - 0.0894841775 * a - 1.2914855480 * b, 3)
    return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s]
}
function mod(v) { return ((v % 360) + 360) % 360 }

function tint(text, theme, lift) {
    var how = THEMES[theme]
    if (!how)
        return text
    var alpha = text.length > 7 ? text.substr(1, 2) : ""
    var c = []
    for (var i = text.length - 6; i < text.length; i += 2)
        c.push(toLinear(parseInt(text.substr(i, 2), 16) / 255))
    var l = Math.cbrt(0.4122214708 * c[0] + 0.5363325363 * c[1] + 0.0514459929 * c[2])
    var m = Math.cbrt(0.2119034982 * c[0] + 0.6806995451 * c[1] + 0.1073969566 * c[2])
    var s = Math.cbrt(0.0883024619 * c[0] + 0.2817188376 * c[1] + 0.6299787005 * c[2])
    var a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    var b = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    var light = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    var chroma = Math.sqrt(a * a + b * b), hue = mod(Math.atan2(b, a) * 180 / Math.PI)
    if (chroma < 0.004 || hue < 225 || hue > 325)
        return text
    var way = mod(how.hue - how.deep + 180) - 180
    hue = mod(how.deep + way * Math.min(1, Math.max(0, (light - 0.28) / 0.17)) + (hue - 272) * how.turn)
    if (lift)
        light += how.lift * Math.max(0, 1 - Math.pow(Math.abs(light - 0.52) / 0.20, 2))
    chroma = Math.min(chroma * how.chroma, how.most)
    var out = linearRgb(light, chroma, hue)
    while (chroma > 0.002 && (Math.min(out[0], out[1], out[2]) < -0.0005 || Math.max(out[0], out[1], out[2]) > 1.0005)) {
        chroma *= 0.96
        out = linearRgb(light, chroma, hue)
    }
    return "#" + alpha + out.map(function(v) {
        var n = Math.round(Math.min(1, Math.max(0, fromLinear(Math.max(0, v)))) * 255)
        return (n < 16 ? "0" : "") + n.toString(16)
    }).join("")
}
