import configparser
import math
import os
import shlex
import shutil
import subprocess
import sys
import threading

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orkatheme

LANGS = ("en", "pl", "de", "fr")
LOGO_WHITE = "/usr/share/pixmaps/orkalinux/orkalinux-logo-white.png"
IS_LIVE = os.path.exists("/run/live/medium")
LANG_FILE = os.path.expanduser("~/.config/orkalinux/lang")
LANG_NAMES = {"en": "English", "pl": "Polski", "de": "Deutsch", "fr": "Français"}

ACCENT = "#4f58f0"


def system_lang():
    if IS_LIVE:
        try:
            with open(LANG_FILE) as f:
                code = f.read().strip()
            if code:
                return code if code in LANGS else "en"
        except OSError:
            pass
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var, "")
        if value and value not in ("C", "POSIX"):
            code = value.split(":")[0][:2]
            return code if code in LANGS else "en"
    return "en"


COMMON = {
    "en": {
        "close": "Close", "cancel": "Cancel", "apply": "Apply", "ok": "OK",
        "live_only_installed": "This works after OrkaLinux is installed. In the live system nothing is kept after a restart.",
        "term_done": "Done! This window will close in a moment.",
        "term_failed": "Something went wrong - check the messages above. Press Enter to close.",
        "no_terminal": "Could not open the terminal.",
    },
    "pl": {
        "close": "Zamknij", "cancel": "Anuluj", "apply": "Zastosuj", "ok": "OK",
        "live_only_installed": "To działa po zainstalowaniu OrkaLinux. W wersji live po restarcie nic nie zostaje.",
        "term_done": "Gotowe! Okno zaraz się zamknie.",
        "term_failed": "Coś poszło nie tak – sprawdź komunikaty powyżej. Enter zamyka okno.",
        "no_terminal": "Nie udało się otworzyć terminala.",
    },
    "de": {
        "close": "Schließen", "cancel": "Abbrechen", "apply": "Anwenden", "ok": "OK",
        "live_only_installed": "Das funktioniert, sobald OrkaLinux installiert ist. Im Live-System bleibt nach einem Neustart nichts erhalten.",
        "term_done": "Fertig! Das Fenster schließt sich gleich.",
        "term_failed": "Etwas ist schiefgelaufen - sieh dir die Meldungen oben an. Enter schließt das Fenster.",
        "no_terminal": "Das Terminal konnte nicht geöffnet werden.",
    },
    "fr": {
        "close": "Fermer", "cancel": "Annuler", "apply": "Appliquer", "ok": "OK",
        "live_only_installed": "Cela fonctionne une fois OrkaLinux installé. Dans le système live, rien n'est gardé après un redémarrage.",
        "term_done": "Terminé ! La fenêtre va se fermer.",
        "term_failed": "Un problème est survenu - regarde les messages ci-dessus. Entrée ferme la fenêtre.",
        "no_terminal": "Impossible d'ouvrir le terminal.",
    },
}


class Texts:

    def __init__(self, table, lang=None):
        self.lang = lang or system_lang()
        self.table = table

    def __getitem__(self, key):
        for lang in (self.lang, "en"):
            for source in (self.table.get(lang, {}), COMMON.get(lang, {})):
                if key in source:
                    return source[key]
        return key


CSS = """
window.orka, window.orka > box { background-color: #070b26; }

.hero-title { color: #ffffff; font-size: 26px; font-weight: 800; }
.hero-sub { color: rgba(255, 255, 255, 0.70); font-size: 12px; }

/* Zakładki pod nagłówkiem – w stylu kart z OrkaLinux Hello */
.tabs { background-color: #070b26; }
button.tab {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 7px 16px;
    box-shadow: none;
    text-shadow: none;
    -gtk-icon-shadow: none;
    transition: all 200ms cubic-bezier(0.25, 0.46, 0.45, 0.94);
}
button.tab label { color: rgba(255, 255, 255, 0.80); font-weight: bold; }
button.tab image { color: rgba(255, 255, 255, 0.80); }
button.tab:hover { background-color: rgba(90, 110, 255, 0.18); border-color: rgba(140, 155, 255, 0.60); }
button.tab:checked {
    background-image: linear-gradient(90deg, #2b3bff, #6a2bff);
    border-color: transparent;
    box-shadow: 0 4px 14px rgba(60, 70, 255, 0.35);
}
button.tab:checked label, button.tab:checked image { color: #ffffff; }

.page-title { color: #ffffff; font-size: 18px; font-weight: 800; }
.page-sub { color: rgba(255, 255, 255, 0.60); font-size: 12px; }
.section { color: #8f9cff; font-weight: bold; font-size: 12px; }
.text { color: #d7dcff; }
.dim { color: rgba(255, 255, 255, 0.55); font-size: 11px; }
.big { color: #ffffff; font-size: 15px; font-weight: bold; }
.ok { color: #3ddc97; font-weight: bold; }
.warn { color: #ffc857; font-weight: bold; }

/* Karty */
.card {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 14px 16px;
    transition: all 220ms ease-out;
}
button.tile {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.045);
    border: 2px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 10px;
    box-shadow: none;
    text-shadow: none;
    -gtk-icon-shadow: none;
    transition: all 180ms ease-out;
}
button.tile:hover { background-color: rgba(79, 88, 240, 0.14); border-color: rgba(140, 155, 255, 0.45); }
button.tile.selected { background-color: rgba(79, 88, 240, 0.22); border-color: #6c78ff; }
button.tile:disabled { opacity: 0.55; }
button.tile label { color: #ffffff; }
.online { background-color: rgba(255, 255, 255, 0.045); border: 2px solid rgba(255, 255, 255, 0.07); border-radius: 16px; padding: 10px; }
.tile-name { color: #ffffff; font-weight: bold; }
.tile-desc { color: rgba(255, 255, 255, 0.55); font-size: 11px; }
.badge { background-color: #4f58f0; color: #ffffff; border-radius: 10px; padding: 1px 8px; font-size: 10px; font-weight: bold; }
.badge-ok { background-color: rgba(61, 220, 151, 0.18); color: #3ddc97; border-radius: 10px; padding: 1px 8px; font-size: 10px; font-weight: bold; }
/* pasek na dole: co jest wybrane, ale jeszcze nie zastosowane */
.applybar { background-color: #12162c; border-top: 1px solid rgba(140, 155, 255, 0.28); padding: 12px 28px; }
.applybar .todo { color: #ffffff; font-weight: bold; }
.applybar .todo-sub { color: rgba(255, 255, 255, 0.62); font-size: 12px; }

/* Przyciski */
button.primary {
    background-image: linear-gradient(90deg, #2b3bff, #6a2bff);
    border: none;
    border-radius: 10px;
    padding: 7px 20px;
    text-shadow: none;
    box-shadow: none;
}
button.primary label { color: #ffffff; font-weight: bold; }
button.primary:hover { background-image: linear-gradient(90deg, #4050ff, #7d45ff); }
button.primary:disabled { background-image: none; background-color: rgba(255, 255, 255, 0.08); }
button.primary:disabled label { color: rgba(255, 255, 255, 0.35); }
button.ghost {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 10px;
    padding: 7px 18px;
    text-shadow: none;
    box-shadow: none;
}
button.ghost label { color: #ffffff; }
button.ghost:hover { background-color: rgba(255, 255, 255, 0.16); }
button.ghost.selected { background-color: rgba(79, 88, 240, 0.22); border-color: #6c78ff; }
button.small {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 9px;
    padding: 3px 12px;
    min-height: 0;
    text-shadow: none;
    box-shadow: none;
}
button.small label { color: #ffffff; font-size: 12px; }
button.small:hover { background-color: rgba(79, 88, 240, 0.45); }
button.danger {
    background-image: none;
    background-color: rgba(255, 92, 122, 0.12);
    border: 1px solid rgba(255, 92, 122, 0.35);
    border-radius: 10px;
    padding: 7px 18px;
    text-shadow: none;
    box-shadow: none;
}
button.danger label { color: #ff8098; }
button.danger:hover { background-color: rgba(255, 92, 122, 0.22); }

button.ghost:disabled, button.danger:disabled { background-color: rgba(255, 255, 255, 0.04); border-color: rgba(255, 255, 255, 0.06); }
button.ghost:disabled label, button.danger:disabled label { color: rgba(255, 255, 255, 0.35); }

/* Listy rozwijane i ich menu */
combobox button {
    background-image: none;
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 10px;
    text-shadow: none;
    box-shadow: none;
    outline: none;
}
combobox button:hover, combobox button:focus, combobox button:checked { background-image: none; background-color: rgba(255, 255, 255, 0.17); border-color: rgba(140, 155, 255, 0.60); }
combobox button label, combobox button cellview, combobox arrow { color: #ffffff; }
menu { background-color: #0f1438; border: 1px solid rgba(140, 155, 255, 0.30); border-radius: 10px; padding: 4px; }
menu menuitem { background-image: none; background-color: transparent; color: #e3e7ff; border: none; border-radius: 7px; padding: 6px 12px; }
menu menuitem label, menu menuitem cellview { color: #e3e7ff; }
menu menuitem:hover { background-color: #4f58f0; }
menu menuitem:hover label, menu menuitem:hover cellview { color: #ffffff; }

switch { border-radius: 14px; background-image: none; background-color: rgba(255, 255, 255, 0.15); border: none; }
switch:checked { background-color: #4f58f0; }
switch slider { border-radius: 14px; background-image: none; background-color: #ffffff; border: none; box-shadow: none; }
switch:disabled { background-color: rgba(255, 255, 255, 0.07); }
switch:checked:disabled { background-color: rgba(79, 88, 240, 0.30); }
switch:disabled slider { background-color: rgba(255, 255, 255, 0.35); }

checkbutton label { color: #e3e7ff; }
checkbutton check {
    -gtk-icon-source: none;
    background-image: none;
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.28);
    border-radius: 5px;
    min-width: 16px;
    min-height: 16px;
    box-shadow: none;
    color: #ffffff;
}
checkbutton:hover check { border-color: rgba(140, 155, 255, 0.70); }
checkbutton check:checked { -gtk-icon-source: -gtk-icontheme("object-select-symbolic"); background-color: #4f58f0; border-color: #4f58f0; }
checkbutton:disabled { opacity: 0.45; }
scale trough { background-image: none; border: none; background-color: rgba(255, 255, 255, 0.12); border-radius: 4px; min-height: 6px; }
scale highlight { background-image: none; border: none; background-color: #4f58f0; border-radius: 4px; }
scale slider { background-color: #ffffff; border-radius: 10px; min-width: 18px; min-height: 18px; }
scale value, scale marks label { color: rgba(255, 255, 255, 0.6); }
levelbar trough { background-image: none; border: none; background-color: rgba(255, 255, 255, 0.10); border-radius: 6px; min-height: 10px; }
levelbar block.filled { background-image: none; border: none; background-color: #4f58f0; border-radius: 6px; }
progressbar trough { background-image: none; border: none; background-color: rgba(255, 255, 255, 0.10); border-radius: 4px; min-height: 8px; }
progressbar progress { background-image: linear-gradient(90deg, #2b3bff, #8a5bff); border: none; border-radius: 4px; min-height: 8px; }

entry { background-color: rgba(255, 255, 255, 0.06); color: #ffffff; border: 1px solid rgba(255, 255, 255, 0.15); border-radius: 8px; padding: 6px 8px; }
scrolledwindow, viewport, list, flowbox, flowboxchild { background-color: transparent; }
list row { background-color: transparent; }

.footer { background-color: #070a1a; border-top: 1px solid rgba(255, 255, 255, 0.07); }

.scrim { background-color: rgba(3, 5, 20, 0.62); }
.sheet {
    background-color: #0f1438;
    border: 1px solid rgba(140, 155, 255, 0.30);
    border-radius: 18px;
    padding: 22px 24px 18px 24px;
    box-shadow: 0 18px 50px rgba(0, 0, 0, 0.55);
}
.sheet-title { color: #ffffff; font-size: 16px; font-weight: bold; }
.sheet-text { color: rgba(225, 230, 255, 0.80); }
.sheet-icon { color: #8a93ff; }
.sheet-error .sheet-icon { color: #ff8098; }
.sheet-details, .sheet-details label { color: rgba(255, 255, 255, 0.55); }
.mono { font-family: monospace; font-size: 11px; color: rgba(225, 230, 255, 0.75); }

dialog.orka, dialog.orka box, dialog.orka .dialog-action-area { background-color: #0b1033; }
dialog.orka label { color: #e3e7ff; }
messagedialog.orka, messagedialog.orka box { background-color: #0b1033; }
messagedialog.orka label { color: #e3e7ff; }
"""


LIGHT_CSS = """
.hero-title { color: #161a48; }
.hero-sub { color: rgba(22, 26, 72, 0.72); }
window.orka, window.orka > box, .tabs { background-color: #f3f5fc; }
button.tab { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.12); }
button.tab label, button.tab image { color: rgba(22, 26, 54, 0.80); }
button.tab:hover { background-color: #eef0ff; border-color: #8a93ff; }
button.tab:checked { border-color: transparent; }
button.tab:checked label, button.tab:checked image { color: #ffffff; }

.page-title, .big { color: #161a36; }
.page-sub { color: rgba(22, 26, 54, 0.62); }
.section { color: #3b46d6; }
.text { color: #252a4a; }
.dim { color: rgba(22, 26, 54, 0.58); }
.ok { color: #138a5a; }
.warn { color: #b7791f; }

.card { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.12); }
button.tile { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.10); }
button.tile:hover { background-color: #eef0ff; border-color: rgba(108, 120, 255, 0.60); }
button.tile.selected { background-color: rgba(79, 88, 240, 0.12); border-color: #6c78ff; }
button.tile label, .tile-name { color: #161a36; }
.online { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.10); }
button.small { background-color: rgba(30, 40, 120, 0.06); border-color: rgba(30, 40, 120, 0.14); }
button.small label { color: #161a36; }
button.small:hover { background-color: rgba(79, 88, 240, 0.20); }
.tile-desc { color: rgba(22, 26, 54, 0.58); }
button.tile .badge { color: #ffffff; }
button.tile .badge-ok { color: #138a5a; }
.badge-ok { background-color: rgba(19, 138, 90, 0.12); color: #138a5a; }
.applybar { background-color: #ffffff; border-top-color: rgba(30, 40, 120, 0.16); }
.applybar .todo { color: #161a36; }
.applybar .todo-sub { color: rgba(22, 26, 54, 0.62); }

button.primary:disabled { background-color: rgba(20, 30, 90, 0.10); }
button.primary:disabled label { color: rgba(22, 26, 54, 0.40); }
button.ghost { background-color: rgba(30, 40, 120, 0.06); border-color: rgba(30, 40, 120, 0.14); }
button.ghost label, button.ghost image { color: #161a36; }
button.ghost:hover { background-color: rgba(30, 40, 120, 0.12); }
button.ghost.selected { background-color: rgba(79, 88, 240, 0.12); border-color: #6c78ff; }
button.danger label { color: #d0324f; }
button.ghost:disabled, button.danger:disabled { background-color: rgba(30, 40, 120, 0.03); border-color: rgba(30, 40, 120, 0.08); }
button.ghost:disabled label, button.danger:disabled label { color: rgba(22, 26, 54, 0.38); }
combobox button { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.20); }
combobox button:hover, combobox button:focus, combobox button:checked { background-color: #eef0ff; border-color: #8a93ff; }
combobox button label, combobox button cellview, combobox arrow { color: #161a36; }
menu { background-color: #ffffff; border-color: rgba(79, 88, 240, 0.30); }
menu menuitem label, menu menuitem cellview { color: #252a4a; }
menu menuitem:hover label, menu menuitem:hover cellview { color: #ffffff; }

switch { background-color: rgba(20, 30, 90, 0.18); }
switch:checked { background-color: #4f58f0; }
/* biale kolko na bialej karcie potrzebuje obwodki */
switch slider { border: 1px solid rgba(20, 30, 90, 0.30); }
switch:checked slider { border-color: #4f58f0; }
switch:disabled { background-color: rgba(20, 30, 90, 0.08); }
switch:checked:disabled { background-color: rgba(79, 88, 240, 0.28); }
switch:disabled slider { background-color: rgba(255, 255, 255, 0.75); border-color: rgba(20, 30, 90, 0.12); }
checkbutton label { color: #252a4a; }
checkbutton check { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.30); }
checkbutton check:checked { background-color: #4f58f0; border-color: #4f58f0; }
scale trough { background-color: rgba(20, 30, 90, 0.12); }
scale value, scale marks label { color: rgba(22, 26, 54, 0.60); }
levelbar trough { background-color: rgba(20, 30, 90, 0.10); }
progressbar trough { background-color: rgba(20, 30, 90, 0.10); }
entry { background-color: #ffffff; color: #161a36; border-color: rgba(30, 40, 120, 0.20); }

.footer { background-color: #e8ebf8; border-top-color: rgba(20, 30, 90, 0.10); }

.scrim { background-color: rgba(10, 15, 50, 0.35); }
.sheet { background-color: #ffffff; border-color: rgba(79, 88, 240, 0.30); box-shadow: 0 18px 50px rgba(10, 15, 60, 0.25); }
.sheet-title { color: #161a36; }
.sheet-text { color: rgba(22, 26, 54, 0.80); }
.sheet-icon { color: #4f58f0; }
.sheet-error .sheet-icon { color: #d0324f; }
.sheet-details, .sheet-details label { color: rgba(22, 26, 54, 0.55); }
.mono { color: rgba(22, 26, 54, 0.80); }
"""

_light_provider = None
_dark_provider = None
_extra_css = ""


def theme():
    return Trench.theme


def set_theme(name):
    name = name if name in orkatheme.THEMES else "trench"
    if name == Trench.theme:
        return
    Trench.theme = name
    Trench.painted = None
    if _dark_provider is not None:
        _dark_provider.load_from_data(orkatheme.tint(CSS + _extra_css, name).encode("utf-8"))
    if _light_provider is not None:
        _light_provider.load_from_data(orkatheme.tint(LIGHT_CSS, name, lift=False).encode("utf-8"))


def themed(rgb, dark=True):
    return orkatheme.shift(rgb[:3], Trench.theme, lift=dark) + tuple(rgb[3:])


def set_light(on):
    global _light_provider
    Trench.light = bool(on)
    screen = Gdk.Screen.get_default()
    if on and _light_provider is None:
        _light_provider = Gtk.CssProvider()
        _light_provider.load_from_data(orkatheme.tint(LIGHT_CSS, Trench.theme, lift=False).encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(screen, _light_provider, Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
    elif not on and _light_provider is not None:
        Gtk.StyleContext.remove_provider_for_screen(screen, _light_provider)
        _light_provider = None


_css_loaded = False


def load_css(extra=""):
    global _css_loaded, _dark_provider, _extra_css
    if _css_loaded:
        return
    _extra_css = extra
    provider = _dark_provider = Gtk.CssProvider()
    provider.load_from_data(orkatheme.tint(CSS + extra, Trench.theme).encode("utf-8"))
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)
    _css_loaded = True
    set_light(not is_dark_mode())


LAYERS = [
    (1.02, 2.90, (0.420, 0.310, 1.000)),
    (0.90, 2.35, (0.300, 0.240, 0.950)),
    (0.78, 1.90, (0.215, 0.185, 0.800)),
    (0.665, 1.52, (0.140, 0.135, 0.650)),
    (0.55, 1.20, (0.082, 0.082, 0.480)),
    (0.44, 0.93, (0.047, 0.052, 0.320)),
    (0.33, 0.70, (0.027, 0.031, 0.190)),
]
SURFACE = (0.560, 0.440, 1.000)
LAYERS_LIGHT = [(0.640, 0.680, 0.990), (0.710, 0.745, 0.995), (0.780, 0.805, 1.000), (0.845, 0.862, 1.000),
                (0.898, 0.908, 1.000), (0.940, 0.946, 1.000), (0.972, 0.975, 1.000)]
SURFACE_LIGHT = (0.560, 0.600, 0.970)


class Trench(Gtk.DrawingArea):

    light = False
    theme = orkatheme.current() or "trench"
    painted = None

    def __init__(self):
        super().__init__()
        self.t = 0.0
        self.add_tick_callback(self.on_tick)
        self.connect("draw", self.on_draw)

    def on_tick(self, widget, clock):
        now = clock.get_frame_time() / 1_000_000
        if now - self.t >= 0.04:
            self.t = now
            self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def outline(self, cr, i, w, h):
        rx, ry = LAYERS[i][0] * w, LAYERS[i][1] * h
        t = self.t * 0.22
        for step in range(97):
            a = step * math.tau / 96
            r = (1 + 0.050 * math.sin(3 * a + i * 0.55 + t) + 0.035 * math.sin(5 * a - i * 0.8 - t * 1.3)
                 + 0.018 * math.sin(8 * a + i * 1.4 + t * 0.8))
            x, y = w * 0.20 + rx * r * math.cos(a), h * 0.50 + ry * r * math.sin(a)
            if step:
                cr.line_to(x, y)
            else:
                cr.move_to(x, y)
        cr.close_path()

    def on_draw(self, widget, cr):
        w = self.get_allocated_width()
        h = self.get_allocated_height()
        light = self.light
        if Trench.painted is None or Trench.painted[0] != light:
            colors = LAYERS_LIGHT if light else [c for _rx, _ry, c in LAYERS]
            Trench.painted = (light, themed(SURFACE_LIGHT if light else SURFACE, not light), [themed(c, not light) for c in colors],
                              themed((0.16, 0.18, 0.56) if light else (0, 0, 0.05), False),
                              (1, 1, 1, 0.90) if light else themed((0.80, 0.80, 1.0, 0.24)))
        _light, surface, layers, shadow, edge = Trench.painted
        cr.set_source_rgb(*surface)
        cr.paint()
        for i, color in enumerate(layers):
            cr.save()
            self.outline(cr, i, w, h)
            cr.set_source_rgb(*color)
            cr.fill_preserve()
            cr.clip()
            cr.translate(-3, 3)
            for width, alpha in ((26, 0.07), (17, 0.09), (9, 0.13)):
                self.outline(cr, i, w, h)
                cr.set_source_rgba(*shadow, alpha * (0.75 if light else 1))
                cr.set_line_width(width)
                cr.stroke()
            cr.restore()
            self.outline(cr, i, w, h)
            cr.set_source_rgba(*edge)
            cr.set_line_width(1)
            cr.stroke()
        return False


ICONS = {
    "themes": [("r", 3.5, 3.5, 7.4, 7.4, 2), ("r", 13.1, 3.5, 7.4, 7.4, 2), ("r", 3.5, 13.1, 7.4, 7.4, 2), ("c", 16.8, 16.8, 3.7)],
    "layout": [("r", 3, 4, 18, 16, 2.5), ("l", 3, 15, 21, 15), ("d", 7, 17.6, 1), ("d", 10.5, 17.6, 1)],
    "colors": [("c", 12, 12, 9), ("d", 7.6, 11.4, 1.4), ("d", 11, 7.4, 1.4), ("d", 15.8, 8.9, 1.4),
               ("c", 14.6, 15.4, 2.1)],
    "wall": [("r", 3, 4, 18, 16, 2.5), ("c", 8.4, 9.2, 1.7), ("l", 3.6, 18, 9.6, 13, 13, 16, 16.4, 12.8, 20.6, 16.8)],
    "fx": [("l", 10, 3.5, 11.9, 9.1, 17.5, 11, 11.9, 12.9, 10, 18.5, 8.1, 12.9, 2.5, 11, 8.1, 9.1, 10, 3.5, 11.9, 9.1),
           ("l", 18.6, 15.4, 18.6, 20.6), ("l", 16, 18, 21.2, 18)],
    "login": [("r", 5, 11, 14, 9.5, 2.5), ("a", 12, 8, 4, 180, 360), ("l", 8, 8, 8, 11), ("l", 16, 8, 16, 11),
              ("d", 12, 15.7, 1.4)],
    "boot": [("a", 12, 13, 8, -52, 232), ("l", 12, 3.5, 12, 11.5)],
    "games": [("r", 2.5, 6.5, 19, 11.5, 5.5), ("l", 8, 9.9, 8, 14.6), ("l", 5.65, 12.25, 10.35, 12.25),
              ("d", 14.8, 13.8, 1.2), ("d", 17.4, 10.8, 1.2)],
    "settings": [("l", 3.5, 7, 12, 7), ("c", 14.4, 7, 2.4), ("l", 16.8, 7, 20.5, 7),
                 ("l", 3.5, 17, 7.2, 17), ("c", 9.6, 17, 2.4), ("l", 12, 17, 20.5, 17)],
    "computer": [("r", 3, 4, 18, 12.5, 2.5), ("l", 12, 16.5, 12, 20), ("l", 8, 20, 16, 20)],
    "drivers": [("r", 2.5, 5.5, 19, 10.5, 2.5), ("c", 14.8, 10.75, 2.8), ("l", 6.5, 8.6, 6.5, 12.9),
                ("l", 6.5, 16, 6.5, 19.5), ("l", 10.5, 16, 10.5, 19.5)],
    "kernel": [("r", 6, 6, 12, 12, 2.5), ("r", 10, 10, 4, 4, 0.8),
               ("l", 9.5, 2.8, 9.5, 6), ("l", 14.5, 2.8, 14.5, 6), ("l", 9.5, 18, 9.5, 21.2), ("l", 14.5, 18, 14.5, 21.2),
               ("l", 2.8, 9.5, 6, 9.5), ("l", 2.8, 14.5, 6, 14.5), ("l", 18, 9.5, 21.2, 9.5), ("l", 18, 14.5, 21.2, 14.5)],
    "clean": [("l", 4, 7, 20, 7), ("l", 9, 7, 9, 4, 15, 4, 15, 7), ("l", 6, 7, 7, 20, 17, 20, 18, 7),
              ("l", 10.3, 11, 10.3, 16), ("l", 13.7, 11, 13.7, 16)],
    "phone": [("r", 6.5, 2.5, 11, 19, 2.8), ("l", 10.6, 18, 13.4, 18)],
    "inbox": [("l", 12, 3.5, 12, 13.5), ("l", 7.8, 9.6, 12, 13.8, 16.2, 9.6), ("l", 4, 14.5, 4, 20, 20, 20, 20, 14.5)],
    "points": [("a", 12, 12, 8.5, -160, 140), ("l", 4, 4.4, 4, 9.1, 8.7, 9.1), ("l", 12, 7.6, 12, 12, 15.4, 14)],
}


class LineIcon(Gtk.DrawingArea):

    def __init__(self, name, text, size=18):
        super().__init__()
        self.shapes = ICONS[name]
        self.text = text
        self.size = size
        self.set_size_request(size, size)
        self.set_valign(Gtk.Align.CENTER)
        self.connect("draw", self.on_draw)
        text.connect("style-updated", lambda *_: self.queue_draw())

    def on_draw(self, widget, cr):
        import cairo
        ctx = self.text.get_style_context()
        color = ctx.get_color(ctx.get_state())
        cr.set_source_rgba(color.red, color.green, color.blue, color.alpha)
        cr.scale(self.size / 24, self.size / 24)
        cr.set_line_width(1.9)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for kind, *v in self.shapes:
            cr.new_path()
            if kind == "l":
                for x, y in zip(v[::2], v[1::2]):
                    cr.line_to(x, y)
            elif kind == "r":
                x, y, w, h, r = v
                for n, (cx, cy) in enumerate(((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))):
                    cr.arc(cx, cy, r, (n - 1) * math.pi / 2, n * math.pi / 2)
                cr.close_path()
            elif kind == "a":
                cr.arc(v[0], v[1], v[2], math.radians(v[3]), math.radians(v[4]))
            else:
                cr.arc(v[0], v[1], v[2], 0, math.tau)
            if kind == "d":
                cr.fill()
            else:
                cr.stroke()
        return False


def save_lang(code):
    try:
        os.makedirs(os.path.dirname(LANG_FILE), exist_ok=True)
        with open(LANG_FILE, "w") as f:
            f.write(code + "\n")
    except OSError:
        pass


def lang_combo():
    combo = Gtk.ComboBoxText()
    for code, name in LANG_NAMES.items():
        combo.append(code, name)
    combo.set_active_id(system_lang())
    combo.set_valign(Gtk.Align.START)

    def changed(c):
        code = c.get_active_id()
        if code and code != system_lang():
            save_lang(code)
            os.execv(sys.executable, [sys.executable] + sys.argv)
    combo.connect("changed", changed)
    return combo


def hero(title, subtitle, icon_name, height=136, extra=None):
    overlay = Gtk.Overlay()
    back = Trench()
    back.set_size_request(-1, height)
    overlay.add(back)
    row = Gtk.Box(spacing=16)
    row.set_margin_start(32)
    row.set_margin_end(24)
    row.set_margin_top(14)
    row.set_margin_bottom(20)
    icon = Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.DIALOG)
    icon.set_pixel_size(84)
    row.pack_start(icon, False, False, 0)
    texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
    texts.set_valign(Gtk.Align.CENTER)
    t = Gtk.Label(label=title, xalign=0)
    t.get_style_context().add_class("hero-title")
    s = Gtk.Label(label=subtitle, xalign=0)
    s.get_style_context().add_class("hero-sub")
    texts.pack_start(t, False, False, 0)
    texts.pack_start(s, False, False, 0)
    row.pack_start(texts, True, True, 0)
    if extra:
        row.pack_end(extra, False, False, 0)
    overlay.add_overlay(row)
    return overlay


def label(text, cls=None, wrap=False, xalign=0.0, selectable=False):
    lab = Gtk.Label(label=text, xalign=xalign)
    if wrap:
        lab.set_line_wrap(True)
        lab.set_max_width_chars(70)
    if selectable:
        lab.set_selectable(True)
    if cls:
        for c in cls.split():
            lab.get_style_context().add_class(c)
    return lab


def button(text, cls="ghost", callback=None, *args):
    btn = Gtk.Button(label=text)
    btn.get_style_context().add_class(cls)
    if callback:
        btn.connect("clicked", lambda *_: callback(*args))
    return btn


def card(child, margin=0):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    box.get_style_context().add_class("card")
    box.pack_start(child, True, True, 0)
    if margin:
        box.set_margin_bottom(margin)
    return box


def screen_room():
    """Ile miejsca (szerokość, wysokość) ma okno bez belki tytułu, żeby nie dotykało paska.
    Na małym laptopie z powiększeniem 125% to tylko około 1050x500."""
    display = Gdk.Display.get_default()
    sizes = [display.get_monitor(i).get_geometry() for i in range(display.get_n_monitors())] if display else []
    if not sizes:
        return 1240, 684
    return max(640, min(g.width for g in sizes) - 40), max(400, min(g.height for g in sizes) - 136)


class PagedWindow(Gtk.Window):

    def __init__(self, app_id, title, subtitle, icon_name, width=980, height=680):
        GLib.set_prgname(app_id)
        super().__init__()
        load_css()
        self.set_title(title)
        self.set_icon_name(icon_name)
        room = screen_room()
        self.set_default_size(min(width, room[0]), min(height, room[1]))
        self.set_position(Gtk.WindowPosition.CENTER)
        self.get_style_context().add_class("orka")
        self.connect("destroy", Gtk.main_quit)
        watch_look(self.on_look_changed)

        self.overlay = Gtk.Overlay()
        self.add(self.overlay)
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.overlay.add(root)
        self.root_box = root
        self._sheet_loop = None
        self.connect("key-press-event", self._on_key)
        self.connect("destroy", lambda *_: self._sheet_loop.quit() if self._sheet_loop else None)
        root.pack_start(hero(title, subtitle, icon_name, extra=lang_combo() if IS_LIVE else None), False, False, 0)

        self.tabs = Gtk.Box(spacing=8)
        self.tabs.get_style_context().add_class("tabs")
        self.tabs.set_margin_top(16)
        self.tabs.set_margin_start(28)
        self.tabs.set_margin_end(28)
        root.pack_start(self.tabs, False, False, 0)

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(220)
        self.stack.set_margin_top(10)
        root.pack_start(self.stack, True, True, 0)
        self._pages = {}
        self._switching = False

    def on_look_changed(self):
        set_theme(orkatheme.current())
        set_light(not is_dark_mode())
        self.queue_draw()

    def add_page(self, name, title, icon_name, widget, subtitle=None):
        tab = Gtk.ToggleButton()
        tab.get_style_context().add_class("tab")
        box = Gtk.Box(spacing=8)
        text = Gtk.Label(label=title)
        if screen_room()[0] >= 980:
            box.pack_start(LineIcon(icon_name, text), False, False, 0)
        box.pack_start(text, False, False, 0)
        tab.add(box)
        tab.connect("toggled", self._on_tab, name)
        self.tabs.pack_start(tab, False, False, 0)

        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        page.set_margin_top(18)
        page.set_margin_bottom(24)
        page.set_margin_start(28)
        page.set_margin_end(28)
        if subtitle:
            page.pack_start(label(subtitle, "page-sub", wrap=True), False, False, 0)
        page.pack_start(widget, True, True, 0)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(page)
        self.stack.add_named(scroll, name)
        self._pages[name] = tab
        if len(self._pages) == 1:
            tab.set_active(True)

    def show_page(self, name):
        if name in self._pages:
            self._pages[name].set_active(True)

    def _on_tab(self, tab, name):
        if self._switching:
            return
        self._switching = True
        if tab.get_active():
            for other_name, other in self._pages.items():
                if other_name != name:
                    other.set_active(False)
            self.stack.set_visible_child_name(name)
        else:
            tab.set_active(True)
        self._switching = False


    def sheet(self, title, text=None, buttons=(), entry_hint=None, kind="info", details=None, entry_text=None):
        scrim = Gtk.EventBox()
        scrim.get_style_context().add_class("scrim")
        card_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        card_box.get_style_context().add_class("sheet")
        card_box.get_style_context().add_class("sheet-" + kind)
        card_box.set_halign(Gtk.Align.CENTER)
        card_box.set_valign(Gtk.Align.CENTER)
        card_box.set_size_request(440, -1)
        scrim.add(card_box)

        head = Gtk.Box(spacing=12)
        icon = {"info": "dialog-information", "question": "dialog-question",
                "error": "dialog-error", "ok": "emblem-success"}.get(kind, "dialog-information")
        img = Gtk.Image.new_from_icon_name(first_icon([icon + "-symbolic", icon]), Gtk.IconSize.DND)
        img.set_valign(Gtk.Align.START)
        img.get_style_context().add_class("sheet-icon")
        head.pack_start(img, False, False, 0)
        lab = label(title, "sheet-title", wrap=True)
        lab.set_max_width_chars(40)
        head.pack_start(lab, True, True, 0)
        card_box.pack_start(head, False, False, 0)
        if text:
            t = label(text, "sheet-text", wrap=True)
            t.set_max_width_chars(52)
            card_box.pack_start(t, False, False, 0)
        if details:
            exp = Gtk.Expander(label="...")
            exp.get_style_context().add_class("sheet-details")
            d = label(details, "mono", wrap=True, selectable=True)
            d.set_max_width_chars(60)
            exp.add(d)
            card_box.pack_start(exp, False, False, 0)
        entry = None
        if entry_hint is not None:
            entry = Gtk.Entry()
            entry.set_placeholder_text(entry_hint)
            if entry_text:
                entry.set_text(entry_text)
            entry.set_activates_default(True)
            card_box.pack_start(entry, False, False, 4)

        result = {"value": None}
        row = Gtk.Box(spacing=8)
        row.set_halign(Gtk.Align.END)
        row.set_margin_top(6)
        last = None
        for text_, cls, value in buttons:
            b = button(text_, cls, lambda v=value: self._close_sheet(result, v))
            row.pack_start(b, False, False, 0)
            last = b
        card_box.pack_start(row, False, False, 0)
        if entry is not None and last is not None:
            entry.connect("activate", lambda *_: last.clicked())

        self.overlay.add_overlay(scrim)
        scrim.show_all()
        (entry or last or scrim).grab_focus()
        self._sheet_result = result
        self._sheet_cancel = buttons[0][2] if buttons else None
        self._sheet_loop = GLib.MainLoop()
        self._sheet_loop.run()
        self._sheet_loop = None
        text_value = entry.get_text() if entry is not None else None
        if scrim.get_parent() is not None:
            self.overlay.remove(scrim)
        scrim.destroy()
        return result["value"], text_value

    def _close_sheet(self, result, value):
        result["value"] = value
        if self._sheet_loop is not None:
            self._sheet_loop.quit()

    def _on_key(self, widget, event):
        if self._sheet_loop is not None and event.keyval == Gdk.KEY_Escape:
            self._close_sheet(self._sheet_result, self._sheet_cancel)
            return True
        return False

    def message(self, text, secondary=None, kind=Gtk.MessageType.INFO, details=None):
        k = "error" if kind == Gtk.MessageType.ERROR else "info"
        self.sheet(text, secondary, [("OK", "primary", True)], kind=k, details=details)

    def confirm(self, text, secondary, yes, no, danger=False):
        value, _ = self.sheet(text, secondary, [(no, "ghost", False), (yes, "danger" if danger else "primary", True)],
                              kind="question")
        return bool(value)

    def ask_text(self, title, hint, ok, cancel, text=None):
        value, text = self.sheet(title, None, [(cancel, "ghost", False), (ok, "primary", True)], entry_hint=hint,
                                 kind="question", entry_text=text)
        return text if value else None


def first_icon(names):
    theme = Gtk.IconTheme.get_default()
    for name in names:
        if theme.has_icon(name):
            return name
    return names[-1]


def _sharp(img, draw):
    def again(*_):
        draw(img, img.get_scale_factor())
    again()
    img.connect("notify::scale-factor", again)
    return again


def icon_image(names, size):
    """Ikona z motywu, przy każdym powiększeniu ta sama. GTK przy skali 2 bierze z Breeze
    pliki 16@3x, czyli szare kreski zamiast kolorowej ikony."""
    theme = Gtk.IconTheme.get_default()

    def draw(img, scale):
        name = first_icon(names)
        info = theme.lookup_icon(name, size, 0) if scale > 1 else None
        path = info.get_filename() if info else None
        if path and path.endswith(".svg"):
            try:
                pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size * scale, size * scale, True)
                img.set_from_surface(Gdk.cairo_surface_create_from_pixbuf(pix, scale, None))
                return
            except GLib.Error:
                pass
        img.set_from_icon_name(name, Gtk.IconSize.DND)
        img.set_pixel_size(size)

    img = Gtk.Image()
    img.refresh = again = _sharp(img, draw)
    handler = theme.connect("changed", again)
    img.connect("destroy", lambda *_: theme.disconnect(handler))
    return img


def file_image(path, width, height, keep=True):
    def draw(img, scale):
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, width * scale, height * scale, keep)
        img.set_from_surface(Gdk.cairo_surface_create_from_pixbuf(pix, scale, None))

    img = Gtk.Image()
    _sharp(img, draw)
    return img


_in_terminal = set()


def run_in_terminal(parent, args, texts, on_exit=None):
    """Długie operacje idą w terminalu kitty – widać postęp i ewentualny błąd.
    Po sukcesie okno zamyka się samo, po błędzie czeka na Enter.
    on_exit: wywoływane (w wątku GTK), gdy terminal się zamknie."""
    command = shlex.join(args) if isinstance(args, (list, tuple)) else args
    if command in _in_terminal:
        return True
    done = shlex.quote(texts["term_done"])
    failed = shlex.quote(texts["term_failed"])
    script = f"if {command}; then echo; echo {done}; sleep 3; else echo; echo {failed}; read -r _; fi"
    for term in (["kitty", "--title", "OrkaLinux", "sh", "-c", script],
                 ["konsole", "-e", "sh", "-c", script]):
        if shutil.which(term[0]):
            proc = subprocess.Popen(term)
            _in_terminal.add(command)

            def wait():
                proc.wait()
                _in_terminal.discard(command)
                if on_exit is not None:
                    GLib.idle_add(on_exit)

            threading.Thread(target=wait, daemon=True).start()
            return True
    if parent is not None:
        parent.message(texts["no_terminal"], kind=Gtk.MessageType.ERROR)
    return False


APT = "apt-get -o DPkg::Lock::Timeout=300"
APT_UPDATE = "/usr/sbin/orkalinux-apt-update"


def output(args, timeout=20):
    try:
        return subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout,
                              env=dict(os.environ, LC_ALL="C.UTF-8", LANGUAGE="")).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def package_installed(name):
    out = output(["dpkg-query", "-W", "-f=${Status}", name], 10)
    return out.strip().endswith("installed") and "not-installed" not in out


def is_dark_mode():
    for path in (os.path.expanduser("~/.config/kdeglobals"), "/etc/xdg/kdeglobals"):
        try:
            with open(path, encoding="utf-8") as f:
                group = None
                for line in f:
                    line = line.strip()
                    if line.startswith("["):
                        group = line
                    elif group == "[Colors:Window]" and line.startswith("BackgroundNormal="):
                        r, g, b = (int(v) for v in line.split("=", 1)[1].split(",")[:3])
                        return 0.2126 * r + 0.7152 * g + 0.0722 * b < 128
        except (OSError, ValueError):
            continue
    return True


def set_gtk_dark(dark):
    for version in ("gtk-3.0", "gtk-4.0"):
        path = os.path.expanduser(f"~/.config/{version}/settings.ini")
        config = configparser.ConfigParser(interpolation=None)
        config.optionxform = str
        try:
            config.read(path, encoding="utf-8")
        except configparser.Error:
            continue
        if not config.has_section("Settings"):
            config.add_section("Settings")
        config["Settings"]["gtk-theme-name"] = "Breeze-Dark" if dark else "Breeze"
        config["Settings"]["gtk-application-prefer-dark-theme"] = "true" if dark else "false"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            config.write(f, space_around_delimiters=False)


LOOK_DARK = orkatheme.look("trench", True)
LOOK_LIGHT = orkatheme.look("trench", False)

SPLASH_DEFAULT = LOOK_DARK
SPLASH_SURFACING = "org.orkalinux.surfacing"


def current_splash():
    name = kread("ksplashrc", ["KSplash"], "Theme", SPLASH_DEFAULT)
    return SPLASH_DEFAULT if name == LOOK_LIGHT else name


def set_splash(name):
    return kwrite("ksplashrc", ["KSplash"], "Theme", name)


_look_busy = False
_look_monitors = []


def watch_look(changed):
    """Woła changed(), gdy ktoś zmieni kolory gdzie indziej, np. w Wyglądzie albo w Ustawieniach.
    Plasma zapisuje je w kilku krokach, więc czekam, aż skończy."""
    timer = [0]

    def fire():
        timer[0] = 0
        if _look_busy:
            soon()
        else:
            changed()
        return GLib.SOURCE_REMOVE

    def soon(*_args):
        if timer[0]:
            GLib.source_remove(timer[0])
        timer[0] = GLib.timeout_add(700, fire)
    for name in ("kdeglobals", "kdedefaults/kdeglobals"):
        try:
            monitor = Gio.File.new_for_path(os.path.expanduser("~/.config/" + name)).monitor_file(Gio.FileMonitorFlags.WATCH_MOVES, None)
        except GLib.Error:
            continue
        monitor.connect("changed", soon)
        _look_monitors.append(monitor)


PLAIN_WINDOWS = os.path.expanduser("~/.config/orkalinux/plain-windows")


def theme_windows():
    return not os.path.exists(PLAIN_WINDOWS)


def set_frames(name):
    if not theme_windows():
        name = "trench"
    library, theme, _buttons = orkatheme.FRAMES[name]
    kwrite("kwinrc", ["org.kde.kdecoration2"], "library", library)
    kwrite("kwinrc", ["org.kde.kdecoration2"], "theme", theme)
    set_window_buttons(name)


def set_theme_windows(on, name=None):
    if on:
        try:
            os.remove(PLAIN_WINDOWS)
        except OSError:
            pass
    else:
        os.makedirs(os.path.dirname(PLAIN_WINDOWS), exist_ok=True)
        with open(PLAIN_WINDOWS, "w", encoding="utf-8"):
            pass
    if name:
        set_frames(name)
        kwin_reconfigure()


def set_window_buttons(name):
    group = ["org.kde.kdecoration2"]
    keys = ("ButtonsOnLeft", "ButtonsOnRight")
    saved = os.path.expanduser("~/.config/orkalinux/window-buttons")
    wanted = orkatheme.FRAMES[name][2]
    if wanted:
        if not os.path.exists(saved):
            os.makedirs(os.path.dirname(saved), exist_ok=True)
            with open(saved, "w", encoding="utf-8") as f:
                f.write("\n".join(kread("kwinrc", group, key) for key in keys) + "\n")
        for key, value in zip(keys, wanted):
            kwrite("kwinrc", group, key, value)
    elif os.path.exists(saved):
        with open(saved, encoding="utf-8") as f:
            old = f.read().split("\n")
        for key, value in zip(keys, old):
            if value:
                kwrite("kwinrc", group, key, value)
            else:
                kdelete("kwinrc", group, key)
        os.remove(saved)


def apply_look(name, dark, then=None, own_accent=False):
    """Motyw i tryb ciemny albo jasny dla całego systemu. Bez --resetLayout: panel i ikony zostają.
    then() idzie na koniec, już po zmianie motywu (np. własny kolor akcentu).
    own_accent wraca do koloru motywu, jak ktoś wcześniej wybrał inny."""
    global _look_busy
    if not shutil.which("plasma-apply-lookandfeel"):
        return False
    changed = name != (orkatheme.current() or "")
    splash = current_splash()
    _look_busy = True

    def work():
        global _look_busy
        try:
            if changed or own_accent:
                kwrite("kdeglobals", ["General"], "accentColorFromWallpaper", False)
                kdelete("kdeglobals", ["General"], "AccentColor")
                kdelete("kdeglobals", ["General"], "LastUsedCustomAccentColor")
            kwrite("kdeglobals", ["KDE"], "DefaultDarkLookAndFeel", orkatheme.look(name, True))
            kwrite("kdeglobals", ["KDE"], "DefaultLightLookAndFeel", orkatheme.look(name, False))
            output(["plasma-apply-lookandfeel", "-a", orkatheme.look(name, dark)], 60)
            set_splash(splash)
            if changed or not theme_windows():
                set_frames(name)
            kwin_reconfigure()
            if then:
                then()
        finally:
            _look_busy = False
    threading.Thread(target=work).start()
    set_gtk_dark(dark)
    set_theme(name)
    if _css_loaded:
        set_light(not dark)
    return True


def apply_dark_mode(dark):
    return apply_look(orkatheme.current() or "trench", dark)


def kread(file, groups, key, default=""):
    out = output(["kreadconfig6", "--file", file] + sum((["--group", g] for g in groups), [])
                 + ["--key", key, "--default", str(default)], 10)
    return out.strip() if out else str(default)


def kwrite(file, groups, key, value):
    args = ["kwriteconfig6", "--notify", "--file", file] + sum((["--group", g] for g in groups), [])
    if isinstance(value, bool):
        args += ["--type", "bool"]
        value = "true" if value else "false"
    try:
        subprocess.run(args + ["--key", key, str(value)], timeout=10)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def palette_changed():
    """Mówi programom KDE jeszcze raz, że kolory się zmieniły. Pasek zadań po samej zmianie
    akcentu zostawał przy poprzednim kolorze."""
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        bus.emit_signal(None, "/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange",
                        GLib.Variant("(ii)", (0, 0)))
        bus.flush_sync(None)
    except GLib.Error:
        pass
    return False


def kdelete(file, groups, key):
    try:
        subprocess.run(["kwriteconfig6", "--notify", "--file", file] + sum((["--group", g] for g in groups), [])
                       + ["--key", key, "--delete", ""], timeout=10)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def dbus_call(bus_name, path, interface, method, params=None, timeout=30000):
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        return bus.call_sync(bus_name, path, interface, method, params, None,
                             Gio.DBusCallFlags.NONE, timeout, None)
    except GLib.Error:
        return None


def plasma_script(js):
    return dbus_call("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell",
                     "evaluateScript", GLib.Variant("(s)", (js,))) is not None


def plasma_read(js):
    out = dbus_call("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell",
                    "evaluateScript", GLib.Variant("(s)", (js,)))
    try:
        return out.unpack()[0]
    except (AttributeError, IndexError, TypeError):
        return None


def kwin_reconfigure():
    return dbus_call("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure") is not None


def kwin_effect(name, on):
    method = "loadEffect" if on else "unloadEffect"
    return dbus_call("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", method,
                     GLib.Variant("(s)", (name,))) is not None


def human_size(num):
    lang = system_lang()
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024 or unit == "TB":
            break
        num /= 1024
    text = f"{num:.0f}" if unit in ("B", "KB") else f"{num:.1f}"
    if lang != "en":
        text = text.replace(".", ",")
    if lang == "fr":
        unit = unit[:-1] + "o"
    return f"{text} {unit}"


def dir_size(path):
    total = 0
    for root, dirs, files in os.walk(path, onerror=lambda e: None):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def run():
    Gtk.main()
