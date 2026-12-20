# Changelog

Every OrkaLinux version has a name like **B3.1** and a build number, the same idea as in Windows:

- **B3** is a release - a new ISO.
- **B3.1** is an update to that release. It comes from the OrkaLinux repository, so you get it with a normal system update and don't need a new ISO.
- The **build number** is release x 1000 + update x 100, plus small fixes on top. B3 is build 3000, B3.1 is build 3100, a fix for B3.1 would be 3101. It only goes up.

You can see your version and build in **System Settings > About this System**, in OrkaLinux Hello and in `fastfetch`.

To update: OrkaLinux Center > **Update now**, or `sudo apt update && sudo apt upgrade` in a terminal.

---

## B3.1 "Undertow" - build 3101

Fixes for B3.1, through the OrkaLinux repository. Released 2026-12-20.

- When the computer starts into OrkaLinux Recovery, the text boot shows a big **OrkaLinux Recovery** banner instead of the usual OrkaLinux one
- The Recovery menu fits its window again (long option names no longer go past the frame)
- **Repair the Linux kernel** also brings back `linux-image-amd64`. Without it apt thought the kernel was not needed anymore and `apt autoremove` would have removed it.

## B3.1 "Undertow" - build 3100

Update to B3, comes through the OrkaLinux repository. Released 2026-12-20.

**OrkaLinux Recovery**
- Starts with a big OrkaLinux Recovery banner
- Keeps its own copy of the kernel, so it still starts after the system kernel is deleted or broken
- If the kernel is missing, Recovery tells you at the top of the menu and puts the fix first
- New: **Repair the Linux kernel** - brings back missing kernel files, installs the kernel again and updates the boot menu
- New: **Reinstall OrkaLinux apps** - Hello, Center, Appearance, Backup, login and boot screens and wallpapers, in one click
- **Repair startup** now also works on computers that use systemd-boot (it mounts the EFI partition first)
- Shorter menu text, so it fits on small screens

**Login screen**
- Runs on Wayland and uses the same screen settings as your desktop (resolution, refresh rate, scale, monitor layout). Set them once in a Wayland session.
- The date follows the system language

**OrkaLinux Appearance**
- Boot > **Messages in Text mode**: Quiet (only the OrkaLinux messages), Status (the `[ OK ]` lines) or Everything (full kernel log, for when something breaks)
- Boot > **Boot menu background**: your own picture behind the GRUB menu, or back to black. Works with GRUB, not with systemd-boot.

**Other**
- Wallpaper names are translated
- Build number in About this System, Hello and `os-release` (`BUILD_ID`)
- OrkaLinux Hello: Release info shows what's new in the update first

## B3 "Undertow" - build 3000

New ISO. Released 2026-11-27.

- Linux 7.3 from trixie-backports (was 6.12)
- English by default, with a separate **OrkaLinux B3 (Polski)** entry in the boot menu
- New Orka apps: **OrkaLinux Center**, **OrkaLinux Appearance** and **OrkaLinux Backup**
- **OrkaLinux Recovery** in the boot menu
- OrkaLinux updates from its own repository, so fixes arrive without reinstalling
- New installer look, a choice of GRUB or systemd-boot, login screen and boot screen
- New "Undertow" wallpaper, dark and light look, new boot splash
- Firefox straight from Mozilla, kitty terminal, Flathub in Discover and **More software** in Hello
- Firewall on from the first boot, automatic security updates, zram, no telemetry
- OrkaLinux Hello in 8 languages

Full notes: [B3 release](https://github.com/cyz-yt/OrkaLinux/releases/tag/B3)

## Older versions

B2 "Riptide" and B1 are on the [Releases](https://github.com/cyz-yt/OrkaLinux/releases) page.
