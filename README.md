# JR OS LiTE

### A custom Linux OS built for performance, customization, and Chromebooks.

Welcome to JR OS LiTE!

I originally started this project because I wanted to build an Android farm using Chromebooks, and somehow ended up building a whole operating system.

JR OS LiTE is a Debian-based operating system designed to run on both AMD64 and ARM64 devices. The goal is to make an OS that looks good, runs smoothly, and doesn’t use unnecessary resources.

## Features

- **JR LiTE Mode** — A lightweight desktop for lower-end devices.
- **JDM Mode** — A full GNOME desktop experience.
- **Android on demand** — Android runtime integration currently in development.
- **JR App Center** — Install and manage Linux applications.
- **Firefox** — Integrated web browsing.
- **Graphical installer** — Try JR OS LiTE before installing it.
- **Personalization** — Make the OS look how you want.

## Downloads

| Version | Status |
|---|---|
| x86-64 Developer Preview ISO | Publication on hold — physical boot investigation |
| Build 020 RC1 | In development |
| Obiwan ARM64 IMG | In development |
| Build 021 | Planned |

[View GitHub Releases](https://github.com/richardsonju2011-wq/JR-OS-LiTE/releases)

## Supported devices

JR OS LiTE targets:

- Intel and AMD x86-64 computers.
- Compatible Chromebooks with UEFI firmware.
- Obiwan ARM64 Chromebooks.

Physical hardware compatibility is still being tested. Not every Chromebook is supported yet.

## Current development

We’re currently working on Build 020.

The x86 ISO has passed virtual BIOS and UEFI boot testing, and native EFI installation has also passed qualification.

We’re still fixing Secure Boot and Wayland session switching. Android stays disabled by default while we continue testing it.

The Developer Preview is intended for live testing only. It is NOT the final release.

## What’s coming in Build 021?

Once Build 020 is ready, we’re planning to work on:

- **JR IconKit** — Custom iOS and macOS-inspired icon themes.
- **JR Wallpaper Engine** — Animated wallpapers, depth effects and compatible .tendies imports.
- More personalization options.
- Performance improvements.
- Better Android integration.

## Why am I building this?

I wanted to make something that could actually run well on the hardware I already have instead of buying a bunch of new devices.

What started as an Android farm project turned into something way bigger than I expected.

And we’re not done yet.

## Disclaimer

JR OS LiTE is still in development. Back up your important files and follow the release-specific testing instructions. Experimental builds are not recommended as your main operating system.

## Credits

Built using Debian, Linux, GNOME and other open-source projects.

Thanks to everyone who supports JR OS LiTE and follows its development.

**Made by JR.**

*Started with a farm. Ended up building an OS.*
