import hmac
import http.server
import ipaddress
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import threading
import urllib.parse

PORTS = range(47800, 47810)
MAX_TEXT = 100_000
CHUNK = 256 * 1024


def addresses():
    try:
        out = subprocess.run(["ip", "-j", "-4", "addr", "show", "up"], capture_output=True, text=True, timeout=5).stdout
        links = json.loads(out or "[]")
    except (OSError, ValueError, subprocess.SubprocessError):
        return []
    found = []
    for link in links:
        name = link.get("ifname", "")
        if not name.startswith(("wl", "en", "eth", "usb")):
            continue
        for info in link.get("addr_info", []):
            ip = info.get("local", "")
            if ip and ipaddress.ip_address(ip).is_private and not ip.startswith("169.254."):
                found.append(ip)
    return found


def safe_name(name):
    name = name.replace("\\", "/").split("/")[-1]
    name = re.sub(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", "", name).strip().lstrip(".")
    base, ext = os.path.splitext(name)
    while len((base + ext).encode("utf-8")) > 200 and base:
        base = base[:-1]
    return (base + ext[:40]) or "file"


class Drop:

    def __init__(self, folder, on_event):
        self.folder = folder
        self.on_event = on_event
        self.new_code()
        self.lock = threading.Lock()
        self.shared = {}
        self.text = ""
        self.texts = {}
        self.page = ""
        self.logo = b""
        self.server = None
        self.port = None

    def new_code(self):
        self.token = secrets.token_urlsafe(9)

    def start(self):
        for port in PORTS:
            try:
                self.server = Server(("0.0.0.0", port), Handler)
            except OSError:
                continue
            self.server.drop = self
            self.port = port
            threading.Thread(target=self.server.serve_forever, daemon=True).start()
            return True
        return False

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    def url(self, ip):
        return "http://%s:%d/%s/" % (ip, self.port, self.token)

    def share(self, path):
        with self.lock:
            if path in self.shared.values():
                return None
            key = secrets.token_hex(6)
            self.shared[key] = path
        return key

    def unshare(self, key):
        with self.lock:
            self.shared.pop(key, None)

    def listing(self):
        with self.lock:
            items = list(self.shared.items())
        files = []
        for key, path in items:
            try:
                files.append({"id": key, "name": os.path.basename(path), "size": os.path.getsize(path)})
            except OSError:
                continue
        return {"files": files, "text": self.text}

    def new_file(self, name):
        os.makedirs(self.folder, exist_ok=True)
        base, ext = os.path.splitext(safe_name(name))
        for n in range(1, 10000):
            path = os.path.join(self.folder, base + (" (%d)" % n if n > 1 else "") + ext)
            part = path + ".part"
            if os.path.lexists(path):
                continue
            try:
                return open(part, "xb"), part, path
            except FileExistsError:
                continue
        raise OSError("too many files")


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"
    request_queue_size = 32

    def handle_error(self, request, client_address):
        pass


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "OrkaDrop"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = 60

    def log_message(self, *args):
        pass

    @property
    def drop(self):
        return self.server.drop

    def answer(self, code, body=b"", kind="text/plain; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.common_headers()
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def common_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' blob:; connect-src 'self'")

    def route(self):
        url = urllib.parse.urlsplit(self.path)
        parts = url.path.split("/", 2)
        given = parts[1] if len(parts) > 1 else ""
        if len(parts) < 3 or not hmac.compare_digest(given.encode(), self.drop.token.encode()):
            return None
        return parts[2], urllib.parse.parse_qs(url.query)

    def refuse(self, code=404):
        self.close_connection = True
        self.answer(code)

    def language(self):
        for item in self.headers.get("Accept-Language", "").split(","):
            code = item.strip()[:2].lower()
            if code in self.drop.texts:
                return code
        return "en"

    def do_GET(self):
        route = self.route()
        if route is None:
            return self.refuse()
        action, args = route
        if action == "":
            lang = self.language()
            texts = json.dumps(dict(self.drop.texts[lang], host=socket.gethostname()), ensure_ascii=False).replace("<", "\\u003c")
            page = self.drop.page.replace("@LANG@", lang).replace("@TEXTS@", texts)
            self.answer(200, page.encode("utf-8"), "text/html; charset=utf-8")
            self.drop.on_event("phone", self.client_address[0])
        elif action == "logo.svg":
            self.answer(200, self.drop.logo, "image/svg+xml")
        elif action == "list":
            self.answer(200, json.dumps(self.drop.listing()).encode("utf-8"), "application/json")
            self.drop.on_event("phone", self.client_address[0])
        elif action == "get":
            self.send_file(args.get("id", [""])[0])
        else:
            self.refuse()

    def send_file(self, key):
        path = self.drop.shared.get(key)
        try:
            source = open(path, "rb") if path else None
        except OSError:
            source = None
        if source is None:
            return self.refuse()
        with source:
            size = os.fstat(source.fileno()).st_size
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(size))
            self.send_header("Content-Disposition",
                             "attachment; filename*=UTF-8''" + urllib.parse.quote(os.path.basename(path), safe=""))
            self.common_headers()
            self.end_headers()
            left = size
            while left > 0:
                data = source.read(min(CHUNK, left))
                if not data:
                    self.close_connection = True
                    return
                self.wfile.write(data)
                left -= len(data)
        self.drop.on_event("sent", key)

    def do_POST(self):
        route = self.route()
        if route is None:
            return self.refuse()
        action, args = route
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.refuse(411)
        if size < 0:
            return self.refuse(400)
        if action == "text":
            if size > MAX_TEXT:
                return self.refuse(413)
            text = self.rfile.read(size).decode("utf-8", "replace").replace("\x00", "").strip()
            if text:
                self.drop.on_event("text", text)
            self.answer(200, b"ok")
        elif action == "file":
            self.receive(args.get("name", ["file"])[0], size)
        else:
            self.refuse()

    def receive(self, name, size):
        drop = self.drop
        try:
            os.makedirs(drop.folder, exist_ok=True)
            if shutil.disk_usage(drop.folder).free < size + 200 * 1024 * 1024:
                drop.on_event("nospace", safe_name(name))
                return self.refuse(507)
            target, part, path = drop.new_file(name)
        except OSError:
            drop.on_event("nospace", safe_name(name))
            return self.refuse(500)
        key = secrets.token_hex(6)
        drop.on_event("begin", (key, os.path.basename(path), size))
        done = 0
        try:
            with target:
                while done < size:
                    data = self.rfile.read(min(CHUNK, size - done))
                    if not data:
                        raise OSError("connection closed")
                    target.write(data)
                    done += len(data)
                    drop.on_event("progress", (key, done))
            try:
                os.link(part, path)
                os.remove(part)
            except FileExistsError:
                again, part2, path = drop.new_file(os.path.basename(path))
                again.close()
                os.replace(part, part2)
                os.rename(part2, path)
            except OSError:
                os.rename(part, path)
        except OSError:
            if os.path.exists(part):
                os.remove(part)
            drop.on_event("failed", key)
            self.close_connection = True
            return
        self.answer(200, b"ok")
        drop.on_event("done", (key, path))
