# Building OrkaLinux

OrkaLinux is built with Debian's [live-build](https://salsa.debian.org/live-team/live-build). The scripts are made for **Debian 13 (Trixie)**, for example in WSL on Windows.

## Build

In the project folder:

```bash
sudo bash build.sh
```

The finished ISO lands in `out/`, together with `build.log`.

- The build itself runs in `/srv/orkalinux-build` on the Linux disk, because live-build does not work on `/mnt/c`. Set `ORKA_WORK` to use another folder.
- Downloaded packages stay there in a cache, so later builds are faster.
- The first build takes 30 to 90 minutes and downloads about 3 GB of packages. Keep about 20 GB free.
- Files edited on Windows are fine: `build.sh` fixes line endings and file permissions on its own.

## Name and version

Change them only in `orkalinux.conf`. `build.sh` puts these values in place of every `@ORKA_...@` in `config/` (os-release, installer, OrkaLinux Hello, boot menu).

The packages in `config/packages.chroot/` have to be from the same version, `build.sh` stops when they are not.

## What is where

| What | Where |
|---|---|
| Name, version, links | `orkalinux.conf` |
| live-build settings | `auto/config` |
| Installed programs | `config/package-lists/*.list.chroot` |
| GRUB packages on the ISO, for installing offline | `config/package-lists/*.list.binary` |
| Scripts run inside the new system | `config/hooks/normal/` |
| Files copied into the system | `config/includes.chroot/` |
| OrkaLinux packages (apps and look, wallpapers, list of programs, repository key) | `config/packages.chroot/` |
| ISO boot menu | `config/bootloaders/` |
| Themes: colours, window buttons, global themes | `config/includes.chroot/usr/share/color-schemes/`, `usr/share/kwin/decorations/` and `usr/share/plasma/look-and-feel/` in the same folder |
| Installer pages (QML), colours and slides | `config/includes.chroot/etc/calamares/branding/orkalinux/` |
| The Disk step of the installer (C++) | `calamares-dysk/` |
| Script that sets up Calamares, on the ISO and after an installer update | `config/includes.chroot/usr/share/orkalinux/installer-setup` |

## Hooks

| Hook | What it does |
|---|---|
| `0100` | os-release, so the system calls itself OrkaLinux |
| `0110` | English and Polish locales, so both boot menu entries work |
| `0150` | Firefox from Mozilla's repository instead of firefox-esr, no Konqueror |
| `0200` | Discord, from the official .deb package (it is not in Debian); a timer keeps it updated |
| `0250` | Flathub in Discover, icons for More software in Hello |
| `0260` | systemd-boot packages kept on the ISO, for when you pick it in the installer |
| `0300` | Theme (wallpaper, GRUB and login background through desktop-base), Plymouth, Fastfetch |
| `0350` | OrkaLinux Dark as the default look, panel layout, icons, window effects |
| `0400` | Calamares: runs `installer-setup`, which adds the installer pages, steps and the light version |
| `0450` | Firewall and automatic security updates |

## The Disk step

Calamares has no QML version of the partition step, so `calamares-dysk/` changes the original C++ module: cards instead of radio buttons, and a message when it can't install next to Windows (`OrkaWindows.cpp`). The built module is already in `config/includes.chroot/usr/share/orkalinux/`, so you only need this after changing it, or when Debian gets a newer Calamares:

```bash
sudo bash calamares-dysk/build.sh
```

It downloads the Calamares source from Debian into its own folder (`/srv/calamares-build`), applies `popraw.py` and copies the result back. `installer-setup` stops the build when the module was made for another Calamares version. In that case change `VER` in `calamares-dysk/build.sh` and run it again.

## Installer updates

The installer can get fixes without a new ISO. `/usr/bin/orka-install` opens a small window and runs `/usr/sbin/orkalinux-installer-update`, which looks for the `orkalinux-installer` package in the OrkaLinux repository. When it is newer, the script replaces the installer files in the live system and runs `installer-setup` again. apt checks the signature, and when anything goes wrong, the version from the ISO comes back.

- The package is never installed on a real system, only the live system downloads it.
- `/usr/share/orkalinux/installer-version` says which version the ISO has.
- It only accepts a package made for the same Calamares version and the same OrkaLinux release (B4.x).

## Secure Boot

Calamares runs `/usr/sbin/orkalinux-grub-install` instead of `grub-install`. On UEFI it adds `--force-extra-removable`, so the signed shim and GRUB also go to `/EFI/BOOT`. The installed system then starts with Secure Boot on even when the firmware forgets its boot entry. The EFI folder stays `debian`, because Debian's signed GRUB looks for its config there.

## First start and reset

`orkalinux-first-run.service` starts `/usr/sbin/orkalinux-first-run` before the login screen. It opens the setup from `/usr/share/orka-start`. After an installation it only asks about the look. After `/usr/sbin/orkalinux-reset` it also asks for the language, keyboard, Wi-Fi and account, in text mode when the graphics don't work.

## OrkaLinux Recovery

`/usr/sbin/orka-recovery` is a text menu (whiptail) that runs as its own systemd target, `orkalinux-recovery.target`, before the desktop starts. `/etc/grub.d/11_orkalinux-recovery` adds it to the GRUB menu and `/etc/kernel/install.d/91-orkalinux-recovery.install` to systemd-boot. The entry starts `/usr/sbin/orka-recovery-init` first, so Recovery also works when `/sbin/init` is gone. Restore points are made with Timeshift (rsync) through `/usr/sbin/orka-kopia-helper`. Tab 2 (Ctrl+Alt+F2) shows the Recovery log while it works.

On the USB stick it is `/usr/sbin/orka-recovery-live`. It finds the installed system, then either opens the same menu inside it or installs OrkaLinux again next to the old system and swaps them at the end.
