---
name: qt-qml-app-on-niri
description: Build or adapt a Qt 6 / Qt Quick or Quickshell-runtime (Dux-style) GUI app for niri and DMS - app-id via desktop file, platform theme and SystemPalette, FloatingWindow vs ApplicationWindow, decorations, portals, Flatpak KDE runtime. Use when making a Qt/QML app native on niri, or choosing between plain Qt Quick and the Dux/Quickshell runtime for an app.
---

# Skill: Qt / QML app on niri

## Three routes
| Route | Pick when | Example |
|-------|-----------|---------|
| **Plain Qt 6 Quick/Widgets** (CMake, `ApplicationWindow`) | normal app, KDE/Qt ecosystem, wants platform-theme integration | templates/qt-quick; qt6ct (Widgets) audit |
| **Quickshell runtime app** (`FloatingWindow` + Go/other daemon over unix socket, `libdux-qt-base`) | wants DCommon M3 widgets, DMS color feed, same look as the Dux suite | Dux Files (audits/dux-files.md) |
| **Standalone Quickshell app** (own copy of components, often Flatpak; kiosk/installer) | outside the shell, own app-id, may own the screen | [standalone-quickshell-apps](../standalone-quickshell-apps/SKILL.md) |

## Plain Qt checklist
1. `QGuiApplication::setDesktopFileName("org.example.App")` == desktop file basename (templates/qt-quick verified: sway `app_id`).
2. `QT_QPA_PLATFORM=wayland` is the default on Wayland; do not force `xcb`. Set `minimumWidth` 480 (the Dux rule; 360 only for a compact single-column app) and `minimumHeight` about 294.
3. Colors: `SystemPalette`/palette roles; session sets `QT_QPA_PLATFORMTHEME` (qt6ct or qtengine) - see theming-matugen.
4. Let the platform plugin decorate; no `FramelessWindowHint` fake bars.
5. Dialogs: parent them (`transientParent`); file dialogs via portal (`QFileDialog`/Qt Quick `FileDialog` use xdg portal when `QT_QPA_PLATFORMTHEME` supports it: unverified per setup).
6. No `QSystemTrayIcon`-only workflows (no tray on niri).
7. Qt 6.4 lacks `loadFromModule` (added 6.5): the template uses the qrc URL.

## Quickshell-runtime app checklist (Dux pattern)
- Root `FloatingWindow` with `title`, `minimumSize`, `visible: true` (dux-files Modules/MainWindow.qml:13,68,74).
- Inject app singletons into DCommon at startup (`DC.Style.theme`, `DC.Host.ownWindowDecorations`... dux-files shell.qml:41; AGENTS.md "shell.qml injects ...").
- Heavy work in a daemon; UI talks over a unix socket with request + subscription streams (AGENTS.md).
- Colors from `dms-colors.json` with stock fallback; honour portal color-scheme.
- Serve portal interfaces if you replace them (FileChooser backend): assets/portal/*.portal + D-Bus service.
- Package with `libdux-qt-base` (Flatpak builds it into `/app/lib/<app>`; see packaging).

## Verify
`QT_QPA_PLATFORM=wayland ./app` under any Wayland compositor (we used headless sway), then `swaymsg -t get_tree`-style app-id check; in niri `niri msg pick-window`.
