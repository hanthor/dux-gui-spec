---
name: dux-gui
description: Build, audit and fix GUI for Dux Shell (formerly DankMaterialShell, "DMS") on the niri compositor - Dux plugins, bar widgets, themes, settings panels, launcher providers, OSD/lock/notification UI in Quickshell QML, plus GTK4, Qt/QML and Rust apps that look right and behave well under Dux. Use when the user mentions Dux, DMS, dux-shell, Quickshell shell plugins, matugen theming, layer-shell panels, or asks for an app that fits a niri desktop.
---

# Dux GUI - Router

Dux = the GUI layer (Quickshell QML + Go backend). niri = the compositor underneath (no GUI/HIG of its own).
Read ONLY the one or two files your task needs. Do not read INDEX.md unless routing fails.

## Route by task

| Your task | Read this |
|-----------|-----------|
| New thing end-to-end (plugin, GTK4, Qt/QML, Rust lanes) | `QUICKSTART.md` |
| Dux plugin / bar widget / launcher provider / desktop widget / dash card | `skills/dux-plugin-authoring/SKILL.md` |
| Dux theme (colors, light/dark, registry) | `skills/dux-theme-authoring/SKILL.md` |
| Settings page for a plugin or Dux itself | `skills/dux-settings-panels/SKILL.md` |
| Publish a plugin/theme | `skills/dux-registry-publishing/SKILL.md` |
| Bar, popout, OSD, notifications, lock, launcher, settings window | `skills/dux-ui-pieces/SKILL.md` |
| Make a new app look and feel like the Dux core apps (measured numbers, checklist) | `skills/dux-look-and-feel/SKILL.md` |
| Does my app/plugin feel native? (audit + fix loop) | `skills/dux-audit/SKILL.md` (quick pass: `scripts/lint-app.sh <dir>`) |
| What "native" means here | `skills/dux-native-ness/SKILL.md` |
| GTK4/libadwaita app | `skills/gtk4-app-on-niri/SKILL.md` |
| Qt / QML / Quickshell-runtime app | `skills/qt-qml-app-on-niri/SKILL.md` |
| Kiosk / installer / standalone Quickshell app outside the shell | `skills/standalone-quickshell-apps/SKILL.md` |
| Rust layer-shell client | `skills/rust-layer-shell-client/SKILL.md` |
| Layer, anchors, keyboard focus, namespace | `skills/layer-shell-surfaces/SKILL.md` |
| Window rules, app-id, include files | `skills/niri-window-rules/SKILL.md` |
| Titlebars, CSD vs SSD, corners | `skills/decorations-csd-ssd/SKILL.md` |
| Colors follow wallpaper / dark mode (GTK, Qt) | `skills/theming-matugen/SKILL.md` |
| Portals, notifications, global shortcuts, autostart | `skills/portals-integration/SKILL.md` |
| niri state (workspaces, windows) in a plugin/tool | `skills/niri-ipc-integration/SKILL.md` |
| Quickshell fundamentals | `skills/quickshell-basics/SKILL.md` |
| Flatpak, distro, Nix, registry packaging | `skills/packaging/SKILL.md` |

## Route by lookup

| You need | Read this |
|----------|-----------|
| Spacing, font, icon, radius, motion, elevation values (exact, with the supplying `Theme` property) | `tokens/design-tokens.md` (short form: `tokens/spacing-type-radius.md`) |
| Color roles, matugen outputs | `tokens/color-roles.md` |
| Layer-shell values, `dms:` namespaces | `tokens/layer-shell.md` |
| A widget/component's props | `components/<name>.md` |
| Valid icon name | `reference/material-symbols-names.txt` (`scripts/check-icons.sh`) |
| Dux/DMS rename history | `reference/dux-history.md` |
| IPC (`dms ipc`, socket, niri) | `reference/dms-ipc.md`, `reference/niri-concepts.md` |
| Quickshell API facts | `reference/quickshell-api.md` |
| What is NOT verified / what was resolved | `reference/unverified.md`, `reference/open-questions.md` |
| How the core apps (bar, launcher, control center, notifications, OSD, lock, settings, Files) are built | `reference/core-app-conventions.md`, `reference/core-apps/<app>.md` |
| "How does real artifact X do Y?" | `audits/<name>.md` (list in INDEX.md) |
| Starting files | `templates/<lane>/` |

## Non-negotiable defaults

- QML: `Theme.*` tokens only (no hex, no pixel literals); `I18n.tr`/`I18n.trFor("<pluginId>", ...)`; D* widgets from `qs.DCommon.Widgets`, never deprecated `Dank*`.
- Every layer surface gets a namespace `<project>:<surface>`; Top for chrome, Overlay to beat fullscreen, keyboard `None` unless typing.
- Apps: app-id == reverse-DNS desktop file name; usable at 480 px wide (the rule: Dux core apps measure 480-500; 360 is only the narrowest the platform supports, for compact single-column apps; reference/core-app-conventions.md); no tray dependence; portals for dialogs; named colors only.
- Validate before claiming done: `scripts/validate-plugin.py`, `scripts/validate-theme.py`, `scripts/lint-app.sh`, `scripts/check-icons.sh`.
- Say "unverified" for anything not read in source or docs.
