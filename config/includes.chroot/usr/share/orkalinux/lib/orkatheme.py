"""Motywy OrkaLinux: Trench (domyślny), Lagoon, Coral i Basalt.

Motyw to zwykły globalny motyw KDE w wersji ciemnej i jasnej, więc działa też
z Ustawień systemowych. Programy Orka poznają go po nazwie schematu kolorów
i przeliczają swój fiolet na jego kolor tą samą funkcją, którą generator
(B4.2/generuj-motywy.py) robi schematy KDE i belki okien.
"""
import math
import os
import re

THEMES = {
    "trench": None,
    "lagoon": {"hue": 193, "deep": 215, "turn": -0.8, "chroma": 1.0, "lift": 0.17, "text": "#031c20"},
    "coral": {"hue": 14, "deep": 342, "turn": 1.0, "chroma": 0.86, "most": 0.172, "lift": 0.06, "text": "#ffffff"},
    "basalt": {"hue": 266, "deep": 268, "turn": 0.0, "chroma": 0.30, "most": 0.05, "lift": 0.0, "text": "#ffffff"},
}
FRAMES = {
    "trench": ("org.kde.breeze", "Breeze", None),
    "lagoon": ("org.kde.kwin.aurorae", "orkalinux_lagoon", None),
    "coral": ("org.kde.kwin.aurorae", "orkalinux_coral", ("XIA", "H")),
    "basalt": ("org.kde.kwin.aurorae", "orkalinux_basalt", None),
}
SCHEMES = {"trench": "OrkaLinux", "lagoon": "OrkaLinuxLagoon", "coral": "OrkaLinuxCoral", "basalt": "OrkaLinuxBasalt"}


def scheme(theme, dark):
    return SCHEMES[theme] + ("Dark" if dark else "Light")


def look(theme, dark):
    middle = "" if theme == "trench" else theme + "."
    return "org.orkalinux." + middle + ("desktop" if dark else "light.desktop")


def boot(screen, theme):
    return screen if theme in (None, "trench") else screen + "-" + theme


def boot_parts(name):
    for theme in THEMES:
        if name.endswith("-" + theme):
            return name[:-len(theme) - 1], theme
    return name, "trench"


def wallpaper(theme):
    if theme == "trench":
        return "/usr/share/desktop-base/orkalinux-theme/wallpaper"
    return "/usr/share/wallpapers/OrkaLinux-" + theme.capitalize()


def current():
    config = os.path.expanduser("~/.config")
    for path in (config + "/kdeglobals", config + "/kdedefaults/kdeglobals", "/etc/xdg/kdeglobals"):
        try:
            with open(path, encoding="utf-8") as f:
                group = None
                for line in f:
                    line = line.strip()
                    if line.startswith("["):
                        group = line
                    elif group == "[General]" and line.startswith("ColorScheme="):
                        name = line.split("=", 1)[1]
                        for theme in THEMES:
                            if name in (scheme(theme, True), scheme(theme, False)):
                                return theme
                        return None
        except OSError:
            continue
    return "trench"


def _to_linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _from_linear(v):
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def _oklch(rgb):
    r, g, b = (_to_linear(v) for v in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _linear_rgb(light, chroma, hue):
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l = (light + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (light - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (light - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def shift(rgb, theme, lift=True):
    """Kolor (0..1) w wersji motywu. Zmieniają się tylko niebieskie i fioletowe:
    zielone "gotowe", żółte ostrzeżenia, czerwone błędy i szarości zostają.
    lift=False: bez rozjaśniania, dla kolorów, które leżą na bieli."""
    how = THEMES.get(theme)
    if not how:
        return tuple(rgb)
    light, chroma, hue = _oklch(rgb)
    if chroma < 0.004 or not 225 <= hue <= 325:
        return tuple(rgb)
    way = (how["hue"] - how["deep"] + 180) % 360 - 180
    base = how["deep"] + way * min(1.0, max(0.0, (light - 0.28) / 0.17))
    hue = (base + (hue - 272) * how["turn"]) % 360
    if lift:
        light += how["lift"] * max(0.0, 1 - (abs(light - 0.52) / 0.20) ** 2)
    chroma = min(chroma * how["chroma"], how.get("most", 1))
    out = _linear_rgb(light, chroma, hue)
    while chroma > 0.002 and (min(out) < -0.0005 or max(out) > 1.0005):
        chroma *= 0.96
        out = _linear_rgb(light, chroma, hue)
    return tuple(min(1.0, max(0.0, _from_linear(max(0.0, v)))) for v in out)


_COLOR = re.compile(r"#([0-9a-fA-F]{6})\b|rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,")


_ON_ACCENT = """
button.primary label, button.tab:checked label, button.tab:checked image, .badge, button.tile .badge, .tile-mark,
button.install label, button.install-small label, menu menuitem:hover label, menu menuitem:hover cellview,
checkbutton check:checked { color: %s; }
"""


def tint(css, theme, lift=True):
    how = THEMES.get(theme)
    if not how:
        return css

    def change(m):
        if m.group(1):
            rgb = [int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            return "#%02x%02x%02x" % tuple(round(v * 255) for v in shift(rgb, theme, lift))
        rgb = [int(v) / 255 for v in m.group(2, 3, 4)]
        return "rgba(%d, %d, %d," % tuple(round(v * 255) for v in shift(rgb, theme, lift))
    css = _COLOR.sub(change, css)
    return css if how["text"] == "#ffffff" else css + _ON_ACCENT % how["text"]
