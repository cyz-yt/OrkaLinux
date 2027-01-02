#!/bin/bash
set -e
VER=3.3.14-1
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT=/srv/calamares-build

if [ ! -x "$ROOT/usr/bin/cmake" ]; then
	mkdir -p "$ROOT"
	debootstrap --variant=buildd trixie "$ROOT" http://deb.debian.org/debian
	printf 'deb http://deb.debian.org/debian trixie main\ndeb-src http://deb.debian.org/debian trixie main\n' >"$ROOT/etc/apt/sources.list"
	printf '#!/bin/sh\nexit 101\n' >"$ROOT/usr/sbin/policy-rc.d"
	chmod 755 "$ROOT/usr/sbin/policy-rc.d"
	chroot "$ROOT" sh -c 'export DEBIAN_FRONTEND=noninteractive; apt-get update && apt-get install -y --no-install-recommends dpkg-dev python3 && apt-get build-dep -y calamares'
fi

SRC=/root/calamares-${VER%-*}
rm -rf "$ROOT/root/orka" "$ROOT$SRC"
chroot "$ROOT" sh -c "cd /root && apt-get source -qq calamares=$VER"
cp -r "$HERE" "$ROOT/root/orka"
chroot "$ROOT" python3 /root/orka/popraw.py "$SRC"

chroot "$ROOT" sh -c "cmake -S $SRC -B /root/b -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr \
	-DWEBVIEW_FORCE_WEBKIT=1 -DKDE_INSTALL_USE_QT_SYS_PATHS=ON -DBUILD_TESTING=OFF >/root/cmake.log 2>&1 || { tail -20 /root/cmake.log; exit 1; }
	cmake --build /root/b --target calamares_viewmodule_partition -j ${JOBS:-8}"
so="$(find "$ROOT/root/b" -name 'libcalamares_viewmodule_partition.so' | head -1)"
chroot "$ROOT" strip --strip-unneeded -R .comment "${so#"$ROOT"}"
OUT="$HERE/../config/includes.chroot/usr/share/orkalinux"
cp "$so" "$OUT/calamares-partition.so"
echo "$VER" >"$OUT/calamares-partition.version"
ls -la "$OUT"/calamares-partition.*
