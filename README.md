# OrkaLinux

A Linux distribution built on **Debian 13 (Trixie)** with the **KDE Plasma 6** desktop. It boots straight into a ready-to-use system: a browser, an office suite, a media player and Discord are already there, and a welcome app shows you around. Try it live from a USB stick, then install it with a few clicks.

![OrkaLinux desktop with the OrkaLinux Hello welcome app](screenshots/01-desktop.png)

**[Download the latest version](https://github.com/cyz-yt/OrkaLinux/releases/latest)** · [Website](https://cyzs-retroweb.rf.gd/orkalinux.php) · [Discord](https://discord.gg/JkC9P6ebN2) · [YouTube](https://www.youtube.com/@_inc0gnit0)

Current version: **B4.2 "Tidal"**, build 4201 (beta) - see the [changelog](CHANGELOG.md)

## What's inside

- **Debian 13 (Trixie)** with Linux 7.3 from backports, so it gets Debian's security updates
- **KDE Plasma 6.3**, Wayland or X11 session, six panel layouts, four themes, each one dark and light
- **Firefox** (straight from Mozilla), **LibreOffice**, **VLC**, **Discord** (updates itself), **Fastfetch** and the **kitty** terminal
- KDE apps: Dolphin, Kate, Ark, Gwenview, Okular, Spectacle, KCalc, Partition Manager, System Monitor
- **Discover** with Flathub, plus **More software** in OrkaLinux Hello - Steam, OBS, GIMP and more in one click
- Windows programs: double-click an `.exe` and it opens in Bottles
- Orka apps:
  - **OrkaLinux Center** - NVIDIA drivers (GTX 750 and newer), Linux kernel, cleanup, updates, firewall
  - **OrkaLinux Appearance** - themes, panel layout, colours, wallpaper, effects, login screen, loading and boot screen
  - **OrkaLinux Backup** - restore points, made by hand or on a schedule
  - **Orka Game Booster** - turns on with your game, can show FPS, and puts everything back after
  - **Orka Drop** - sends files between your phone and computer over Wi-Fi, you just scan a code
- **OrkaLinux Recovery** - a repair mode in the boot menu, like the one on Windows
- OrkaLinux updates come from its own repository, so fixes arrive without reinstalling. When one needs a restart, you get a notification
- **OrkaLinux Hello**, a welcome app in 8 languages
- **Calamares** installer, which works without an internet connection, with a choice of GRUB or systemd-boot. With a connection, it gets its own fixes before it starts
- Starts on UEFI computers with **Secure Boot turned on**, and on older BIOS computers

The system is in **English** by default. Pick **OrkaLinux B4.2 (Polski)** in the boot menu for Polish. The installer lets you set the system language, and Hello, the installer and the Orka apps follow it.

### Privacy and speed

- No telemetry - the system sends nothing about you and there is no account to create
- Firefox has telemetry and Mozilla studies turned off
- The firewall (ufw) is on from the first boot
- Debian and OrkaLinux fixes install on their own (you can turn this off in OrkaLinux Center)
- The clock sets itself over the internet, from Debian's time servers. It sends nothing about you
- zram instead of slow swap on disk, so older computers stutter less

### OrkaLinux Recovery

When something breaks, you don't have to reinstall right away. OrkaLinux Recovery is a separate entry in the boot menu and starts even when the desktop won't. It can:

- restore the system from a restore point (files in your home folder stay)
- repair software after an interrupted update
- repair startup (GRUB or systemd-boot)
- free up disk space
- reset the desktop look
- connect to Wi-Fi when a repair needs the internet
- remove the NVIDIA driver when it leaves you with a black screen
- change a password, open a terminal or reset the computer. It asks for your password first, and in OrkaLinux Center you choose what works without it
- reset the computer before you sell it or give it away: everything of yours is deleted, and the new owner gets a welcome screen. You can still cancel in the last 3 seconds

It is on the USB stick too (**OrkaLinux Recovery** in the boot menu). From there it can also repair a system that does not start at all, or install OrkaLinux again and keep your files.

You can also get there from OrkaLinux Center, and the Restore button in OrkaLinux Backup restarts the computer and restores the system right there.

## Screenshots

| | |
|---|---|
| ![Login screen](screenshots/02-login.png) | ![OrkaLinux Center](screenshots/03-center.png) |
| The login screen | OrkaLinux Center |
| ![Installer](screenshots/04-installer.png) | ![OrkaLinux Recovery](screenshots/05-recovery.png) |
| The installer: click your city on the map | OrkaLinux Recovery |

## Installing

The ISO is about 3.4 GB. GitHub only allows files up to 2 GB, so the download comes in two parts that you join back into one file.

**1. Download** both parts and `SHA256SUMS.txt` from [Releases](https://github.com/cyz-yt/OrkaLinux/releases/latest).

**2. Join the parts.** Put them in one folder, then:

- Windows, with [7-Zip](https://www.7-zip.org/): right-click the `.001` file, then **7-Zip > Combine files**.
- Windows, without 7-Zip: open Command Prompt in that folder and run

  ```
  copy /b OrkaLinux-B4.2-amd64.hybrid.iso.001 + OrkaLinux-B4.2-amd64.hybrid.iso.002 OrkaLinux-B4.2-amd64.hybrid.iso
  ```

- Linux:

  ```
  cat OrkaLinux-B4.2-amd64.hybrid.iso.001 OrkaLinux-B4.2-amd64.hybrid.iso.002 > OrkaLinux-B4.2-amd64.hybrid.iso
  ```

**3. Check the file.** The SHA-256 must match the one in `SHA256SUMS.txt`.

- Windows (PowerShell): `Get-FileHash OrkaLinux-B4.2-amd64.hybrid.iso`
- Linux: `sha256sum -c SHA256SUMS.txt --ignore-missing`

**4. Write it to a USB stick** (8 GB or bigger) with [Rufus](https://rufus.ie/), [balenaEtcher](https://etcher.balena.io/) or [Ventoy](https://www.ventoy.net/). If Rufus asks, pick **DD Image** mode.

**5. Boot from the stick** and choose **OrkaLinux B4.2 (English)** or **OrkaLinux B4.2 (Polski)**. Everything works without touching your disk. When you are ready, double-click **Install OrkaLinux** on the desktop, or use the same button in OrkaLinux Hello.

### Next to Windows

The installer can shrink Windows and put OrkaLinux next to it. Copy your important files somewhere safe first, then in Windows:

1. Turn off **Device encryption** or **BitLocker**, and wait until it finishes decrypting. Windows 11 often turns it on by itself, so check even if you never did. A locked drive can't be made smaller.
2. Leave at least 20 GB free on the Windows drive.
3. Hold **Shift** and click **Shut down**. A normal shutdown leaves Windows asleep (Fast startup).

Start the USB stick in the same mode as Windows, usually the entry with **UEFI** in its name, and pick **Install alongside** in the Disk step. Windows is already selected, you just drag the circle to split the space. If you don't see this option, the installer tells you why and what to do. Later you choose the system in the boot menu.

**Requirements:** a 64-bit PC (x86-64), 4 GB of RAM and 20 GB of disk space (40 GB if you want restore points).

## Building it yourself

The whole system is described by the files in this repository and built with Debian's `live-build`. See [BUILDING.md](BUILDING.md).

## Beta

OrkaLinux is a beta. If something does not work, tell me on [Discord](https://discord.gg/JkC9P6ebN2).

## Credits

- [Debian](https://www.debian.org/), [KDE](https://kde.org/), [Calamares](https://calamares.io/), [Timeshift](https://github.com/linuxmint/timeshift) and [live-build](https://salsa.debian.org/live-team/live-build)
- Wallpapers from older versions, now in [orkalinux-wallpapers](https://github.com/cyz-yt/orkalinux-wallpapers):
  - mily_: the Karmelek wallpapers (Karmelek is a cat)
  - UrbeQX: drone photos of EC-2
  - Caterina Berger: the photo of a night sky

## More from the same author

- [OrkaPlayer](https://github.com/cyz-yt/OrkaPlayer): a media player with lyrics that sing along, karaoke, radio, TV and podcasts.
- [OrkaNote](https://github.com/cyz-yt/OrkaNote): a Notepad for Windows with tabs that come back, colours for code, Run (F9) for scripts and a dark theme.
- [OrkaPaint](https://github.com/cyz-yt/OrkaPaint): a drawing program for Windows - a bit more than plain Paint, with layers, selections and effects.
- [cyz's ISO Creator](https://github.com/cyz-yt/cyzs-ISO-Creator): makes an ISO file from a folder - for getting documents into a virtual machine without VMware Tools.
- [cyz's LAN Drop](https://github.com/cyz-yt/cyzs-LAN-Drop): sends files, folders and text to another computer on the same network with a 4-digit code, or to a phone with a QR code. Nothing goes through the internet.
