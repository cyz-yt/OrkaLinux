#!/bin/bash
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
WORK="${ORKA_WORK:-/srv/orkalinux-build}"   # dysk Linuksa – live-build nie działa na /mnt/c
OUT="${ORKA_OUT:-$SRC/out}"

if [ "$(id -u)" -ne 0 ]; then
	echo "Uruchom przez sudo: sudo bash $0" >&2
	exit 1
fi

. <(sed 's/\r$//' "$SRC/orkalinux.conf")
echo ">> Buduję $ORKA_NAME $ORKA_VERSION ($ORKA_CODENAME)"

. /etc/os-release
if [ "${VERSION_CODENAME:-}" != trixie ]; then
	echo "Uwaga: budowanie jest przygotowane pod Debiana 13 (trixie), a masz: $PRETTY_NAME" >&2
fi
missing=""
for p in live-build apt-utils rsync curl gnupg; do
	dpkg -s "$p" >/dev/null 2>&1 || missing="$missing $p"
done
if [ -n "$missing" ]; then
	echo ">> Instaluję:$missing"
	apt-get update
	apt-get install -y $missing
fi

if [ ! -s "$SRC/config/includes.chroot/usr/share/orkalinux/installer-version" ] ||
	! ls "$SRC/config/packages.chroot/orkalinux-base_${ORKA_VERSION_ID}."*.deb >/dev/null 2>&1 ||
	! ls "$SRC/config/packages.chroot/orkalinux-desktop_"*.deb >/dev/null 2>&1; then
	echo "Brak paczek OrkaLinux $ORKA_VERSION w config/packages.chroot." >&2
	echo "Najpierw zbuduj paczki: publish-repo.ps1 -Test (tylko lokalnie) albo bez -Test (publikuje)." >&2
	exit 1
fi

mkdir -p "$WORK"
cd "$WORK"
if [ -d .build ]; then
	lb clean
fi
rsync -a --delete --chown=root:root --chmod=D755,F644 "$SRC/auto/" auto/
rsync -a --delete --chown=root:root --chmod=D755,F644 "$SRC/config/" config/
install -m 644 "$SRC/orkalinux.conf" orkalinux.conf

{ grep -rlIZ $'\r' auto config orkalinux.conf || true; } | xargs -0 -r sed -i 's/\r$//'
chmod 755 auto/* config/hooks/normal/*.hook.chroot \
	config/includes.chroot/usr/share/orkalinux-hello/orkalinux-hello.py \
	config/includes.chroot/usr/share/orka-*/*.py \
	config/includes.chroot/usr/share/orkalinux/use-systemd-boot \
	config/includes.chroot/usr/share/orkalinux/calamares-sources-final \
	config/includes.chroot/usr/share/orkalinux/calamares-online-update \
	config/includes.chroot/usr/share/orkalinux/installer-setup \
	config/includes.chroot/usr/share/orkalinux/installer-check.py \
	config/includes.chroot/usr/sbin/* \
	config/includes.chroot/usr/bin/orka-install \
	config/includes.chroot/usr/bin/orka-exe \
	config/includes.chroot/etc/initramfs-tools/scripts/init-top/* \
	config/includes.chroot/etc/initramfs-tools/scripts/init-bottom/* \
	config/includes.chroot/etc/initramfs-tools/hooks/* \
	config/includes.chroot/etc/grub.d/06_orkalinux-background \
	config/includes.chroot/etc/grub.d/11_orkalinux-recovery \
	config/includes.chroot/etc/grub.d/31_orkalinux-firmware \
	config/includes.chroot/usr/share/orkalinux/grub-lang/gettext \
	config/includes.chroot/usr/lib/systemd/system-shutdown/orkalinux-goodbye \
	config/includes.chroot/usr/lib/systemd/user-environment-generators/* \
	config/includes.chroot/etc/kernel/install.d/91-orkalinux-recovery.install \
	config/includes.chroot/etc/kernel/postinst.d/zx-orkalinux-recovery \
	config/includes.chroot/etc/initramfs/post-update.d/orkalinux-recovery \
	config/includes.chroot/usr/lib/live/config/*
{ grep -rlIZ '@ORKA_' config || true; } | xargs -0 -r sed -i \
	-e "s|@ORKA_NAME@|$ORKA_NAME|g" \
	-e "s|@ORKA_VERSION@|$ORKA_VERSION|g" \
	-e "s|@ORKA_VERSION_ID@|$ORKA_VERSION_ID|g" \
	-e "s|@ORKA_BUILD@|$ORKA_BUILD|g" \
	-e "s|@ORKA_CODENAME@|$ORKA_CODENAME|g" \
	-e "s|@ORKA_URL@|$ORKA_URL|g" \
	-e "s|@ORKA_DISCORD@|$ORKA_DISCORD|g"

MOZILLA_FPR=35BAA0B33E9EB396F59CA838C0BA5CE6DC6315A3
key=config/includes.chroot/etc/apt/keyrings/packages.mozilla.org.asc
mkdir -p "$(dirname "$key")"
curl -fsSL --retry 3 -o "$key" https://packages.mozilla.org/apt/repo-signing-key.gpg
gpghome="$(mktemp -d)"
fpr="$(gpg --homedir "$gpghome" --show-keys --with-colons "$key" | awk -F: '$1 == "fpr" { print $10; exit }')"
rm -rf "$gpghome"
if [ "$fpr" != "$MOZILLA_FPR" ]; then
	echo "Klucz Mozilli ma zły odcisk palca: '$fpr' (oczekiwany $MOZILLA_FPR) – przerywam" >&2
	exit 1
fi
chmod 644 "$key"

lb config
lb build 2>&1 | tee build.log

mkdir -p "$OUT"
iso="$(ls -t ./*.iso | head -n 1)"
cp -v "$iso" "$OUT/"
cp build.log "$OUT/build.log"
echo ">> Gotowe: $OUT/$(basename "$iso")"
