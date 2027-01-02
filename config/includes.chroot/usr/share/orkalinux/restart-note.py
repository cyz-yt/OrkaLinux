#!/usr/bin/env python3
"""Powiadomienie "uruchom komputer ponownie" po aktualizacji, która tego potrzebuje.
Odpala je orkalinux-restart.path, gdy pojawi się /run/reboot-required: zostawia go paczka
orkalinux-base i jądro, obojętnie czy aktualizował Discover, Centrum, terminal czy system sam."""
import os
import subprocess
import time

FLAG = "/run/reboot-required"
SEEN = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "orkalinux-restart")
TEXTS = {
    "en": ("Restart the computer", "Updates are installed, but some of them start working only after a restart.",
           "Restart", "Later"),
    "pl": ("Uruchom komputer ponownie", "Aktualizacje są wgrane, ale część z nich zadziała dopiero po restarcie.",
           "Uruchom ponownie", "Później"),
    "de": ("Starte den Computer neu", "Die Updates sind installiert, aber manche wirken erst nach einem Neustart.",
           "Neu starten", "Später"),
    "fr": ("Redémarre l'ordinateur", "Les mises à jour sont installées, mais certaines ne marchent qu'après un redémarrage.",
           "Redémarrer", "Plus tard"),
    "es": ("Reinicia el ordenador", "Las actualizaciones están instaladas, pero algunas solo funcionan tras reiniciar.",
           "Reiniciar", "Más tarde"),
    "it": ("Riavvia il computer", "Gli aggiornamenti sono installati, ma alcuni funzionano solo dopo un riavvio.",
           "Riavvia", "Più tardi"),
    "pt": ("Reinicie o computador", "As atualizações estão instaladas, mas algumas só funcionam depois de reiniciar.",
           "Reiniciar", "Mais tarde"),
    "uk": ("Перезапустіть комп'ютер", "Оновлення встановлено, але частина з них запрацює лише після перезапуску.",
           "Перезапустити", "Пізніше"),
}


def lang():
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        code = os.environ.get(var, "")[:2]
        if code:
            return code if code in TEXTS else "en"
    return "en"


def busy():
    for args in (["-x", "apt|apt-get|dpkg"], ["-f", "/usr/bin/unattended-upgrade( |$)"]):
        if subprocess.run(["pgrep"] + args, stdout=subprocess.DEVNULL).returncode == 0:
            return True
    return False


def main():
    quiet = 0
    for _ in range(1800):
        quiet = 0 if busy() else quiet + 1
        if quiet >= 6:
            break
        time.sleep(1)
    try:
        mark = str(os.stat(FLAG).st_mtime_ns)
    except OSError:
        return
    try:
        with open(SEEN) as f:
            if f.read() == mark:
                return
    except OSError:
        pass
    with open(SEEN, "w") as f:
        f.write(mark)
    title, text, now, later = TEXTS[lang()]
    out = subprocess.run(["notify-send", "-a", "OrkaLinux", "-i", "system-reboot", "-t", "30000",
                          "--action=now=" + now, "--action=later=" + later, title, text],
                         capture_output=True, text=True).stdout
    if out.strip() == "now":
        subprocess.run(["busctl", "--user", "call", "org.kde.LogoutPrompt", "/LogoutPrompt",
                        "org.kde.LogoutPrompt", "promptReboot"])


main()
