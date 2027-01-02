#!/usr/bin/env python3
import os
import subprocess
import sys
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

sys.path.insert(0, "/usr/share/orkalinux/lib")
import orka

HELPER = ["sudo", "-n", "/usr/sbin/orkalinux-installer-update"]
UPDATED = 10

TEXTS = {
    "en": ("Installer", "Checking for a newer version", "It only takes a moment.", "Skip",
           "Updating the installer", "Almost there."),
    "pl": ("Instalator", "Sprawdzam, czy jest nowsza wersja", "To chwilka.", "Pomiń",
           "Aktualizuję instalator", "Jeszcze moment."),
    "de": ("Installer", "Suche nach einer neueren Version", "Das dauert nur einen Moment.", "Überspringen",
           "Installer wird aktualisiert", "Gleich fertig."),
    "fr": ("Installateur", "Recherche d'une version plus récente", "Ça ne prend qu'un instant.", "Passer",
           "Mise à jour de l'installateur", "C'est presque fini."),
    "es": ("Instalador", "Buscando una versión más nueva", "Solo tarda un momento.", "Omitir",
           "Actualizando el instalador", "Ya casi está."),
    "it": ("Installer", "Cerco una versione più recente", "Ci vuole solo un attimo.", "Salta",
           "Aggiorno l'installer", "Quasi fatto."),
    "pt": ("Instalador", "Procurando uma versão mais nova", "É rapidinho.", "Pular",
           "Atualizando o instalador", "Quase lá."),
    "uk": ("Встановлювач", "Перевіряю, чи є новіша версія", "Це займе лише мить.", "Пропустити",
           "Оновлюю встановлювач", "Майже готово."),
}


class Check(Gtk.Window):
    def __init__(self, lang):
        GLib.set_prgname("calamares-install-debian")
        super().__init__(title="OrkaLinux")
        self.texts = TEXTS.get(lang, TEXTS["en"])
        self.code = 0
        self.applying = False
        orka.load_css()
        orka.set_gtk_dark(orka.is_dark_mode())
        self.get_style_context().add_class("orka")
        self.set_icon_name("orka-install")
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(560, -1)
        self.set_resizable(False)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.pack_start(orka.hero("OrkaLinux", self.texts[0], "orka-install", height=120), False, False, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        for side in ("top", "bottom", "start", "end"):
            getattr(body, "set_margin_" + side)(24)
        self.title_label = orka.label(self.texts[1], "big")
        self.sub_label = orka.label(self.texts[2], "dim")
        self.bar = Gtk.ProgressBar()
        self.bar.set_pulse_step(0.06)
        self.bar.set_margin_top(12)
        self.bar.set_margin_bottom(12)
        self.skip = orka.button(self.texts[3], "ghost", self.finish)
        self.skip.set_halign(Gtk.Align.END)
        for child in (self.title_label, self.sub_label, self.bar, self.skip):
            body.pack_start(child, False, False, 0)
        box.pack_start(body, True, True, 0)
        self.add(box)
        self.connect("delete-event", self.on_close)
        self.show_all()

        GLib.timeout_add(60, self.pulse)
        GLib.timeout_add_seconds(130, self.on_close)
        threading.Thread(target=self.check, daemon=True).start()

    def pulse(self):
        self.bar.pulse()
        return GLib.SOURCE_CONTINUE

    def on_close(self, *_):
        if not self.applying:
            self.finish()
        return True

    def check(self):
        try:
            out = subprocess.run(HELPER + ["check"], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL,
                                 text=True, timeout=125).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            out = ""
        GLib.idle_add(self.checked, out == "ready")

    def checked(self, ready):
        if not ready:
            self.finish()
            return
        self.applying = True
        self.title_label.set_text(self.texts[4])
        self.sub_label.set_text(self.texts[5])
        self.skip.set_sensitive(False)
        threading.Thread(target=self.apply, daemon=True).start()

    def apply(self):
        try:
            done = subprocess.run(HELPER + ["apply"], stdin=subprocess.DEVNULL, timeout=60).returncode == 0
        except (OSError, subprocess.SubprocessError):
            done = False
        GLib.idle_add(self.finish, UPDATED if done else 0)

    def finish(self, code=0):
        self.code = code
        Gtk.main_quit()
        return GLib.SOURCE_REMOVE


if __name__ == "__main__":
    window = Check(sys.argv[1] if len(sys.argv) > 1 else "en")
    Gtk.main()
    sys.stdout.flush()
    os._exit(window.code)
