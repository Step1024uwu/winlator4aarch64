# Rootlator with Linux Terminal

This branch adds an Android terminal screen to the Winlator-based project.

## What changes

- Adds a Linux Terminal entry to the navigation drawer.
- Uses the Termux terminal-view / terminal-emulator library for a real PTY terminal, keyboard input, scrollback and ANSI rendering.
- Starts a shell inside the app's Winlator RootFS through Magisk su and chroot.
- Keeps the existing Winlator X server, Wine and graphics components unchanged.
- Uses application id com.rootlator, so it can be installed alongside an existing com.winlator build.

## Requirements

- Android 8.0 or newer (the base project already requires API 26).
- Magisk or another working su implementation.
- Grant Rootlator superuser access when Magisk asks.
- Complete the first-run Winlator system-files / RootFS installation before opening the terminal.

The terminal opens the RootFS shipped with this Winlator source, not a separately installed Ubuntu image. The commands and package manager available inside it are whatever that RootFS provides. This branch does not silently replace it with Ubuntu.

If the terminal reports that chroot is missing, the device's root environment must expose a chroot applet through chroot, Toybox or BusyBox.

## Build

The workflow "Build Rootlator with Linux Terminal" checks out the pinned submodules, applies the terminal overlay from patches/, and runs assembleDebug. The resulting APK is published as the rootlator-terminal-debug workflow artifact.

This is a debug build for testing, not a production-signed release.
