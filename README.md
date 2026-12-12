# NatsukiArch Linux

>_&lt;

Development build for x86_64. This branch is experimental. Use a disposable VM with a blank virtual disk only. See the UEFI test results for each build. Real hardware remains unverified.

[ISO workflow and logs](https://github.com/clove-fur/NatsukiArch---DDLC/actions/workflows/iso.yml)

## Build and verification

The workflow runs on pushes and manual dispatch. The candidate artifact contains the ISO, SHA256SUMS and the installed package inventory. An artifact can exist before boot testing finishes. Check the commit and the separate UEFI step. On a disposable Linux build VM with Docker and ample free space, from a clean checkout run

```bash
mkdir out
docker run --rm --privileged -v "$PWD:/src:ro" -v "$PWD/out:/out" -w /src archlinux:base bash scripts/build
(cd out && sha256sum -c SHA256SUMS)

```

The build container requires mount privileges. Use a trusted checkout on an isolated runner. The hosted VM test uses OVMF, a fresh 48 GiB qcow2 disk and no network. It controls Calamares via QEMU, tests the Full profile with ext4 and reboots with the ISO removed. The test only runs on a GitHub-hosted runner. Inspect the boot-log captures for results. Hardware and other profiles need separate tests. Arch packages and the container roll forward, so this is not bit-for-bit reproducible. Calamares 3.4.2 is pinned by SHA-256. No AUR scripts are executed.

## Layout

- scripts/build installs build dependencies and starts tests.
- scripts/calamares verifies and compiles the installer from its upstream source.
- scripts/profile extends Archiso releng and creates an independent offline target with pacstrap. The target has its own user database. Live autologin and installer sudo rules are live-only.
- installer/ contains the launchers, recovery session, service units and Calamares configuration.
- desktop/app.py runs companion, settings, control, store, marketplace, diagnostics, welcome or firstboot. The companion has its own process lock. Plasma is the current stable repository version.
- desktop/engine.py manages offline interactions, diary, friendship and mood. desktop/monitor.py contains optional probes. Data remains in the user's XDG data directory under natsuki. Disabling diary recording preserves the current mood and friendship score. Exported JSON contains diary text.
- assets/index.json lists the original 66 sprites and two PNGs with SHA-256 hashes, alpha flags and dimensions. Retain the supplied artwork's original rights and attribution. Redistribution permission has not been independently verified.
- tests/config checks shell syntax and YAML structure. tests/check.py verifies checksums, image decoding, offline interactions, database persistence and Qt windows.

## Local desktop checks

Use Python with PySide6, psutil, PyYAML and a Qt WebP plugin. Run from the repository root.

```bash
bash tests/config
QT_QPA_PLATFORM=offscreen python tests/check.py
python desktop/app.py settings
python desktop/app.py companion
```

Right-click the character for interactions and settings. Click to wake. The tray menu can restore visibility. Diary records are local. Voice, application awareness, media detection and system checks start disabled. Media announcements can expose a title on screen or through speakers when enabled. The store uses the local Pacman catalogue, checkupdates on demand and a visible Konsole transaction with sudo and Pacman's confirmation. Check the proposed package list carefully.

## VM acceptance checklist

1. Attach the ISO to an isolated UEFI VM with 6 GiB RAM and an empty 48 GiB virtual disk. Disable networking for the first pass. Do not attach host drives.
2. Check autologin, display scaling, tray visibility, both outfits, sleep/wake, Settings restart, sound, Konsole and Fastfetch. Verify journal edits, deletion and export.
3. Launch Install NatsukiArch. Select the profile and outfit. Verify the target disk is virtual and empty. Test ordinary ext4 with an EFI system partition first. Encryption and unusual partition layouts have not been validated.
4. Remove the ISO and reboot twice. Verify the chosen hostname and outfit, sudo prompts, firewall, network, boot menu, first-run dismissal and persistence. Check there is no live account or installer privilege on the target.
5. Log into the separate Openbox recovery session. Inspect disks, boot records and logs. Test networking and a user-initiated package transaction in a VM snapshot. Repeat for Minimal and Custom.

## Known gaps

The Marketplace currently browses bundled packs only. Remote pack distribution, full theme management, advanced personality controls, automatic driver selection beyond kernel/firmware/Mesa, automated recovery repairs and independent installation tests remain open. The lower-window option is a window hint. Wayland placement, transparency, tray behaviour, full-screen handling, Sixel rendering and boot animation require real-session tests. The desktop uses English text and an editable Amsterdam timezone default. No automatic update polling is implemented.

## Afterglow desktop

The build renders a 4K Afterglow illustration and retains Petal Hour in Settings > Appearance. Both the live and installed systems have a Plymouth splash. The installed GRUB menu has its own theme. The shared wallpaper, SDDM, lock screen, Papirus-based Petal icons, Inter typography and KDE color scheme apply to new accounts. The panel and wallpaper are set once per user. Reapply them with the following command only if you want to reset the panel launchers and background.

```bash
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat /opt/natsuki/layout.js)"
```

Open Natsuki AI Chat from the launcher, Settings, Control Center or companion menu. Offline responses are scripted. Selecting OpenAI requires a separate API key and a model available to that key. API usage may be billed. Only the current message and fixed character instructions go to the Responses API with store disabled. The key stays in the chat window until cleared or closed. The app does not send files, diary entries or monitoring information.

On the live USB, open Install NatsukiArch from the desktop or Control Center. The launcher verifies the SHA-256 of /opt/natsuki-image/root.sfs before Calamares opens. The file is inside the live filesystem, independent of the USB mount path. The native unpackfsc module extracts directly to the selected target. The created user has sudo access and direct root login is disabled. If startup fails, review ~/.local/state/natsuki/launcher.log and installer.log. Redact personal information before sharing logs. The test workflow attempts an installer launch only in the specially marked QEMU test machine. Its framebuffer and serial log are CI artifacts. No user desktop is captured by the companion.
