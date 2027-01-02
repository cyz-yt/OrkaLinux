# Changelog

Every OrkaLinux version has a name like **B3.1** and a build number, the same idea as in Windows:

- **B3** is a release - a new ISO
- **B3.1** is an update to that release. It comes from the OrkaLinux repository, so you get it with a normal system update and don't need a new ISO. Sometimes there is an ISO with it too, like for B4.1 and B4.2
- The **build number** is release x 1000 + update x 100, plus small fixes on top. B3 is build 3000, B3.1 is build 3100, a fix for B3.1 would be 3101. It only goes up

You can see your version and build in **System Settings > About this System**, in OrkaLinux Hello and in `fastfetch`.

To update: OrkaLinux Center > **Update now**, or `sudo apt update && sudo apt upgrade` in a terminal.

---

## B4.2 "Tidal" - build 4201

One bigger update instead of a few small ones, made after going through the whole system. It comes with a normal update for B3, B3.1, B4, B4.1 and B4.2, and there is a new ISO. Released 2027-01-02.

Sorry for so many updates in a row, and for the bugs in them.

**Fixed**
- **NVIDIA drivers**: the button didn't work with the current Linux kernel. Now GTX 16, RTX 20 and newer cards, also RTX 50, get the driver straight from NVIDIA. GTX 750 to GTX 1080 get the last one that supports them. Older cards stay on the built-in driver, and the Center says so
- If the NVIDIA driver can't be installed, everything goes back to how it was. If it doesn't start, the desktop still opens on the built-in driver. OrkaLinux Center can also repair and remove it
- **Steam** starts without the missing permissions error and sees gamepads. Before, closing that window stopped Steam
- **Orka Game Booster** doesn't freeze when you turn on FPS during a game
- **LibreOffice** looks like the rest of the system. Before, it had a grey, decades-old look
- Music and films open in VLC. Before, FLAC and WebM opened in Firefox. Scripts open in Kate and SVG pictures in Gwenview
- E-books (EPUB and DjVu) open in Okular
- **Update now** waits when Discover is busy with updates, instead of showing an error. A double click doesn't open two terminals
- **Cleanup** really empties the trash, and the Center notices a new kernel also when the system isn't in English

**Look**
- The login and loading screens change together with the theme, and the boot screen too, if you want
- **Window buttons from the theme** can be turned off, so every theme can have the standard ones
- GTK programs from Flathub are dark when your desktop is dark
- Dates on the login screens are written the right way in every language

**Windows programs**
- Double-click an `.exe` and it opens in Bottles. If you don't have Bottles yet, OrkaLinux asks, installs it and gets it ready

**OrkaLinux Backup**
- It checks the free space before every restore point, so it can't fill up the disk
- The last 3 points made before updates stay, and older ones are deleted
- Programs from Flathub are not copied anymore, so the points are smaller
- When you delete the last point, restore points turn off

**OrkaLinux Recovery**
- Before a reset you have 3 seconds to cancel, also after you typed RESET
- **Free up disk space** can delete older restore points
- **Reset desktop settings for a user** brings the default theme back too
- New colours in the menu
- Recovery on the USB stick offers an upgrade also from an older update of the same release, for example from B4.1 to B4.2
- Recovery on the USB stick finds your system again after you used its terminal or the repair menu. Before, it could say there was no OrkaLinux on the computer

**On the new ISO**
- Firefox, LibreOffice and spell checking in all 8 languages of the installer. Before, only in Polish and English
- On an older installation you can add them yourself, for example German: `sudo apt install firefox-l10n-de libreoffice-l10n-de hunspell-de-de`

---

## B4.2 "Tidal" - build 4200

Themes, a button that checks for updates, and a clock that stays right. A normal update for B3, B3.1, B4 and B4.1, and a new ISO. Released 2027-01-01.

**Themes**
- OrkaLinux Appearance > **Themes**: one click changes the colours, the wallpaper, the window buttons and the Orka apps. Your panel stays as it is
  - **Trench** - violet, standard window buttons (default)
  - **Lagoon** - turquoise, round buttons
  - **Coral** - coral, three dots on the left
  - **Basalt** - graphite, square windows and a red close button
- Every theme is dark and light, and you can keep your own wallpaper
- Your accent colour stays when you switch between dark and light. **From theme** brings the theme's colour back

**Updates**
- OrkaLinux Center > Settings: **Check for updates** asks the servers right away, without a password. Before, a new version could show up only the next day. When the list is older than 3 hours, the Center refreshes it by itself
- When an update needs a restart, you get a notification, and the Center shows **Restart the computer**. Small fixes don't ask for it

**Clock**
- The system sets the time over the internet. Before, it never did, so a computer with a weak battery could start with a wrong date
- Next to Windows the clock no longer jumps by an hour or two. Linux now keeps the hardware clock the way Windows does, also on computers that already have both
- The live system on the USB stick doesn't touch the clock

**Login**
- The Terminal login screen asks for the password in your language

**On the new ISO**
- Wi-Fi in the Recovery on the USB stick
- The simpler **Install alongside** step from build 4102, also without internet
- When you start the live system in Polish, the installer opened from the desktop icon is in Polish too. Before, it was in English

---

## B4.1 "Tidal" - build 4102

Wi-Fi in OrkaLinux Recovery and a simpler installer, through the OrkaLinux repository. Released 2027-01-01.

- **Wi-Fi in Recovery**: a new option in the menu with a list of networks. Before, you had to open the terminal and use `nmtui`
- A repair that needs internet asks for the Wi-Fi network by itself when there is no connection
- The password is used only until you restart. Recovery can't read the one saved in KDE, because it is locked with your account
- Without a network the repair goes on after a few seconds, not after half a minute
- The Recovery on the ISO gets the same with the next ISO
- Installer, downloaded by the live system on its own:
  - **Install alongside** is simpler: Windows is picked right away, its name and size are on the bar, sizes are in GB, and you drag one circle
  - It starts from splitting the free space in half. Before, it offered half of the whole drive, so with a drive more than half full the install could fail
  - The countdown before installing next to Windows no longer says that your data will be gone
  - When the Windows drive is encrypted, the message says that Windows 11 often turns this on by itself

---

## B4.1 "Tidal" - build 4101

A fix for OrkaLinux Recovery, through the OrkaLinux repository. The ISO stays the same. Released 2027-01-01.

- **Repair the Linux kernel** works also when `/lib/modules` is gone. Before, systemd opened its emergency mode on the same screen, took the keyboard and closed the Recovery menu
- Recovery keeps a copy of the kernel modules, so it can bring the kernel back without internet. The copy takes no extra space
- The Recovery menu stays open when a disk from `/etc/fstab` is missing or broken
- When the whole kernel package was removed, the repair installs it again, so the kernel keeps getting updates
- The repair brings back `initramfs-tools` and the boot screen before the kernel. Before, apt could install `dracut` instead
- Without internet the repair says so after a few seconds and uses the Recovery copy, instead of waiting for apt for minutes
- The system starts also when the boot screen package (Plymouth) is missing. Before, it stayed on the logo

---

## B4.1 "Tidal" - build 4100

A normal update for B3, B3.1 and B4, and a new ISO with a better installer. Released 2027-01-01.

**In the update**
- **More wallpapers** in OrkaLinux Appearance > Wallpaper: 48 older and extra ones from [orkalinux-wallpapers](https://github.com/cyz-yt/orkalinux-wallpapers), each downloaded with one click and no password. It connects to GitHub only after you open it
- The **Wallpapers** button in OrkaLinux Hello goes there now, not to a website
- OrkaLinux Center > Linux kernel: **Remove old kernels** really removes them, together with their boot menu entry. Before, it could say it was done and leave both. It asks first and shows which ones, and the list refreshes right away

**Installer (only on the new ISO)**
- When OrkaLinux can't be installed next to Windows, the Disk step says why and what to do: BitLocker, Windows that isn't fully shut down, not enough space, or a USB stick started in the wrong mode (BIOS or UEFI)
- It leaves a hibernated Windows alone. The B4 installer could make its partition smaller without a warning, and that could damage files
- Picking systemd-boot next to Windows no longer ends with an error. When the Windows boot partition is too small for it, you get GRUB, with Windows in the menu
- **Replace a partition** warns that the partition is deleted, and tells you when you can use free space instead
- Before it starts, the installer checks for a newer version of itself. You can skip it, and without internet it starts right away
- **Cancel** no longer restarts the computer
- The update notification no longer covers the **Next** button

---

## B4 "Tidal" - build 4000

New ISO, and a normal update for B3 and B3.1. Released 2027-01-01.

**First start**
- After the installation, a short setup lets you pick the dark or light look, the login screen and the boot screen, each with a picture. You can also keep the default look and go straight to the login
- The same setup, with the language, keyboard, Wi-Fi and account steps, greets the new owner after a reset
- It doesn't show up when you update from B3

**Look**
- New default wallpaper **Trench**, plus **Tide**, **Aurora** and **Silk**, each one dark and light
- Four new login screens: **Tide** (default, with a big clock), **Trench**, **Wave** and **Terminal**. Glass and Side panel are still there. All six use the Trench wallpaper. The plain Plasma one is gone from the list, but if you use it, it stays until you pick another
- New loading screen **Fill**, where the logo fills up with water in the middle of the Trench wallpaper, and **Surfacing** as a second choice
- With the light look, the login and loading screens are light too. They follow the desktop, no matter where you switch it
- New boot screens to match: **Fill** (default) and **Surfacing**, where the logo comes up out of the water when the computer starts and sinks when it shuts down
- Six panel layouts: **Plasma** (default), **Archipelago**, **Horizon**, **Harbor**, **Anchor** and **Mast**
- If you update from B3, your panel, login screen and start screen stay the way you set them. OrkaLinux Hello asks once if you want the new look
- With an encrypted disk, the start screen has a proper password field in your language and tells you when the password is wrong
- The OrkaLinux logo is in the text start screen too, and the terminal no longer flashes after you log in
- The kitty window is a bit lower, so it fits above the panel on small screens (new installations)
- The GRUB and systemd-boot menus are in your language
- Ctrl+Alt+T opens kitty on new installations
- OrkaLinux Appearance: a click only picks something. You can open a full screen preview, and nothing changes until you press **Apply**. If a few things need your password, you type it once
- OrkaLinux Appearance marks the layout and wallpaper you use now
- Quick Settings in System Settings switches between OrkaLinux Light and OrkaLinux Dark, not Breeze
- Boot > Messages in Text mode > **Everything** now really shows everything, also what the services write
- Removed the **Bar** and **Dots** boot screens. If you use one of them, it stays until you pick another one
- Removed wallpapers: Deepwave, Deepwave Clear, Caterina-Berger, Undertow, Undertow Clear, Karmelek 1-9, the EC-2 pictures, Boiler K-5 and Nuvole (the KDE one). If you use one of them, it stays on your computer. You can get the OrkaLinux ones from [orkalinux-wallpapers](https://github.com/cyz-yt/orkalinux-wallpapers)

**Orka Game Booster** (new)
- Turns on by itself when a game from Steam, Lutris or Heroic starts, and puts everything back after
- Performance mode, GameMode and do not disturb, each with its own switch
- FPS, usage and temperatures on the screen (MangoHud), for every game or only for some
- You can add your own programs

**Orka Drop** (new)
- Sends files, links and text between your phone and computer. Open it, scan the QR code with the phone, and a page opens in the phone's browser. No app, no account, no internet needed, just the same network
- **Send to phone** in the right-click menu in Dolphin
- Works only while its window is open, with a new address every time. The firewall asks once, and lets in only your home network. The connection isn't encrypted, so use it at home and not on public Wi-Fi

**OrkaLinux Center and Hello**
- Power mode on laptops: power saver, balanced or performance
- **Collect logs** makes one file for a bug report
- OrkaLinux fixes install by themselves, with a switch to turn it off
- Hello tells you when a new version is out and shows what changed
- New **Wallpapers** button in Hello, with the older wallpapers and the pictures from the installer slides
- Every program in **More software** has its icon now (Kdenlive and Thunderbird didn't), and Thunderbird installs again - it has a new name on Flathub
- The Orka apps fit on small laptop screens, also with 125% or 150% scaling, and their icons stay sharp
- Removed the YouTube link from Hello
- Discord updates by itself again. It stopped because Discord changed its download address

**OrkaLinux Recovery**
- Recovery asks for a password before it opens a terminal, changes a password or resets the computer. In OrkaLinux Center > Settings you choose what works without it, each one with its own switch. If you turned on the old switch in B3.1, it stays that way. Recovery on the USB stick never asks, so a forgotten password is still not a problem
- Starts even when `/sbin/init` or the kernel is gone, and brings them back
- Recovery on the USB stick: repair an installed system without starting it
- **Install again, keep my files** - a fresh system with your home folder, users and settings
- It also works with an older version on the disk, for example B3: the USB stick then offers an upgrade to B4
- The USB stick version speaks all 8 languages and uses the language and keyboard of the system it finds
- Recovery starts with the OrkaLinux logo and the startup messages, also from the USB stick
- Reset for selling or giving the computer away, in both Recoveries: it deletes all accounts, files, saved Wi-Fi, installed programs and restore points, and can overwrite the free space. On the next start the new owner gets a setup wizard: language, keyboard, Wi-Fi, account, disk password and the look. If the power goes out, it finishes on the next start
- Installing again is safe to interrupt: the new system is copied next to the old one, and the swap at the end takes seconds. If the power goes out, start Recovery from the USB stick again and it offers to finish the installation or go back to the old system
- A restore point before every big update, if you use OrkaLinux Backup

**Security**
- Encrypted disk together with **systemd-boot**: the installer saved the key to the disk on the EFI partition, which is not encrypted, so the encryption didn't protect anything. New installations ask for the disk password at every start
- If you installed an older version this way, OrkaLinux Center > Settings shows a **Fix it** button. Have your disk password from the installation ready. GRUB (the default) keeps the key on the encrypted disk
- On new installations only root can read the EFI partition, the same as in Debian

**Installer**
- New first page: it shows if the computer is ready, and what to fix if it isn't
- 20 new slides, each with its own picture
- Every step has the new look: a world map for the time zone, cards for the disk options and the bootloader, a clear summary at the end
- Shorter than before: you pick the login and boot screen after the first start, not here
- Slides wait their full time again after you flip one yourself
- **Safe graphics** on the USB stick shows the desktop now, not a black screen. A system installed this way keeps the setting until you install the NVIDIA driver
- A `.deb` file opens in Discover on new installations, not in the archive program
- The computer doesn't go to sleep or dim the screen during the installation
- Starting from the USB stick is about 10 seconds faster
- Every installation step has a readable name in your language, and the log button is gone
- A new system sees the Debian security updates right away. Before, until the first `apt update` it could offer newer versions from backports instead
- No stray messages on a black screen when starting from the USB stick
- With systemd-boot, the unused GRUB packages are really removed now
- No more dead "Linux Boot Manager" entries in the UEFI boot menu after installing again
- Downloads the newest OrkaLinux fixes during the installation when there is internet

## B3.1 "Undertow" - build 3101

Fixes for B3.1, through the OrkaLinux repository. Released 2026-12-20.

- When the computer starts into OrkaLinux Recovery, the text boot shows a big **OrkaLinux Recovery** banner instead of the usual OrkaLinux one
- The Recovery menu fits its window again (long option names no longer go past the frame)
- **Repair the Linux kernel** also brings back `linux-image-amd64`. Without it apt thought the kernel was not needed anymore and `apt autoremove` would have removed it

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
- Runs on Wayland and uses the same screen settings as your desktop (resolution, refresh rate, scale, monitor layout). Set them once in a Wayland session
- The date follows the system language

**OrkaLinux Appearance**
- Boot > **Messages in Text mode**: Quiet (only the OrkaLinux messages), Status (the `[ OK ]` lines) or Everything (full kernel log, for when something breaks)
- Boot > **Boot menu background**: your own picture behind the GRUB menu, or back to black. Works with GRUB, not with systemd-boot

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

## Older versions

B2 "Riptide" and B1 came before the OrkaLinux repository, so they don't get updates. The older ISOs are not available anymore, because bugs from them are fixed now. Please use the newest one.
