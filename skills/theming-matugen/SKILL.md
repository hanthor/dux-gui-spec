---
name: theming-matugen
description: Making an app follow DMS/matugen dynamic Material 3 colors and the session light/dark preference - GTK4 dank-colors.css import, Qt qt6ct/qtengine/KColorScheme, portal color-scheme, QML Theme tokens, Flatpak limits. Use when an app does not recolor with the wallpaper, ignores dark mode, or when adding theme support to a new app.
---

# Skill: dynamic theming (matugen, GTK, Qt, QML)

Pipeline: wallpaper/primary -> `matugen` (via `dms matugen queue`, Theme.qml:1857) ->
role values -> templates in `quickshell/matugen/templates/` -> files under `~/.config`
(token mapping: [../../tokens/color-roles.md](../../tokens/color-roles.md)). DMS skips
whole template groups when the user opts out (Theme.qml:1894 lists `gtk`, `niri`, `qt5ct`, `qt6ct`,
`qtengine`, `kcolorscheme`, terminals, ...).

## Session light/dark first (all apps)
Read `org.freedesktop.appearance color-scheme` from the Settings portal (0 default, 1 dark, 2 light;
Dux Files watches it: desktopsettings/watcher.go:21-22). DMS writes
`org.gnome.desktop.interface color-scheme` through gsettings/dconf (PortalService.qml:156,
Common/GSettings.js). GTK4/libadwaita follows it without code; Qt exposes it as `styleHints.colorScheme` (Qt 6.5+; portal wiring per platform plugin: unverified here).
Niri docs: set `dconf write /org/gnome/desktop/interface/color-scheme '"prefer-dark"'` for Flatpak apps.

## What the Dux docs say (https://duxlabs.dev/docs/dms/application-themes, v2.1)
Generated on each theme change: `~/.config/gtk-{3,4}.0/dank-colors.css`, `~/.config/qt{5,6}ct/colors/matugen.conf`, `~/.config/qtengine/config.json`
(when `QT_QPA_PLATFORMTHEME=qtengine`). Settings > Wallpaper & colors > App theming: **Apply GTK colors** / **Apply Qt colors** once.
- GTK preferred route: install `adw-gtk3`; Apply patches copies in `~/.local/share/themes` and switches `adw-gtk3`/`adw-gtk3-dark` with dark mode.
  Fallback: `@import url("dank-colors.css");` in gtk.css. libadwaita/GTK4: GTK >= 4.22 recolors open apps immediately (DMS toggles reduced-motion to force a re-read); older GTK4 needs restart or `DMS_ENABLE_GTK_REFRESH`. `dms doctor` shows the mode.
- Qt: `QT_QPA_PLATFORMTHEME` = `gtk3` (no packages), `qt6ct` (set it and `QT_QPA_PLATFORMTHEME_QT6`), or `qtengine` (only the first var). Set in `~/.config/environment.d/90-dms.conf`, or `systemctl --user edit dms` (`Environment=`), or niri `environment {}`. **KDE/Plasma: never in environment.d.** Dolphin needs `qt6ct-kde` or qtengine (KColorScheme "Dank Shell (matugen)").
- Flatpak theming: Dux documents only `flatpak override --user --filesystem=xdg-cache/dms:ro <app>` so a sandboxed Dux app can read `dms-colors.json` (dcal docs); host `~/.config/gtk-4.0/dank-colors.css` needs `--filesystem=xdg-config/gtk-4.0:ro` (Flatpak convention, unverified under DMS). Without access, follow the portal `color-scheme` and ship stock Adwaita/Qt colours.

## GTK4 / libadwaita
- DMS writes `~/.config/gtk-4.0/dank-colors.css` (and gtk-3.0) defining libadwaita named colors.
  It becomes active when `gtk.css` contains `@import url("dank-colors.css");` - `quickshell/scripts/gtk.sh:130-183`
  injects it, or symlinks; user-managed gtk.css must import it manually (gtk.sh:162-167).
- App side: use named colors (`@accent_bg_color`, `@window_bg_color`, `@card_bg_color`...), `AdwStyleManager`,
  never hex. Do **not** ship your own `@define-color` overrides of those names.
- libadwaita apps recolor live when the css file changes. GTK3 apps need the gtk-3.0 copy.

## Qt
- Widgets/Quick Controls read the **platform theme**: `QT_QPA_PLATFORMTHEME=qt6ct` (qt6ct plugin; colors from
  `~/.config/qt6ct/colors/matugen.conf`) or DMS's `qtengine` (env var `QT_QPA_PLATFORMTHEME=qtengine`; DMS checks it in
  core/internal/matugen/qtengine.go:16-20 - "Qt never auto-loads a platform theme plugin"). KDE apps use
  `~/.local/share/color-schemes/DankMatugen*.colors` + `kdeglobals`.
- App side: QML uses `SystemPalette` (templates/qt-quick/Main.qml); Widgets use the palette; never `QPalette` literals.
  Set the env var for the **session** (login shell/systemd env), not niri's `environment {}` (niri's does not reach systemd-started apps - Application-Issues.md).

## QML apps inside the Dux runtime
Read `$XDG_CACHE_HOME/dms/dms-colors.json` with `FileView { watchChanges: true }`, fall back to a stock theme
(dux-files Theme.qml:40-56; in Flatpak it honours `HOST_XDG_CACHE_HOME` because the sandbox cache dir differs).
Shell plugins just use `Theme.*`; it updates when the file changes (Theme.qml:2502).

## Flatpak caveats
Sandboxed GTK apps do not see host `~/.config/gtk-4.0/` unless granted (`--filesystem=xdg-config/gtk-4.0:ro`;
Flatpak convention, unverified in this repo). The portal color-scheme works without permissions. Dux Files'
manifest has no gtk grant and instead reads the cache json via `HOST_XDG_CACHE_HOME`, which needs host access
(its `--filesystem=host`). Decide per app: portal-only theming is the sandbox-safe floor.

## Verify
Toggle dark mode (`dconf write ... color-scheme`), change wallpaper in DMS, confirm the app recolors
without restart; run `scripts/lint-app.sh` for literal colors.
