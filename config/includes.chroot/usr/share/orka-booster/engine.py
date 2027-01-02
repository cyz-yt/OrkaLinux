import glob
import json
import os
import re
import sqlite3

from gi.repository import Gio, GLib

HOME = os.path.expanduser("~")
CONFIG_DIR = os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config")
CONFIG = os.path.join(CONFIG_DIR, "orkalinux", "booster.json")
STATUS = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", "orka-booster.json")
MANGO_CONF = os.path.join(CONFIG_DIR, "MangoHud", "MangoHud.conf")
MANGO_ENV = os.path.join(CONFIG_DIR, "environment.d", "60-orka-booster.conf")
GAMEMODE_INI = os.path.join(CONFIG_DIR, "gamemode.ini")
MARK = "# Orka Game Booster"

DEFAULTS = {
    "enabled": True,
    "power": True,
    "gamemode": True,
    "dnd": True,
    "overlay": False,
    "overlay_level": "fps",
    "overlay_pos": "top-left",
    "games": {},
    "custom": [],
}

OVERLAY = {
    "fps": ["fps_only"],
    "temps": ["fps", "frametime=0", "frame_timing=0", "cpu_stats", "cpu_temp", "gpu_stats", "gpu_temp"],
    "full": ["fps", "frametime", "frame_timing", "cpu_stats", "cpu_temp", "cpu_mhz", "gpu_stats", "gpu_temp",
             "gpu_core_clock", "gpu_power", "vram", "ram"],
}


def load_config():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        with open(CONFIG, encoding="utf-8") as f:
            data = json.load(f)
        cfg.update({k: v for k, v in data.items() if k in DEFAULTS and isinstance(v, type(DEFAULTS[k]))})
    except (OSError, ValueError, AttributeError):
        pass
    return cfg


def write_file(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def save_config(cfg):
    write_file(CONFIG, json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


def game_option(cfg, game_id, key):
    own = cfg["games"].get(game_id, {})
    if key in own:
        return bool(own[key])
    return cfg["overlay"] if key == "overlay" else True


def read_text(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def read_json(path):
    try:
        return json.loads(read_text(path))
    except ValueError:
        return None


def steam_roots():
    found = []
    for path in ("~/.steam/steam", "~/.local/share/Steam",
                 "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
                 "~/.var/app/com.valvesoftware.Steam/data/Steam"):
        real = os.path.realpath(os.path.expanduser(path))
        if os.path.isdir(os.path.join(real, "steamapps")) and real not in found:
            found.append(real)
    return found


def steam_games():
    libraries = []
    for root in steam_roots():
        libraries.append(root)
        libraries += re.findall(r'"path"\s+"([^"]+)"', read_text(os.path.join(root, "steamapps/libraryfolders.vdf")))
    games, seen = [], set()
    for lib in libraries:
        lib = os.path.realpath(lib.replace("\\\\", "/"))
        if lib in seen:
            continue
        seen.add(lib)
        for acf in glob.glob(os.path.join(glob.escape(lib), "steamapps", "appmanifest_*.acf")):
            text = read_text(acf)
            fields = dict(re.findall(r'"(appid|name|installdir)"\s+"([^"]*)"', text))
            name = fields.get("name", "")
            if not fields.get("appid") or re.match(r"Proton|Steam Linux Runtime|Steamworks Common", name):
                continue
            games.append({"id": "steam:" + fields["appid"], "name": name, "source": "Steam",
                          "dir": os.path.join(lib, "steamapps", "common", fields.get("installdir", ""))})
    return games


def lutris_games():
    games = []
    for base in ("~/.local/share/lutris", "~/.var/app/net.lutris.Lutris/data/lutris"):
        db = os.path.join(os.path.expanduser(base), "pga.db")
        if not os.path.exists(db):
            continue
        try:
            con = sqlite3.connect("file:%s?mode=ro" % db.replace("?", "%3f").replace("#", "%23"), uri=True, timeout=2)
            try:
                rows = con.execute("SELECT slug, name, directory FROM games WHERE installed = 1").fetchall()
            finally:
                con.close()
        except sqlite3.Error:
            continue
        games += [{"id": "lutris:" + slug, "name": name or slug, "source": "Lutris", "dir": path or ""}
                  for slug, name, path in rows if slug]
    return games


def heroic_games():
    games = []

    def add(app_id, name, path):
        if app_id and path:
            games.append({"id": "heroic:" + str(app_id), "name": name or os.path.basename(path.rstrip("/")),
                          "source": "Heroic", "dir": path})

    for base in ("~/.config/heroic", "~/.var/app/com.heroicgameslauncher.hgl/config/heroic"):
        base = os.path.expanduser(base)
        epic = read_json(os.path.join(base, "legendaryConfig/legendary/installed.json"))
        for app_id, g in (epic.items() if isinstance(epic, dict) else ()):
            if isinstance(g, dict):
                add(app_id, g.get("title"), g.get("install_path"))
        gog = read_json(os.path.join(base, "gog_store/installed.json"))
        for g in (gog.get("installed", []) if isinstance(gog, dict) else ()):
            if not g.get("is_dlc"):
                add(g.get("appName"), None, g.get("install_path"))
        amazon = read_json(os.path.join(base, "nile_config/nile/installed.json"))
        for g in (amazon if isinstance(amazon, list) else ()):
            add(g.get("id"), None, g.get("path"))
        own = read_json(os.path.join(base, "sideload_apps/library.json"))
        for g in (own.get("games", []) if isinstance(own, dict) else ()):
            exe = (g.get("install") or {}).get("executable") or ""
            add(g.get("app_name"), g.get("title"), g.get("folder_name") or os.path.dirname(exe))
    return games


def all_games(cfg):
    games = []
    for source in (steam_games, lutris_games, heroic_games):
        try:
            games += source()
        except (OSError, ValueError, AttributeError, TypeError, KeyError):
            continue
    for g in cfg["custom"]:
        if isinstance(g, dict) and g.get("path"):
            games.append({"id": "custom:" + g["path"], "name": g.get("name") or os.path.basename(g["path"]),
                          "source": "", "dir": "", "exe": g["path"]})
    unique = {g["id"]: g for g in games}
    return sorted(unique.values(), key=lambda g: g["name"].lower())


NOT_GAMES = {"bash", "sh", "dash", "zsh", "fish", "dolphin", "kitty", "konsole", "kate", "ark", "okular", "gwenview",
             "vlc", "steam", "steamwebhelper", "lutris", "heroic", "nano", "vim", "rsync", "tar", "7z", "baloo_file",
             "baloo_file_extr", "python3", "legendary", "gogdl", "nile", "wineserver", "plasmashell", "kioworker"}


class Scanner:

    def __init__(self, proc="/proc"):
        self.proc = proc
        self.set_games([])

    def set_games(self, games):
        self.games = games
        self.by_id = {g["id"]: g for g in games}
        bad = {"/", HOME, os.path.join(HOME, "Games"), ""}
        self.roots = sorted(((os.path.realpath(g["dir"]), g) for g in games
                             if g["dir"] and os.path.realpath(g["dir"]) not in bad),
                            key=lambda x: -len(x[0]))
        self.exes = {os.path.realpath(g["exe"]): g for g in games if g.get("exe")}
        self.known = {}

    def identify(self, pid):
        base = "%s/%s" % (self.proc, pid)
        with open(base + "/cmdline", "rb") as f:
            args = f.read().decode("utf-8", "replace").split("\0")
        with open(base + "/comm", encoding="utf-8", errors="replace") as f:
            comm = f.read().strip()
        if "SteamLaunch" in args:
            for a in args:
                if a.startswith("AppId="):
                    app = "steam:" + a[6:]
                    return self.by_id.get(app) or {"id": app, "name": "Steam " + a[6:], "source": "Steam", "dir": ""}
        if comm in NOT_GAMES or not args[0]:
            return None
        paths = []
        for link in ("exe", "cwd"):
            try:
                paths.append(os.readlink(base + "/" + link))
            except OSError:
                pass
        paths += [re.sub(r"^[A-Za-z]:", "", a.replace("\\", "/")) for a in args[:3] if "/" in a or "\\" in a]
        for p in paths:
            if p in self.exes:
                return self.exes[p]
            for root, game in self.roots:
                if p == root or p.startswith(root + "/"):
                    return game
        return None

    def scan(self):
        uid = os.getuid()
        alive, found = {}, []
        for pid in os.listdir(self.proc):
            if not pid.isdigit():
                continue
            try:
                st = os.stat("%s/%s" % (self.proc, pid))
                if st.st_uid != uid:
                    continue
                with open("%s/%s/stat" % (self.proc, pid), encoding="utf-8", errors="replace") as f:
                    rest = f.read().rsplit(")", 1)[1].split()
                if rest[0] == "Z":
                    continue
                start = int(rest[19])
                old = self.known.get(pid)
                if old and old[0] == start and (old[1] or old[2] >= 2):
                    game, tries = old[1], old[2]
                else:
                    game = self.identify(pid)
                    tries = old[2] + 1 if old and old[0] == start else 1
            except (OSError, IndexError, ValueError):
                continue
            alive[pid] = (start, game, tries)
            if game:
                found.append((start, int(pid), game))
        self.known = alive
        return [(pid, game) for _start, pid, game in sorted(found, key=lambda x: x[:2])]


class Boost:
    def __init__(self):
        self.held = []
        self.pids = set()
        self.game = None

    @staticmethod
    def call(bus_type, name, path, iface, method, params=None):
        try:
            bus = Gio.bus_get_sync(bus_type, None)
            return bus.call_sync(name, path, iface, method, params, None, Gio.DBusCallFlags.NONE, 5000, None)
        except GLib.Error:
            return None

    def start(self, cfg, game):
        self.stop()
        self.game = game
        self.active = []
        if cfg["power"]:
            args = GLib.Variant("(sss)", ("performance", game["name"], "orka-booster"))
            for name, path in (("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles"),
                               ("net.hadess.PowerProfiles", "/net/hadess/PowerProfiles")):
                res = self.call(Gio.BusType.SYSTEM, name, path, name, "HoldProfile", args)
                if res is not None:
                    cookie = res.unpack()[0]
                    self.held.append(lambda n=name, p=path, c=cookie: self.call(
                        Gio.BusType.SYSTEM, n, p, n, "ReleaseProfile", GLib.Variant("(u)", (c,))))
                    self.active.append("power")
                    break
        if cfg["dnd"]:
            name = "org.freedesktop.Notifications"
            res = self.call(Gio.BusType.SESSION, name, "/org/freedesktop/Notifications", name, "Inhibit",
                            GLib.Variant("(ssa{sv})", ("orka-booster", game["name"], {})))
            if res is not None:
                cookie = res.unpack()[0]
                self.held.append(lambda: self.call(Gio.BusType.SESSION, name, "/org/freedesktop/Notifications", name,
                                                   "UnInhibit", GLib.Variant("(u)", (cookie,))))
                self.active.append("dnd")
        self.use_gamemode = cfg["gamemode"]

    def gamemode(self, method, pid):
        return self.call(Gio.BusType.SESSION, "com.feralinteractive.GameMode", "/com/feralinteractive/GameMode",
                         "com.feralinteractive.GameMode", method, GLib.Variant("(ii)", (os.getpid(), pid)))

    def update(self, pids):
        if not self.game or not self.use_gamemode:
            return
        for pid in list(self.pids - set(pids)):
            self.gamemode("UnregisterGameByPID", pid)
            self.pids.discard(pid)
        for pid in pids:
            if pid not in self.pids:
                res = self.gamemode("RegisterGameByPID", pid)
                self.pids.add(pid)
                if res is not None and res.unpack()[0] == 0 and "gamemode" not in self.active:
                    self.active.append("gamemode")

    def stop(self):
        for pid in self.pids:
            self.gamemode("UnregisterGameByPID", pid)
        self.pids = set()
        while self.held:
            self.held.pop()()
        self.game = None
        self.active = []


def ours(path):
    return read_text(path).startswith(MARK)


def mango_config(cfg, visible):
    lines = [MARK + " - this file is written automatically"]
    if not visible:
        lines.append("no_display")
    lines += OVERLAY.get(cfg["overlay_level"], OVERLAY["fps"])
    lines += ["background_alpha=0.35", "font_size=22", "round_corners=8", "position=" + cfg["overlay_pos"]]
    return "\n".join(lines) + "\n"


def overlay_wanted(cfg):
    return cfg["overlay"] or any(g.get("overlay") for g in cfg["games"].values() if isinstance(g, dict))


def apply_overlay(cfg, visible=False, fresh=False):
    """Włącza albo wyłącza nakładkę. Własny plik MangoHud użytkownika odkładam obok.
    fresh: początek sesji, czyli nic jeszcze nie działa ze starymi ustawieniami."""
    backup = MANGO_CONF + ".orka-backup"
    if overlay_wanted(cfg):
        if os.path.exists(MANGO_CONF) and not ours(MANGO_CONF) and not os.path.exists(backup):
            os.replace(MANGO_CONF, backup)
        text = mango_config(cfg, visible)
        if read_text(MANGO_CONF) != text:
            os.makedirs(os.path.dirname(MANGO_CONF), exist_ok=True)
            with open(MANGO_CONF, "w", encoding="utf-8") as f:
                f.write(text)
        if not os.path.exists(MANGO_ENV):
            write_file(MANGO_ENV, MARK + "\nMANGOHUD=1\n")
    else:
        if ours(MANGO_CONF):
            if os.path.exists(backup):
                os.replace(backup, MANGO_CONF)
            elif flatpak_overrides() and not fresh:
                with open(MANGO_CONF, "w", encoding="utf-8") as f:
                    f.write(mango_config(cfg, False))
            else:
                os.remove(MANGO_CONF)
        if ours(MANGO_ENV):
            os.remove(MANGO_ENV)


FLATPAKS = ("com.valvesoftware.Steam", "net.lutris.Lutris", "com.heroicgameslauncher.hgl")
MANGO_LAYER = "org.freedesktop.Platform.VulkanLayer.MangoHud"


def flatpak_overrides():
    base = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(HOME, ".local", "share"), "flatpak", "overrides")
    return [app for app in FLATPAKS if "MANGOHUD_CONFIGFILE=" in read_text(os.path.join(base, app))]


def flatpak_switch(cfg, output):
    for app in flatpak_overrides():
        output(["flatpak", "override", "--user", "--env=MANGOHUD=%d" % overlay_wanted(cfg), app], 20)


def flatpak_missing(output, launchers):
    have = {tuple(line.split()[:2]) for line in
            output(["flatpak", "list", "--runtime", "--columns=application,branch"], 20).splitlines()}
    ready = flatpak_overrides()
    return [(app, v) for app, v in launchers if app not in ready or (MANGO_LAYER, v) not in have]


def flatpak_launchers(output):
    found = []
    for line in output(["flatpak", "list", "--app", "--columns=application,runtime"], 20).splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in FLATPAKS:
            found.append((parts[0], parts[1].rsplit("/", 1)[-1]))
    return found


def flatpak_overlay_script(launchers, cfg):
    steps = ["flatpak install -y --noninteractive flathub " + " ".join(
        "%s//%s" % (MANGO_LAYER, v) for v in sorted({v for _a, v in launchers}))]
    steps += ['flatpak override --user --env=MANGOHUD=%d --env=MANGOHUD_CONFIGFILE="$HOME/.config/MangoHud/MangoHud.conf" '
              "--filesystem=xdg-config/MangoHud:ro %s" % (overlay_wanted(cfg), app) for app, _v in launchers]
    return " && ".join(steps)


class Daemon:
    POLL = 3
    REFRESH = 60

    def __init__(self):
        self.scanner = Scanner()
        self.boost = Boost()
        self.cfg = load_config()
        self.stamp = None
        self.games_age = None
        self.unknown = set()
        if not overlay_wanted(self.cfg):
            try:
                apply_overlay(self.cfg, fresh=True)
            except OSError:
                pass
        self.tick()

    def write_status(self):
        g = self.boost.game
        try:
            write_file(STATUS, json.dumps({"pid": os.getpid(), "game": g["name"] if g else None,
                                           "id": g["id"] if g else None, "active": self.boost.active if g else []}))
        except OSError:
            pass

    def tick(self):
        try:
            stamp = os.stat(CONFIG).st_mtime_ns
        except OSError:
            stamp = 0
        now = GLib.get_monotonic_time() / 1e6
        changed = stamp != self.stamp
        if changed or self.games_age is None or now - self.games_age > self.REFRESH:
            self.cfg = load_config()
            self.stamp, self.games_age = stamp, now
            games = all_games(self.cfg)
            if games != self.scanner.games:
                self.scanner.set_games(games)
        running = self.scanner.scan() if self.cfg["enabled"] else []
        new = {g["id"] for _p, g in running if g["id"] not in self.scanner.by_id} - self.unknown
        if new:
            self.unknown |= new
            self.scanner.set_games(all_games(self.cfg))
            running = self.scanner.scan()
        running = [(p, g) for p, g in running if game_option(self.cfg, g["id"], "boost")
                   or game_option(self.cfg, g["id"], "overlay")]
        current = self.boost.game
        game = next((g for _p, g in running if current and g["id"] == current["id"]), None) \
            or (running[0][1] if running else None)
        before = (current and current["id"], list(self.boost.active) if current else [])
        if game is None:
            if current or changed:
                self.boost.stop()
                self.overlay(None)
        else:
            if not current or current["id"] != game["id"] or changed:
                cfg = dict(self.cfg)
                if not game_option(cfg, game["id"], "boost"):
                    cfg.update(power=False, dnd=False, gamemode=False)
                self.boost.start(cfg, game)
                self.overlay(game)
            self.boost.update([p for p, g in running if g["id"] == game["id"]])
        after = (self.boost.game and self.boost.game["id"], self.boost.active if self.boost.game else [])
        if before != after or changed:
            self.write_status()
        return True

    def overlay(self, game):
        try:
            apply_overlay(self.cfg, bool(game) and game_option(self.cfg, game["id"], "overlay"))
        except OSError:
            pass


def daemon_running():
    status = read_json(STATUS)
    if not isinstance(status, dict):
        return None
    if "orka-booster" not in read_text("/proc/%s/cmdline" % status.get("pid")):
        return None
    return status


def run_daemon():
    import signal
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    res = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "RequestName",
                        GLib.Variant("(su)", ("org.orkalinux.GameBooster", 4)), None, Gio.DBusCallFlags.NONE, -1, None)
    if res.unpack()[0] != 1:
        return
    daemon = Daemon()
    loop = GLib.MainLoop()
    GLib.timeout_add_seconds(Daemon.POLL, daemon.tick)
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        GLib.unix_signal_add(GLib.PRIORITY_HIGH, sig, loop.quit)
    loop.run()
    daemon.boost.stop()
    daemon.overlay(None)
    try:
        os.remove(STATUS)
    except OSError:
        pass
