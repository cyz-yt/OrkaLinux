#!/usr/bin/python3
"""Kreator pierwszego uruchomienia.

  --look   po zwykłej instalacji: konto już jest, więc tylko wygląd
  (nic)    po resecie z Recovery: język, klawiatura, konto i na końcu wygląd

Odpala go orkalinux-first-run jako root na samym serwerze X, przed ekranem
logowania. Pyta o wszystko po kolei, a na końcu oddaje odpowiedzi do
"orkalinux-first-run --apply", które zakłada konto i ustawia system.
Kod wyjścia 0 = gotowe. Każdy inny = po resecie jest jeszcze wersja tekstowa,
a po instalacji zostaje domyślny wygląd.
"""
import datetime
import glob
import grp
import json
import os
import pwd
import re
import subprocess
import sys
import threading
import time
import unicodedata
import zoneinfo

DEMO = "--demo" in sys.argv
LOOK_ONLY = "--look" in sys.argv


def screen_scale():
    try:
        out = subprocess.run(["xrandr", "--current"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return 1
    m = re.search(r" connected (?:primary )?(\d+)x(\d+)\+\S+ .*?(\d+)mm x (\d+)mm", out)
    if not m:
        return 1
    w, h, mm, _ = (int(v) for v in m.groups())
    dpi = w / (mm / 25.4) if mm else 96
    return 2 if h >= 1300 and w >= 2000 and (dpi > 150 or h >= 2100) else 1


if "GDK_SCALE" not in os.environ:
    os.environ["GDK_SCALE"] = str(screen_scale())

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, "/usr/share/orkalinux/lib", os.path.join(HERE, "../orkalinux/lib")]
import orka
from texts import LANGS, TEXTS

LOG = "/var/log/orka-first-run.log"
APPLY = ["/usr/sbin/orkalinux-first-run", "--apply"]
PICTURES = os.path.join(HERE, "pictures")

SCREENS = [("orkalinux-tide", "tide"), ("orkalinux-trench", "trench"), ("orkalinux-glass", "glass"),
           ("orkalinux-side", "side"), ("orkalinux-wave", "wave"), ("orkalinux-terminal", "terminal")]
BOOTS = [("orkalinux-fill", "fill"), ("orkalinux-surfacing", "surfacing"), ("text", "text")]

LAYOUTS = [("us", "English (US)"), ("gb", "English (UK)"), ("pl", "Polski"), ("de", "Deutsch"), ("ch", "Schweiz / Suisse"),
           ("fr", "Français"), ("be", "Belgique / België"), ("es", "Español"), ("latam", "Español (Latinoamérica)"),
           ("it", "Italiano"), ("br", "Português (Brasil)"), ("pt", "Português (Portugal)"), ("ua", "Українська"),
           ("cz", "Čeština")]
LAYOUT_OF = {"en": "us", "pt": "br", "uk": "ua"}
ZONE_OF = {"en": "America/New_York", "pl": "Europe/Warsaw", "de": "Europe/Berlin", "fr": "Europe/Paris",
           "es": "Europe/Madrid", "it": "Europe/Rome", "pt": "America/Sao_Paulo", "uk": "Europe/Kyiv"}
NOT_LATIN = set("ua ru by bg mk rs gr am ge il ir iq ara sy ma eg dz pk af in bd np lk th la kh mm mn kz kg tj et mv bt".split())

CSS = """
.start-card { background-color: rgba(10, 14, 46, 0.97); border: 1px solid rgba(140, 155, 255, 0.28); border-radius: 22px;
              box-shadow: 0 22px 60px rgba(0, 0, 0, 0.55); }
.start-title { color: #ffffff; font-size: 25px; font-weight: 800; }
.start-foot { border-top: 1px solid rgba(255, 255, 255, 0.08); padding: 14px 28px; }
.field { color: #aab4ff; font-weight: bold; font-size: 12px; }
.bad { color: #ff8098; font-size: 12px; }
entry { padding: 9px 12px; border-radius: 10px; }
entry:focus { border-color: #8a93ff; box-shadow: none; }
treeview.view { background-color: transparent; color: #d7dcff; }
treeview.view:hover { background-color: rgba(90, 110, 255, 0.16); }
treeview.view:selected { background-color: #4f58f0; color: #ffffff; }
.picker { background-color: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.10); border-radius: 12px; padding: 4px; }
button.lang label { font-size: 15px; font-weight: bold; }
button.choice { padding: 9px 9px 7px 9px; }
progressbar trough { background-image: none; border: none; background-color: rgba(255, 255, 255, 0.10); border-radius: 6px; min-height: 10px; }
progressbar progress { background-image: linear-gradient(90deg, #2b3bff, #8a5bff); border: none; border-radius: 6px; min-height: 10px; }
"""
LIGHT = """
.start-card { background-color: rgba(250, 251, 255, 0.98); border-color: rgba(79, 88, 240, 0.25); box-shadow: 0 22px 60px rgba(20, 25, 90, 0.25); }
.start-title { color: #161a36; }
.start-foot { border-top-color: rgba(20, 30, 90, 0.10); }
.field { color: #3b46d6; }
.bad { color: #d0324f; }
entry image { color: #4a5080; }
treeview.view { color: #252a4a; }
treeview.view:hover { background-color: rgba(90, 110, 255, 0.10); }
treeview.view:selected { background-color: #4f58f0; color: #ffffff; }
.picker { background-color: #ffffff; border-color: rgba(30, 40, 120, 0.16); }
progressbar trough { background-color: rgba(20, 30, 90, 0.10); }
"""


def ascii_only(text):
    text = text.lower().translate(str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ß": "ss", "æ": "ae", "œ": "oe"}))
    cyr = dict(zip("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя",
                   "a b v h g d e ie zh z y i i i k l m n o p r s t u f kh ts ch sh shch  iu ia".split(" ")))
    text = "".join(cyr.get(c, c) for c in text)
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def make_login(name):
    words = ascii_only(name).split()
    return re.sub(r"^[^a-z]+|[^a-z0-9_-]", "", words[0])[:31] if words else ""


def taken(login):
    try:
        with open("/var/lib/orkalinux/first-run-user", encoding="utf-8") as f:
            if f.read().strip() == login:
                return False
    except OSError:
        pass
    for find in (pwd.getpwnam, grp.getgrnam):
        try:
            find(login)
            return True
        except KeyError:
            pass
    return False


def all_layouts():
    found, section = list(LAYOUTS), None
    known = {code for code, _ in LAYOUTS}
    more = []
    try:
        with open("/usr/share/X11/xkb/rules/base.lst", encoding="utf-8") as f:
            for line in f:
                if line.startswith("!"):
                    section = line[1:].strip()
                    continue
                part = line.split(None, 1)
                if len(part) < 2:
                    continue
                if section == "layout" and part[0] not in known and part[0] != "custom":
                    more.append((part[0], part[1].strip()))
                elif section == "variant" and ":" in part[1]:
                    layout, name = part[1].split(":", 1)
                    more.append((layout.strip() + ":" + part[0], name.strip()))
    except OSError:
        pass
    return found + sorted(more, key=lambda p: p[1])


def all_zones():
    try:
        with open("/usr/share/zoneinfo/zone.tab", encoding="utf-8") as f:
            zones = sorted(line.split("\t")[2].strip() for line in f if line.strip() and not line.startswith("#"))
        if zones:
            return zones + ["UTC"]
    except (OSError, IndexError):
        pass
    keep = ("Africa/", "America/", "Antarctica/", "Arctic/", "Asia/", "Atlantic/", "Australia/", "Europe/", "Indian/", "Pacific/")
    return sorted(z for z in zoneinfo.available_timezones() if z.startswith(keep)) + ["UTC"]


def current_zone():
    path = os.path.realpath("/etc/localtime")
    return path.split("/zoneinfo/", 1)[1] if "/zoneinfo/" in path else ""


def luks_disk():
    if DEMO:
        return "/dev/demo" if "--disk" in sys.argv else ""
    source = orka.output(["findmnt", "-no", "SOURCE", "/"]) or ""
    out = orka.output(["lsblk", "-J", "-spo", "NAME,FSTYPE", source.split("[")[0].strip()]) or ""
    try:
        todo = json.loads(out).get("blockdevices", [])
    except ValueError:
        return ""
    while todo:
        dev = todo.pop(0)
        if dev.get("fstype") == "crypto_LUKS":
            return dev["name"]
        todo += dev.get("children", [])
    return ""


def autologin():
    for path in ["/etc/sddm.conf"] + glob.glob("/etc/sddm.conf.d/*.conf"):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                if re.search(r"(?m)^User=\S", f.read()):
                    return True
        except OSError:
            pass
    return False


def owner():
    if DEMO:
        return "ania", "Ania Kowalska"
    for p in sorted(pwd.getpwall(), key=lambda p: p.pw_uid):
        if 1000 <= p.pw_uid < 60000:
            return p.pw_name, p.pw_gecos.split(",")[0]
    return "", ""


def split_nmcli(line):
    return [re.sub(r"\\(.)", r"\1", p) for p in re.split(r"(?<!\\):", line)]


class Background(orka.Trench):

    SIZE = (0.80, 0.68, 0.57, 0.47, 0.38, 0.29, 0.20)

    def __init__(self):
        super().__init__()
        self.cost = 0.0

    def on_tick(self, widget, clock):
        now = clock.get_frame_time() / 1_000_000
        if self.cost < 0.12 and now - self.t >= max(0.04, self.cost * 4):
            self.t = now
            self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def outline(self, cr, i, w, h):
        import math
        t = self.t * 0.16
        for step in range(121):
            a = step * math.tau / 120
            r = (1 + 0.060 * math.sin(3 * a + i * 0.55 + t) + 0.040 * math.sin(5 * a - i * 0.8 - t * 1.3)
                 + 0.018 * math.sin(8 * a + i * 1.4 + t * 0.8))
            x, y = w * 0.5 + self.SIZE[i] * w * r * math.cos(a), h * 0.5 + self.SIZE[i] * w * 0.72 * r * math.sin(a)
            (cr.line_to if step else cr.move_to)(x, y)
        cr.close_path()

    def on_draw(self, widget, cr):
        start = time.monotonic()
        super().on_draw(widget, cr)
        cost = time.monotonic() - start
        self.cost = cost if not self.cost else self.cost * 0.8 + cost * 0.2
        return False


class Steps(Gtk.DrawingArea):

    def __init__(self):
        super().__init__()
        self.count, self.now = 1, 0
        self.set_size_request(-1, 8)
        self.connect("draw", self.on_draw)

    def show_step(self, now, count):
        self.now, self.count = now, count
        self.queue_draw()

    def on_draw(self, widget, cr):
        x = 0
        for i in range(self.count):
            wide = 26 if i == self.now else 8
            if i <= self.now:
                cr.set_source_rgb(0.42, 0.47, 1.0)
            else:
                cr.set_source_rgba(*((0.1, 0.12, 0.4, 0.18) if orka.Trench.light else (1, 1, 1, 0.18)))
            cr.arc(x + 4, 4, 4, 1.5708, 4.7124)
            cr.arc(x + wide - 4, 4, 4, -1.5708, 1.5708)
            cr.fill()
            x += wide + 7
        return False


class StepMark(Gtk.DrawingArea):
    """Znaczek przy kroku: kropka (czeka), kręcące się kółko (trwa), ptaszek (gotowe).
    Rysowany, bo kółko i ikona z motywu GTK ginęły na jasnym tle."""

    def __init__(self):
        super().__init__(valign=Gtk.Align.CENTER)
        self.set_size_request(20, 20)
        self.step = "wait"
        self.began = 0
        self.timer = 0
        self.connect("draw", self.paint)
        self.connect("destroy", lambda *_: self.show_step("wait"))

    def show_step(self, step):
        self.step = step
        if step == "run" and not self.timer:
            self.began = GLib.get_monotonic_time()
            self.timer = GLib.timeout_add(30, self.turn)
        self.queue_draw()

    def turn(self):
        if self.step != "run":
            self.timer = 0
            return False
        self.queue_draw()
        return True

    def paint(self, _widget, cr):
        light = orka.Trench.light
        cr.translate(self.get_allocated_width() / 2, self.get_allocated_height() / 2)
        cr.set_line_width(2.4)
        cr.set_line_cap(1)
        cr.set_line_join(1)
        if self.step == "ok":
            cr.set_source_rgb(*((0.075, 0.54, 0.35) if light else (0.24, 0.86, 0.59)))
            cr.move_to(-5.5, 0.5)
            cr.line_to(-1.5, 4.5)
            cr.line_to(6, -4.5)
            cr.stroke()
        elif self.step == "run":
            cr.set_source_rgba(*((0.31, 0.345, 0.94, 0.20) if light else (1, 1, 1, 0.16)))
            cr.arc(0, 0, 7.5, 0, 6.2832)
            cr.stroke()
            at = (GLib.get_monotonic_time() - self.began) / 1e6 * 6.2832 / 0.9
            cr.set_source_rgb(*((0.31, 0.345, 0.94) if light else (0.60, 0.65, 1)))
            cr.arc(0, 0, 7.5, at, at + 1.7)
            cr.stroke()
        else:
            cr.set_source_rgba(*((0.09, 0.10, 0.21, 0.28) if light else (1, 1, 1, 0.28)))
            cr.arc(0, 0, 2.6, 0, 6.2832)
            cr.fill()
        return False


class Picker(Gtk.Box):

    def __init__(self, items, hint, chosen):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.chosen = chosen
        self.quiet = False
        self.search = Gtk.Entry()
        self.search.set_placeholder_text(hint)
        self.search.set_icon_from_icon_name(Gtk.EntryIconPosition.PRIMARY, "edit-find-symbolic")
        self.search.connect("changed", self.on_search)
        self.pack_start(self.search, False, False, 0)
        self.store = Gtk.ListStore(str, str, str)
        for code, name in items:
            self.store.append((code, name, ascii_only(name + " " + code.replace("_", " "))))
        self.filter = self.store.filter_new()
        self.filter.set_visible_func(lambda m, it, _: all(w in m[it][2] for w in self.words))
        self.words = []
        self.view = Gtk.TreeView(model=self.filter, headers_visible=False, enable_search=False)
        cell = Gtk.CellRendererText(ellipsize=Pango.EllipsizeMode.END, ypad=5, xpad=8)
        self.view.append_column(Gtk.TreeViewColumn("", cell, text=1))
        self.view.get_selection().connect("changed", self.on_pick)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(120)
        scroll.add(self.view)
        frame = Gtk.Box()
        frame.get_style_context().add_class("picker")
        frame.pack_start(scroll, True, True, 0)
        self.pack_start(frame, True, True, 0)
        self.value = None

    def on_search(self, entry):
        self.words = ascii_only(entry.get_text().replace("_", " ")).split()
        self.quiet = True
        self.filter.refilter()
        if not self.select(self.value):
            self.view.get_selection().unselect_all()
            self.view.scroll_to_point(0, 0)
        self.quiet = False

    def enter(self):
        if not self.search.is_focus() or not self.words or not len(self.filter):
            return False
        first = self.filter[0][0]
        if any(row[0] == self.value for row in self.filter):
            return False
        self.select(first)
        return True

    def select(self, code):
        for row in self.filter:
            if row[0] == code:
                self.view.set_cursor(row.path)
                GLib.idle_add(self.view.scroll_to_cell, row.path, None, True, 0.3, 0)
                return True
        return False

    def on_pick(self, selection):
        model, it = selection.get_selected()
        if it and not self.quiet and model[it][0] != self.value:
            self.value = model[it][0]
            self.chosen(self.value)


class Start(Gtk.Window):
    def __init__(self):
        super().__init__(title="OrkaLinux")
        orka.load_css(CSS)
        self.light_css = Gtk.CssProvider()
        self.light_css.load_from_data(LIGHT.encode())
        self.get_style_context().add_class("orka")
        self.lang = orka.system_lang() if orka.system_lang() in TEXTS else "en"
        code = (os.environ.get("ORKA_LANG") or "")[:2]
        if code in TEXTS:
            self.lang = code
        self.dark = True
        self.picked = {"screen": SCREENS[0][0], "boot": BOOTS[0][0]}
        self.tiles, self.chosen_tile = {}, None
        self.skipped = False
        self.layout = None
        self.zone = current_zone()
        self.disk = "" if LOOK_ONLY else luks_disk()
        self.disk_checked = None
        self.login_edited = False
        self.net_skipped = False
        self.data = {"name": "", "login": "", "host": "orkalinux", "pass": "", "pass2": "", "auto": False,
                     "disk_old": "", "disk_new": "", "disk_new2": "", "kb": "", "variant": ""}
        if LOOK_ONLY:
            self.data["login"], self.data["name"] = owner()
            self.data["auto"] = not DEMO and autologin()
        self.busy = False
        self.finished = False
        self.layouts = all_layouts()
        self.zones = [(z, z.split("/", 1)[-1].replace("_", " ").replace("/", ", ") + ("  (" + z.split("/")[0] + ")" if "/" in z else ""))
                      for z in all_zones()]
        self.wifi = not LOOK_ONLY and self.wifi_needed()

        area = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        area = area.get_geometry()
        self.picture_height = max(80, min(132, (area.height - 452) // 2))
        self.connect("delete-event", lambda *_: True)
        self.connect("key-press-event", self.on_key)
        overlay = Gtk.Overlay()
        self.add(overlay)
        overlay.add(Background())
        self.card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.card.get_style_context().add_class("start-card")
        self.card.set_halign(Gtk.Align.CENTER)
        self.card.set_valign(Gtk.Align.CENTER)
        self.card.set_size_request(min(area.width - 40, 900), min(area.height - 40, 660))
        overlay.add_overlay(self.card)

        self.steps = Steps()
        self.steps.set_margin_top(24)
        self.steps.set_margin_start(36)
        self.card.pack_start(self.steps, False, False, 0)
        self.stack = Gtk.Stack()
        self.stack.set_transition_duration(260)
        self.card.pack_start(self.stack, True, True, 0)

        self.foot = Gtk.Box(spacing=12)
        self.foot.get_style_context().add_class("start-foot")
        self.back = orka.button("", "ghost", self.go_back)
        self.skip = orka.button("", "ghost", self.go_skip)
        self.next = orka.button("", "primary", self.go_next)
        self.next.set_size_request(130, -1)
        self.problem = orka.label("", "bad", wrap=True)
        self.problem.set_max_width_chars(48)
        self.foot.pack_start(self.back, False, False, 0)
        self.foot.pack_start(self.problem, True, True, 0)
        self.foot.pack_end(self.next, False, False, 0)
        self.foot.pack_end(self.skip, False, False, 0)
        self.card.pack_start(self.foot, False, False, 0)

        self.serial = 0
        self.show_page(self.order()[0])
        if DEMO and "--window" in sys.argv:
            self.set_default_size(1280, 800)
        else:
            self.fullscreen()
        self.show_all()
        self.update_foot()


    @property
    def t(self):
        return TEXTS[self.lang]

    def order(self):
        look = ["look", "screen", "boot"]
        if LOOK_ONLY:
            return ["hi"] + look
        return ["lang", "kb"] + (["net"] if self.wifi else []) + ["acc"] + (["disk"] if self.disk else []) + look

    def show_page(self, name, back=False):
        self.page = name
        self.busy = False
        self.chosen_tile = None
        self.serial += 1
        body = getattr(self, "page_" + name)()
        body.set_margin_top(18)
        body.set_margin_bottom(18)
        body.set_margin_start(36)
        body.set_margin_end(36)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.add(body)
        scroll.show_all()
        old = self.stack.get_children()
        self.stack.add_named(scroll, str(self.serial))
        kind = Gtk.StackTransitionType.SLIDE_RIGHT if back else Gtk.StackTransitionType.SLIDE_LEFT
        self.stack.set_visible_child_full(str(self.serial), kind if old else Gtk.StackTransitionType.NONE)
        GLib.timeout_add(400, lambda: [self.stack.remove(w) for w in old if w.get_parent()] and False)
        self.update_foot()

    def update_foot(self):
        t, order = self.t, self.order()
        self.problem.set_text("")
        inside = self.page in order
        self.steps.show_step(order.index(self.page) if inside else len(order) - 1, len(order))
        self.foot.set_visible(self.page != "work")
        self.back.set_visible(inside and self.page != "hi")
        self.back.set_label(t["off"] if self.page == "lang" else t["back"])
        self.skip.set_visible(self.page in ("net", "disk", "hi"))
        self.skip.set_label(t[{"net": "net_skip", "hi": "hi_skip"}.get(self.page, "disk_skip")])
        self.next.set_label({"done": t["go"], "fail": t["again"]}.get(self.page, t["next"]))
        if self.page == "net":
            self.next.set_visible(self.net_joined())
            self.skip.set_visible(not self.net_joined())
        else:
            self.next.set_visible(True)
        self.set_busy(False)

    def set_busy(self, on):
        self.busy = on
        for w in (self.back, self.skip, self.next):
            w.set_sensitive(not on)

    def on_key(self, widget, event):
        if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            if self.page == "kb" and any(p.enter() for p in self.pickers):
                return True
            focus = self.get_focus()
            if isinstance(focus, Gtk.Button) and (self.chosen_tile is None or focus is not self.chosen_tile):
                return False
            if self.page == "net" and not self.net_joined():
                self.net_join()
            elif self.page != "work":
                self.go_next()
            return True
        return False

    def go_back(self):
        if self.busy:
            return
        if self.page == "lang":
            if not DEMO:
                subprocess.Popen(["systemctl", "poweroff"])
            return
        order = self.order()
        self.show_page(order[order.index(self.page) - 1], back=True)

    def go_skip(self):
        if self.busy:
            return
        if self.page == "hi":
            self.skipped = True
            self.show_page("work")
            self.start_work()
            return
        if self.page == "disk":
            self.disk_checked = None
            for key in ("disk_old", "disk_new", "disk_new2"):
                self.data[key] = ""
        self.advance()

    def go_next(self):
        if self.busy:
            return
        if self.page == "done":
            self.finished = True
            Gtk.main_quit()
        elif self.page == "fail":
            self.show_page("look" if LOOK_ONLY else "acc", back=True)
        else:
            check = getattr(self, "check_" + self.page, None)
            if check is None or check():
                self.advance()

    def advance(self):
        order = self.order()
        at = order.index(self.page)
        if at + 1 < len(order):
            self.show_page(order[at + 1])
        else:
            self.show_page("work")
            self.start_work()

    def tell(self, text, widget=None):
        self.problem.set_text(text)
        if widget:
            widget.grab_focus()
        return False

    def head(self, title, text):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(orka.label(title, "start-title", wrap=True), False, False, 0)
        sub = orka.label(text, "text", wrap=True)
        sub.set_max_width_chars(90)
        box.pack_start(sub, False, False, 0)
        space = Gtk.Box()
        space.set_size_request(-1, 8)
        box.pack_start(space, False, False, 0)
        return box

    def field(self, key, title, secret=False, hint=""):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        box.pack_start(orka.label(title, "field"), False, False, 0)
        entry = Gtk.Entry()
        entry.set_text(self.data[key])
        entry.set_placeholder_text(hint)
        if secret:
            entry.set_visibility(False)
            entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            entry.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, "view-reveal-symbolic")
            entry.connect("icon-press", lambda e, *_: e.set_visibility(not e.get_visibility()))

        def changed(e):
            self.data[key] = e.get_text()
            self.problem.set_text("")
        entry.connect("changed", changed)
        box.pack_start(entry, False, False, 0)
        box.entry = entry
        return box


    def page_lang(self):
        box = self.head(self.t["lang"], self.t["lang_d"])
        grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        for i, (code, name) in enumerate(LANGS):
            tile = orka.button(name, "tile", self.pick_lang, code)
            tile.get_style_context().add_class("lang")
            tile.set_size_request(-1, 58)
            if code == self.lang:
                tile.get_style_context().add_class("selected")
                GLib.idle_add(tile.grab_focus)
            grid.attach(tile, i % 2, i // 2, 1, 1)
        box.pack_start(grid, False, False, 0)
        return box

    def pick_lang(self, code):
        if code == self.lang:
            self.go_next()
            return
        self.lang = code
        self.layout = None
        self.stack.set_transition_duration(0)
        self.show_page("lang")
        self.stack.set_transition_duration(260)


    def page_kb(self):
        t = self.t
        self.wifi = self.wifi_needed()
        box = self.head(t["kb"], t["kb_d"])
        row = Gtk.Box(spacing=22, homogeneous=True)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        left.pack_start(orka.label(t["kb_1"], "field"), False, False, 0)
        layouts = Picker(self.layouts, t["search"], self.set_layout)
        left.pack_start(layouts, True, True, 0)
        left.pack_start(orka.label(t["kb_try"], "field"), False, False, 0)
        test = Gtk.Entry()
        left.pack_start(test, False, False, 0)
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        right.pack_start(orka.label(t["kb_2"], "field"), False, False, 0)
        zones = Picker(self.zones, t["search"], self.set_zone)
        right.pack_start(zones, True, True, 0)
        self.clock = orka.label("", "big")
        self.clock.set_valign(Gtk.Align.END)
        right.pack_start(self.clock, False, False, 12)
        row.pack_start(left, True, True, 0)
        row.pack_start(right, True, True, 0)
        box.pack_start(row, True, True, 0)
        if self.zone in ("", "UTC", "Etc/UTC") or not zones.select(self.zone):
            zones.select(ZONE_OF[self.lang])
        layouts.select(self.layout or LAYOUT_OF.get(self.lang, self.lang))
        self.pickers = (layouts, zones)
        self.tick()
        GLib.timeout_add(1000, self.tick)
        GLib.idle_add(test.grab_focus)
        return box

    def set_layout(self, code):
        self.layout = code
        self.data["kb"], self.data["variant"], options = self.xkb()
        if not DEMO:
            subprocess.run(["setxkbmap", "-layout", self.data["kb"], "-variant", self.data["variant"], "-option", "", "-option", options],
                           stderr=subprocess.DEVNULL)

    def xkb(self):
        layout, _, variant = self.layout.partition(":")
        if layout in NOT_LATIN:
            return "us," + layout, "," + variant if variant else "", "grp:alt_shift_toggle"
        return layout, variant, ""

    def set_zone(self, zone):
        self.zone = zone
        self.tick()

    def tick(self):
        if self.page != "kb" or not getattr(self, "clock", None):
            return False
        try:
            self.clock.set_text(datetime.datetime.now(zoneinfo.ZoneInfo(self.zone)).strftime("%H:%M"))
        except (ValueError, OSError, zoneinfo.ZoneInfoNotFoundError):
            self.clock.set_text("")
        return True


    def wifi_needed(self):
        wifi = False
        for line in (orka.output(["nmcli", "-t", "-f", "TYPE,STATE", "device"], 8) or "").splitlines():
            kind, state = (split_nmcli(line) + [""])[:2]
            if kind == "ethernet" and state == "connected":
                return False
            wifi = wifi or (kind == "wifi" and state not in ("unavailable", "unmanaged"))
        return wifi

    def net_joined(self):
        return bool(getattr(self, "net_name", ""))

    def page_net(self):
        t = self.t
        box = self.head(t["net"], t["net_d"])
        self.net_state = orka.label(t["net_find"], "dim")
        self.net_store = Gtk.ListStore(str, str, bool)
        view = Gtk.TreeView(model=self.net_store, headers_visible=False, enable_search=False)
        name = Gtk.CellRendererText(ypad=8, xpad=10, ellipsize=Pango.EllipsizeMode.END)
        column = Gtk.TreeViewColumn("", name, text=0)
        column.set_expand(True)
        view.append_column(column)
        view.append_column(Gtk.TreeViewColumn("", Gtk.CellRendererText(xpad=10), text=1))
        view.get_selection().connect("changed", self.net_pick)
        view.connect("row-activated", lambda *_: self.net_join())
        self.net_view = view
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(170)
        scroll.add(view)
        frame = Gtk.Box()
        frame.get_style_context().add_class("picker")
        frame.pack_start(scroll, True, True, 0)
        box.pack_start(frame, True, True, 0)
        box.pack_start(orka.label(t["net_pass"], "field"), False, False, 0)
        line = Gtk.Box(spacing=10)
        self.net_pass = Gtk.Entry(visibility=False)
        self.net_pass.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        self.net_pass.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, "view-reveal-symbolic")
        self.net_pass.connect("icon-press", lambda e, *_: e.set_visibility(not e.get_visibility()))
        self.net_btn = orka.button(t["net_join"], "primary", self.net_join)
        self.net_pass.set_sensitive(False)
        self.net_btn.set_sensitive(False)
        line.pack_start(self.net_pass, True, True, 0)
        line.pack_end(self.net_btn, False, False, 0)
        box.pack_start(line, False, False, 0)
        box.pack_start(self.net_state, False, False, 0)
        self.net_tries = 0
        self.net_failed = False
        self.net_scan(self.serial)
        GLib.timeout_add_seconds(8, self.net_scan, self.serial)
        return box

    def net_scan(self, serial):
        if serial != self.serial or self.page != "net":
            return False
        if not self.busy:
            mode = "auto" if len(self.net_store) else "yes"

            def work():
                out = orka.output(["nmcli", "-t", "-f", "IN-USE,SIGNAL,SECURITY,SSID", "device", "wifi", "list", "--rescan", mode], 25)
                GLib.idle_add(self.net_show, serial, out or "")
            threading.Thread(target=work, daemon=True).start()
        return True

    def net_show(self, serial, out):
        if serial != self.serial or self.busy:
            return
        best = {}
        for line in out.splitlines():
            p = split_nmcli(line)
            if len(p) < 4 or not p[3]:
                continue
            signal = int(p[1]) if p[1].isdigit() else 0
            if p[0] == "*":
                self.net_name = p[3]
            if p[3] not in best or signal > best[p[3]][0]:
                best[p[3]] = (signal, p[2] not in ("", "--"))
        chosen = self.net_chosen()
        self.net_store.clear()
        for name, (signal, locked) in sorted(best.items(), key=lambda p: -p[1][0]):
            bars = "▂▄▆█"[:1 + min(signal, 99) // 25]
            it = self.net_store.append((name, bars, locked))
            if chosen and name == chosen[0]:
                self.net_view.get_selection().select_iter(it)
        self.net_tries += 1
        if best and self.net_failed:
            return
        self.net_info("" if best else self.t["net_none"] if self.net_tries > 2 else self.t["net_find"])

    def net_info(self, text, cls="dim"):
        if self.net_joined():
            text, cls = self.t["net_ok"] + ": " + self.net_name, "ok"
        self.net_state.set_text(text)
        ctx = self.net_state.get_style_context()
        for name in ("dim", "ok", "bad"):
            ctx.remove_class(name)
        ctx.add_class(cls)
        self.update_foot()

    def net_chosen(self):
        model, it = self.net_view.get_selection().get_selected()
        return (model[it][0], model[it][2]) if it else None

    def net_pick(self, *_):
        chosen = self.net_chosen()
        self.net_btn.set_sensitive(bool(chosen))
        self.net_pass.set_sensitive(bool(chosen and chosen[1]))
        if chosen and chosen[1] and not self.net_joined():
            GLib.idle_add(self.net_pass.grab_focus)

    def net_join(self):
        chosen = self.net_chosen()
        if self.busy or not chosen or (chosen[1] and not self.net_pass.get_text()):
            return
        self.net_name = ""
        self.net_failed = False
        self.net_info(self.t["net_joining"])
        self.set_busy(True)
        self.net_btn.set_sensitive(False)
        args = ["nmcli", "--wait", "40", "device", "wifi", "connect", chosen[0]]
        if chosen[1]:
            args += ["password", self.net_pass.get_text()]
        serial = self.serial

        def work():
            try:
                ok = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=50).returncode == 0
            except (OSError, subprocess.SubprocessError):
                ok = False
            if not ok:
                orka.output(["nmcli", "connection", "delete", "id", chosen[0]], 10)
            GLib.idle_add(done, ok)

        def done(ok):
            if serial != self.serial:
                return
            self.busy = False
            self.net_name = chosen[0] if ok else ""
            self.net_failed = not ok
            self.net_btn.set_sensitive(True)
            self.net_info(self.t["net_bad"], "bad")
        threading.Thread(target=work, daemon=True).start()


    def page_acc(self):
        t = self.t
        box = self.head(t["acc"], t["acc_d"])
        grid = Gtk.Grid(column_spacing=22, row_spacing=14, column_homogeneous=True)
        self.f_name = self.field("name", t["name"], hint=t["name_hint"])
        self.f_login = self.field("login", t["login"])
        self.f_host = self.field("host", t["host"])
        self.f_pass = self.field("pass", t["pass"], secret=True)
        self.f_pass2 = self.field("pass2", t["pass2"], secret=True)
        self.filling = False

        def name_changed(e):
            if not self.login_edited:
                self.filling = True
                self.f_login.entry.set_text(make_login(e.get_text()))
                self.filling = False

        def login_changed(e):
            if not self.filling:
                self.login_edited = bool(e.get_text())
        self.f_name.entry.connect("changed", name_changed)
        self.f_login.entry.connect("changed", login_changed)
        grid.attach(self.f_name, 0, 0, 2, 1)
        grid.attach(self.f_login, 0, 1, 1, 1)
        grid.attach(self.f_host, 1, 1, 1, 1)
        grid.attach(self.f_pass, 0, 2, 1, 1)
        grid.attach(self.f_pass2, 1, 2, 1, 1)
        box.pack_start(grid, False, False, 0)
        line = Gtk.Box(spacing=14)
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        texts.pack_start(orka.label(t["auto"], "big"), False, False, 0)
        texts.pack_start(orka.label(t["auto_d"], "dim", wrap=True), False, False, 0)
        switch = Gtk.Switch(active=self.data["auto"], valign=Gtk.Align.CENTER)
        switch.connect("notify::active", lambda s, _: self.data.update(auto=s.get_active()))
        line.pack_start(texts, True, True, 0)
        line.pack_end(switch, False, False, 0)
        box.pack_start(orka.card(line), False, False, 8)
        GLib.idle_add(self.f_name.entry.grab_focus)
        return box

    def check_acc(self):
        t, d = self.t, self.data
        if not d["login"]:
            return self.tell(t["login_empty"], (self.f_login if d["name"].strip() else self.f_name).entry)
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", d["login"]):
            return self.tell(t["login_bad"], self.f_login.entry)
        if taken(d["login"]):
            return self.tell(t["login_taken"], self.f_login.entry)
        if not d["host"]:
            return self.tell(t["host_empty"], self.f_host.entry)
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", d["host"]):
            return self.tell(t["host_bad"], self.f_host.entry)
        if not d["pass"]:
            return self.tell(t["pass_empty"], self.f_pass.entry)
        if d["pass"] != d["pass2"]:
            return self.tell(t["pass_diff"], self.f_pass2.entry)
        return True


    def page_disk(self):
        t = self.t
        box = self.head(t["disk"], t["disk_d"])
        self.f_old = self.field("disk_old", t["disk_old"], secret=True)
        self.f_new = self.field("disk_new", t["disk_new"], secret=True)
        self.f_new2 = self.field("disk_new2", t["pass2"], secret=True)
        for f in (self.f_old, self.f_new, self.f_new2):
            box.pack_start(f, False, False, 5)
        GLib.idle_add(self.f_old.entry.grab_focus)
        return box

    def check_disk(self):
        t, d = self.t, self.data
        if not d["disk_new"]:
            return self.tell(t["pass_empty"], (self.f_new if d["disk_old"] else self.f_old).entry)
        if d["disk_new"] != d["disk_new2"]:
            return self.tell(t["pass_diff"], self.f_new2.entry)
        pair = (d["disk_old"], d["disk_new"])
        if self.disk_checked == pair:
            return True
        self.set_busy(True)
        self.problem.set_text(t["disk_check"])

        def work():
            if DEMO:
                time.sleep(1)
                ok = pair[0] != "zle"
            else:
                ok = subprocess.run(["cryptsetup", "open", "--test-passphrase", "--key-file", "-", self.disk],
                                    input=pair[0].encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
            GLib.idle_add(done, ok)

        def done(ok):
            self.set_busy(False)
            if ok:
                self.disk_checked = pair
                self.advance()
            else:
                self.tell(t["disk_bad"], self.f_old.entry)
        threading.Thread(target=work, daemon=True).start()
        return False


    def first_name(self):
        return self.data["name"].split()[0] if self.data["name"].split() else self.data["login"]

    def logo(self):
        logo = Gtk.Image()
        name = "/usr/share/pixmaps/orkalinux/orkalinux-logo-white.png" if self.dark else \
            "/usr/share/plasma/look-and-feel/org.orkalinux.desktop/contents/splash/images/logo-full-light.png"
        try:
            scale = self.get_scale_factor()
            pix = GdkPixbuf.Pixbuf.new_from_file_at_size(name, 190 * scale, 190 * scale)
            logo.set_from_surface(Gdk.cairo_surface_create_from_pixbuf(pix, scale, None))
        except GLib.Error:
            pass
        return logo

    def page_hi(self):
        box = self.head(self.t["hi"].format(name=self.first_name()), self.t["hi_d"])
        box.pack_start(self.logo(), True, True, 0)
        GLib.idle_add(self.next.grab_focus)
        return box


    def mark(self, key):
        for k, tile in self.tiles.items():
            ctx = tile.get_style_context()
            (ctx.add_class if k == key else ctx.remove_class)("selected")
        self.chosen_tile = self.tiles.get(key)

    def page_choice(self, what, items, columns):
        t = self.t
        box = self.head(t[what], t[what + "_d"])
        grid = Gtk.Grid(column_spacing=14, row_spacing=12, column_homogeneous=True)
        self.tiles = {}
        self.about = orka.label("", "text", wrap=True, xalign=0.5)
        self.about.set_justify(Gtk.Justification.CENTER)
        for i, (code, key) in enumerate(items):
            tile = Gtk.Button()
            tile.get_style_context().add_class("tile")
            tile.get_style_context().add_class("choice")
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            picture = Gtk.DrawingArea()
            picture.set_size_request(-1, self.picture_height)
            name = "boot-" + key if what == "boot" else "login-" + key + ("" if self.dark else "-light")
            try:
                pix = GdkPixbuf.Pixbuf.new_from_file(os.path.join(PICTURES, name + ".png"))
                picture.connect("draw", self.draw_picture, pix)
            except GLib.Error:
                pass
            inner.pack_start(picture, False, False, 0)
            inner.pack_start(orka.label(t[key], "tile-name", xalign=0.5), False, False, 0)
            tile.add(inner)
            tile.connect("clicked", lambda _b, c=code: self.pick_tile(what, items, c))
            self.tiles[code] = tile
            grid.attach(tile, i % columns, i // columns, 1, 1)
        box.pack_start(grid, False, False, 0)
        box.pack_start(self.about, False, False, 4)
        self.pick_tile(what, items, self.picked[what], first=True)
        GLib.idle_add(self.chosen_tile.grab_focus)
        return box

    def pick_tile(self, what, items, code, first=False):
        if code == self.picked[what] and not first:
            self.go_next()
            return
        self.picked[what] = code
        self.mark(code)
        self.about.set_text(self.t[dict(items)[code] + "_d"])

    def draw_picture(self, widget, cr, pix):
        w, h, r = widget.get_allocated_width(), widget.get_allocated_height(), 9
        for n, (x, y) in enumerate(((w - r, r), (w - r, h - r), (r, h - r), (r, r))):
            cr.arc(x, y, r, (n - 1) * 1.5708, n * 1.5708)
        cr.close_path()
        cr.clip()
        k = max(w / pix.get_width(), h / pix.get_height())
        cr.translate((w - pix.get_width() * k) / 2, (h - pix.get_height() * k) / 2)
        cr.scale(k, k)
        Gdk.cairo_set_source_pixbuf(cr, pix, 0, 0)
        cr.paint()
        return False

    def page_screen(self):
        return self.page_choice("screen", SCREENS, 3)

    def page_boot(self):
        return self.page_choice("boot", BOOTS, 3)

    def page_look(self):
        t = self.t
        box = self.head(t["look"], t["look_d"])
        row = Gtk.Box(spacing=18, homogeneous=True)
        self.tiles = {}
        for dark, name in ((True, t["dark"]), (False, t["light"])):
            tile = Gtk.Button()
            tile.get_style_context().add_class("tile")
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            picture = Gtk.DrawingArea()
            picture.set_size_request(-1, 210)
            picture.connect("draw", self.draw_look, dark)
            inner.pack_start(picture, True, True, 0)
            inner.pack_start(orka.label(name, "tile-name", xalign=0.5), False, False, 2)
            tile.add(inner)
            tile.connect("clicked", lambda _b, d=dark: self.set_dark(d))
            row.pack_start(tile, True, True, 0)
            self.tiles[dark] = tile
        box.pack_start(row, False, False, 0)
        self.set_dark(self.dark)
        GLib.idle_add(self.chosen_tile.grab_focus)
        return box

    def draw_look(self, widget, cr, dark):
        w, h = widget.get_allocated_width(), widget.get_allocated_height()

        def box(x, y, bw, bh, r, color):
            for n, (cx, cy) in enumerate(((x + bw - r, y + r), (x + bw - r, y + bh - r), (x + r, y + bh - r), (x + r, y + r))):
                cr.arc(cx, cy, r, (n - 1) * 1.5708, n * 1.5708)
            cr.close_path()
            cr.set_source_rgba(*color)
        box(0, 0, w, h, 10, (0, 0, 0, 1))
        cr.clip()
        colors = [c for _, _, c in orka.LAYERS] if dark else orka.LAYERS_LIGHT
        cr.set_source_rgb(*(orka.SURFACE if dark else orka.SURFACE_LIGHT))
        cr.paint()
        for i, color in enumerate(colors):
            cr.save()
            cr.translate(w * 0.62, h * 0.42)
            cr.scale(w * Background.SIZE[i], w * Background.SIZE[i] * 0.7)
            cr.arc(0, 0, 1, 0, 6.2832)
            cr.restore()
            cr.set_source_rgb(*color)
            cr.fill()
        body, side, line = ((0.07, 0.09, 0.20, 1), (0.10, 0.13, 0.27, 1), (1, 1, 1, 0.22)) if dark else \
                           ((1, 1, 1, 1), (0.93, 0.94, 0.99, 1), (0.10, 0.12, 0.35, 0.20))
        x, y, bw, bh = w * 0.14, h * 0.16, w * 0.60, h * 0.56
        box(x, y, bw, bh, 7, body)
        cr.fill()
        box(x, y, bw * 0.28, bh, 7, side)
        cr.fill()
        for n in range(4):
            box(x + bw * 0.06, y + 16 + n * 17, bw * 0.16, 5, 2.5, line)
            cr.fill()
            box(x + bw * 0.36, y + 16 + n * 17, bw * (0.52 - 0.09 * (n % 3)), 5, 2.5, line)
            cr.fill()
        box(x + bw * 0.36, y + bh - 26, bw * 0.24, 14, 5, (0.31, 0.345, 0.94, 1))
        cr.fill()
        cr.set_source_rgba(*(body[:3] + (0.92,)))
        cr.rectangle(0, h - 22, w, 22)
        cr.fill()
        for n in range(5):
            box(10 + n * 19, h - 17, 12, 12, 3, (0.42, 0.47, 1, 1) if n == 0 else line)
            cr.fill()
        return False

    def set_dark(self, dark):
        self.dark = dark
        self.mark(dark)
        orka.set_light(not dark)
        settings = Gtk.Settings.get_default()
        settings.set_property("gtk-theme-name", "Breeze-Dark" if dark else "Breeze")
        settings.set_property("gtk-application-prefer-dark-theme", dark)
        screen = Gdk.Screen.get_default()
        Gtk.StyleContext.remove_provider_for_screen(screen, self.light_css)
        if not dark:
            Gtk.StyleContext.add_provider_for_screen(screen, self.light_css, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        self.queue_draw()


    def page_work(self):
        t = self.t
        box = self.head(t["work"], t["work_d"])
        self.bar = Gtk.ProgressBar()
        box.pack_start(self.bar, False, False, 10)
        self.jobs = {}
        if LOOK_ONLY:
            names = ["look"] + (["start"] if self.picked["boot"] != BOOTS[0][0] else [])
        else:
            names = (["disk"] if self.disk_checked else []) + ["account", "language", "look", "start"]
        for name in names:
            line = Gtk.Box(spacing=12)
            mark = StepMark()
            text = orka.label(t["w_" + name], "dim")
            line.pack_start(mark, False, False, 0)
            line.pack_start(text, False, False, 0)
            box.pack_start(line, False, False, 6)
            self.jobs[name] = (mark, text)
        return box

    def job(self, name):
        names = list(self.jobs)
        at = names.index(name) if name in names else len(names)
        for i, key in enumerate(names):
            mark, text = self.jobs[key]
            mark.show_step("ok" if i < at else "run" if i == at else "wait")
            ctx = text.get_style_context()
            for cls in ("dim", "text", "ok"):
                ctx.remove_class(cls)
            ctx.add_class("ok" if i < at else "text" if i == at else "dim")
        self.goal = (at + 0.9) / len(names) if at < len(names) else 1.0
        self.floor = at / len(names)

    def glide(self):
        if self.page != "work":
            return False
        now = max(self.bar.get_fraction(), self.floor)
        self.bar.set_fraction(min(1.0, now + (self.goal - now) * 0.012))
        return True

    def answers(self):
        d = self.data
        out = {"lang": self.lang, "kb": d["kb"], "variant": d["variant"], "zone": self.zone,
               "name": re.sub(r"[:,\n\r\t]", "", d["name"]).strip()[:60], "login": d["login"], "host": d["host"], "pass": d["pass"],
               "auto": "yes" if d["auto"] else "no", "look": "dark" if self.dark else "light"}
        out.update(self.picked)
        if self.disk_checked:
            out.update(disk=self.disk, disk_old=self.disk_checked[0], disk_new=self.disk_checked[1])
        return "".join("%s=%s\n" % p for p in out.items())

    def start_work(self):
        self.goal = self.floor = 0.0
        self.job(next(iter(self.jobs)))
        GLib.timeout_add(100, self.glide)
        threading.Thread(target=self.work, args=(self.answers(),), daemon=True).start()

    def work(self, answers):
        if DEMO:
            for name in self.jobs:
                GLib.idle_add(self.job, name)
                time.sleep(2)
            GLib.idle_add(self.ended, "--fail" not in sys.argv)
            return
        ok = False
        try:
            p = subprocess.Popen(APPLY, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            p.stdin.write(answers)
            p.stdin.close()
            for line in p.stdout:
                if line.startswith("step="):
                    name = line.strip()[5:]
                    if name == "account":
                        self.disk_checked = None
                    GLib.idle_add(self.job, name)
            ok = p.wait() == 0
        except OSError:
            pass
        GLib.idle_add(self.ended, ok)

    def ended(self, ok):
        if ok and self.skipped:
            self.finished = True
            Gtk.main_quit()
        elif ok:
            self.job("")
            self.bar.set_fraction(1.0)
            GLib.timeout_add(700, lambda: self.show_page("done") and False)
        else:
            self.show_page("fail")

    def page_done(self):
        t = self.t
        box = self.head(t["done"].format(name=self.first_name()), t["done_auto"] if self.data["auto"] else t["done_d"])
        box.pack_start(self.logo(), True, True, 0)
        GLib.idle_add(self.next.grab_focus)
        return box

    def page_fail(self):
        return self.head(self.t["fail"], self.t["fail_d"].format(log=LOG))


def main():
    settings = Gtk.Settings.get_default()
    settings.set_property("gtk-application-prefer-dark-theme", True)
    settings.set_property("gtk-font-name", "Noto Sans 10")
    if glob.glob("/usr/share/icons/breeze_cursors/cursors"):
        settings.set_property("gtk-cursor-theme-name", "breeze_cursors")
    settings.set_property("gtk-icon-theme-name", "Adwaita")
    win = Start()
    Gtk.main()
    return 0 if win.finished else 1


if __name__ == "__main__":
    sys.exit(main())
