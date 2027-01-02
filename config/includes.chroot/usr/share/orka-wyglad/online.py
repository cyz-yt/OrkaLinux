import hashlib
import http.client
import json
import os
import re
import shutil
import tempfile
import urllib.request

URL = os.environ.get("ORKA_WALLPAPERS_URL", "https://raw.githubusercontent.com/cyz-yt/orkalinux-wallpapers/main/")
DATA = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "orka-wyglad")
FOLDER = os.path.join(DATA, "wallpapers")
MARK = ".orka-online"
TEMP = ".orka-tapeta-"
MAX_FILE = 60_000_000

ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}")
FILE = re.compile(r"metadata\.json|contents/images(_dark)?/[0-9]{2,5}x[0-9]{2,5}\.(jpg|jpeg|png|webp)")
SUM = re.compile(r"[0-9a-f]{64}")


class Stopped(Exception):
    pass


def _get(path, limit, step=None):
    request = urllib.request.Request(URL + path, headers={"User-Agent": "OrkaLinux"})
    data = bytearray()
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            while True:
                part = answer.read(65536)
                if not part:
                    return bytes(data)
                data += part
                if len(data) > limit:
                    raise ValueError("za duży plik: " + path)
                if step:
                    step(len(part))
    except http.client.HTTPException as error:
        raise OSError(str(error)) from error


def _checked(path, info, step=None):
    data = _get(path, info["size"], step)
    if hashlib.sha256(data).hexdigest() != info["sha256"]:
        raise ValueError("zła suma: " + path)
    return data


def _good_file(info):
    return isinstance(info["size"], int) and 0 < info["size"] <= MAX_FILE and bool(SUM.fullmatch(info["sha256"]))


def _good(wall, groups):
    try:
        return (bool(ID.fullmatch(wall["id"])) and wall["group"] in groups and bool(wall["name"]["en"])
                and isinstance(wall.get("author", ""), str)
                and wall["preview"]["path"] == "previews/%s.jpg" % wall["id"] and _good_file(wall["preview"])
                and len(wall["files"]) >= 2
                and all(FILE.fullmatch(f["path"]) and _good_file(f) for f in wall["files"]))
    except (KeyError, TypeError, AttributeError):
        return False


def load():
    data = json.loads(_get("index.json", 3_000_000).decode("utf-8"))
    try:
        groups = {g["id"]: g["name"] for g in data["groups"] if ID.fullmatch(g["id"]) and g["name"]["en"]}
        walls = [w for w in data["wallpapers"] if _good(w, groups)]
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("zła lista") from error
    found = [(names, [w for w in walls if w["group"] == gid]) for gid, names in groups.items()]
    return [(names, group) for names, group in found if group]


def name_of(names, lang):
    return str(names.get(lang) or names["en"])


def size_of(wall):
    return sum(f["size"] for f in wall["files"])


def preview(wall):
    target = os.path.join(CACHE, "%s-%s.jpg" % (wall["id"], wall["preview"]["sha256"][:12]))
    if not os.path.exists(target):
        data = _checked(wall["preview"]["path"], wall["preview"])
        os.makedirs(CACHE, exist_ok=True)
        with open(target + ".new", "wb") as f:
            f.write(data)
        os.replace(target + ".new", target)
    return target


def place(wall):
    for folder in (FOLDER, "/usr/share/wallpapers"):
        path = os.path.join(folder, wall["id"])
        if os.path.isdir(os.path.join(path, "contents")):
            return os.path.realpath(path)
    return None


def removable(path):
    return (os.path.dirname(path) == os.path.realpath(FOLDER) and not os.path.islink(path)
            and os.path.isfile(os.path.join(path, MARK)))


def clean_temp():
    try:
        names = os.listdir(DATA)
    except OSError:
        return
    for name in names:
        if name.startswith(TEMP):
            shutil.rmtree(os.path.join(DATA, name), ignore_errors=True)


def download(wall, progress, stopped):
    target = os.path.join(FOLDER, wall["id"])
    if os.path.lexists(target):
        raise FileExistsError(target)
    os.makedirs(FOLDER, exist_ok=True)
    total, done = size_of(wall), 0

    def step(count):
        nonlocal done
        if stopped():
            raise Stopped
        done += count
        progress(min(1.0, done / total))

    temp = tempfile.mkdtemp(prefix=TEMP, dir=DATA)
    try:
        for info in wall["files"]:
            data = _checked("%s/%s/%s" % (wall["group"], wall["id"], info["path"]), info, step)
            path = os.path.join(temp, info["path"])
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
        with open(os.path.join(temp, MARK), "w", encoding="utf-8") as f:
            f.write(URL + "\n")
        os.chmod(temp, 0o755)
        os.rename(temp, target)
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    return os.path.realpath(target)


def remove(path):
    if not removable(path):
        raise PermissionError(path)
    shutil.rmtree(path)
