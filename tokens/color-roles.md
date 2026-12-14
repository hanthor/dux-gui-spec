# Tokens: color roles and the matugen pipeline

DMS themes are Material 3 dynamic color. `matugen` turns a wallpaper (or a
chosen primary) into role values; DMS applies them to (a) its own QML through
`Theme`, (b) other apps through generated files. An app that wants to look
native on a DMS+niri desktop consumes (b) and never invents colors.

## QML roles (`Theme.*`, Theme.qml)

| Group | Tokens |
|-------|--------|
| Accent | `primary`, `onPrimary`, `primaryContainer`, `onPrimaryContainer`, `secondary`, `secondaryContainer`, `onSecondaryContainer`, `tertiary`, `tertiaryContainer`, `inversePrimary` |
| Surface text | `surfaceText`, `onSurface`, `surfaceVariantText`, `onSurfaceVariant` |
| Surface tiers (M3) | `surface`, `surfaceContainerLowest/Low`, `surfaceContainer`, `surfaceContainerHigh/Highest`, `surfaceBright`, `surfaceDim`, `surfaceVariant` |
| DMS elevation roles (DMS >= 1.7) | `hostSurface` (popout/panel), `cardSurface`, `chipSurface`, `chipSurfaceNested`, `floatingWindowSurface` |
| Lines | `outline`, `outlineVariant` |
| Status | `error`, `onError`, `errorContainer`, `warning`, `info`, `success` |
| Bar pill content | `widgetIconColor`, `widgetTextColor`, `widgetActiveIconColor`, `widgetActiveTextColor` (active tokens need DMS 2.2 per upstream skill) |

Pick the elevation role by what the surface sits on: host -> card -> chip ->
nested chip (upstream THEME_REFERENCE.md). Raw `surfaceContainer*` ignores the
user's surface overrides; use it only for swatches. Helpers:
`Theme.withAlpha(c, a)`, `Theme.foregroundColor(base, Theme.isFloatingWindow(root))`.

State-layer opacities (Theme.qml:1132-1135): hover 0.08, focus 0.10, pressed
0.10, drag 0.16. Use `StateLayer` / `Theme.withAlpha(Theme.primary, Theme.stateLayerHover)`.

## What matugen writes for other apps (quickshell/matugen/configs/*.toml)

| Consumer | Output path | Template |
|----------|-------------|----------|
| niri | `~/.config/niri/dms/colors.kdl` (included from config.kdl) | `niri-colors.kdl`: `focus-ring`, `border`, `tab-indicator`, `insert-hint`, `shadow`, `recent-windows highlight` |
| GTK 3/4 | `~/.config/gtk-{3,4}.0/dank-colors.css` (user gtk.css must `@import url("dank-colors.css");`) | `gtk-colors.css`: libadwaita named colors (`accent_bg_color`, `window_bg_color`, `headerbar_bg_color`, `sidebar_bg_color`, `card_bg_color`, ...) |
| Qt 6 | `~/.config/qt6ct/colors/matugen.conf` | `qtct-colors.conf` (requires `QT_QPA_PLATFORMTHEME=qt6ct` or DMS's qtengine path) |
| KDE color scheme | `~/.local/share/color-schemes/DankMatugen{,Light,Dark}.colors` | `*kcolorscheme.colors` |
| terminals/editors | kitty, foot, ghostty, alacritty, wezterm, neovim, zed, emacs, vscode, firefox, ... | per-app templates |

GTK mapping highlights (gtk-colors.css): `accent_bg_color` = M3 `primary`,
`window_bg_color` = `surface_container`, `view_bg_color` = `surface_container_low`,
`sidebar_bg_color`/`card_bg_color` = `surface_container_high`, error = `error`.

Runtime color feed for non-GTK/Qt apps: DMS writes
`$XDG_CACHE_HOME/dms/dms-colors.json` (Theme.qml:25,2502); Dux Files reads it and
falls back to a stock theme when absent (dux-files `quickshell/Common/Theme.qml:49-56`; the stock hex values are not recorded here, see [reference/unverified.md](../reference/unverified.md)).
Dark/light follows `org.freedesktop.appearance color-scheme` (portal) and
`org.gnome.desktop.interface color-scheme` (DMS sets it via gsettings/dconf,
PortalService.qml:156). Details: [../skills/theming-matugen/SKILL.md](../skills/theming-matugen/SKILL.md).

## Do / don't

- Do style through named roles; the same app then follows light/dark and wallpaper changes with no restart (GTK reloads css, QML bindings update).
- Don't branch on "is DMS running"; read the portal color-scheme and degrade to the toolkit default. DMS-specific files are a bonus layer.
- Don't hard-code `#ffffff`/`#000000` for text on surfaces; pair `surface` with `onSurface`. (`scripts/lint-app.sh` flags literals.)
