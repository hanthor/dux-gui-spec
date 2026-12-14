# Audit: qt6ct - Qt platform-theme plugin used for matugen color sync

> **Kind**: regular Qt app + platform plugin (Qt Widgets)
> **Source**: https://github.com/trialuser02/qt6ct @ shallow clone 2026-12-14 · **Audited**: 2026-12-14 · **Toolkit**: Qt 6 Widgets, qmake/cmake

## Architecture
`src/qt6ct` (config app) + `src/qt6ct-qtplugin` (`QPlatformThemePlugin`, key `qt6ct`) + `src/qt6ct-style` (proxy style plugin) + `src/qt6ct-common` (config paths) + `colors/*.conf` palettes.

## Key patterns
### Platform theme, selected by environment
- **Where**: `src/qt6ct-qtplugin/main.cpp:35-52` (`Q_PLUGIN_METADATA(IID "org.qt-project.Qt.QPA.QPlatformThemeFactoryInterface.5.1" ...)`; refuses to load when compiled against a different Qt minor version), `README:31,45-50`
- **Why**: Qt never auto-loads a platform theme; `QT_QPA_PLATFORMTHEME=qt6ct` (+ `QT_QPA_PLATFORM=wayland`) must be exported for the session. Dux docs additionally require `QT_QPA_PLATFORMTHEME_QT6` for qt6ct/gtk3 (docs application-themes).

### File-based config that other tools write
- **Where**: `src/qt6ct-common/qt6ct.cpp:50-65` (`~/.config/qt6ct/qt6ct.conf`, `qt6ct/colors/*.conf`); `src/qt6ct/appearancepage.cpp:109-110,328-329` (`custom_palette`, `color_scheme_path` keys)
- **Why**: Dux's matugen target writes `~/.config/qt6ct/colors/matugen.conf` (`matugen/configs/qt6ct.toml`); the user selects it in qt6ct Appearance (or "Apply Qt colors" in Dux settings). Palette format: `[ColorScheme]` with `active_colors`, `disabled_colors`, `inactive_colors` lists of `#aarrggbb` (colors/airy.conf:1-4).

### Version lock
Plugin must match the Qt minor version (main.cpp:44-49): distro rebuilds on each Qt update; Flatpak apps do not see it at all.

## Vitals
| Property | Value |
|----------|-------|
| app-id/desktop | `src/qt6ct/qt6ct.desktop` |
| Wayland | exports documented in README, no layer-shell |
| Dux alternatives | `gtk3` platform theme (no packages) or `qtengine` (docs) |

## Novel findings
- KDE apps look poor with plain qt6ct; Dux docs recommend `qt6ct-kde` or qtengine for Dolphin.
- It is a Widgets app: no Quick/QML styling; irrelevant for Material QML apps, which use `SystemPalette` or DCommon.

## Unverified
Not built.
