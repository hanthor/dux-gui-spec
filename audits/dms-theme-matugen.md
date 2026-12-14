# Audit: DMS Theme singleton + matugen pipeline

> **Kind**: shell-native (QML + Go)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · **Audited**: 2026-12-14 · **Toolkit**: QML singleton, Go (`core/internal/matugen`), matugen templates

## Architecture
```
Settings/wallpaper -> Theme.qml (1857) -> `dms matugen queue ...` (Go worker)
   -> matugen + quickshell/matugen/{configs,templates}/*  -> files in ~/.config, ~/.local/share, $XDG_CACHE_HOME/dms
   -> dms-colors.json (FileView watch, Theme.qml:2502) -> Theme properties -> every QML binding
```

## Key patterns
### Single token singleton
- **Where**: `quickshell/Common/Theme.qml` (props `primary` :358, `surface` :362, `surfaceContainer` :373, `error` :513; spacing :1276-1281; radius :1143)
- **Why**: the only place hex values live; AGENTS.md rule "QML uses Theme tokens, never hardcoded colors, spacing, or constants".

### Elevation roles instead of raw containers
- **Where**: `Theme.qml` (`hostSurface`, `cardSurface`, `chipSurface`, `chipSurfaceNested`, `floatingWindowSurface`), doc `quickshell/PLUGINS/THEME_REFERENCE.md`
- **Why**: user opacity/foreground overrides apply to roles, not `surfaceContainer*`.

### Queue + debounce through the Go worker
- **Where**: `Theme.qml:1857`, handler `core/internal/server/router.go:78` (`matugen.queue`), `matugen.status` :79
- **Why**: color generation off the UI thread; coalesced requests; shell reloads result when `dms-colors.json` changes (`parseAndLoadColors`, Theme.qml:2506-2526 skips identical text to avoid double rebuilds).

### Per-target opt-out
- **Where**: `Theme.qml:1894-1915` (`skipTemplates`: gtk, niri, qt5ct, qt6ct, qtengine, kcolorscheme, terminals, ...)
- **Why**: user-owned configs stay untouched. App authors: never rely on the files existing.

### niri target
- **Where**: `matugen/configs/niri.toml` -> `~/.config/niri/dms/colors.kdl`; template `matugen/templates/niri-colors.kdl` (focus-ring/border active=`primary`, inactive=`outline`, urgent=`error`; shadow `shadow`+`70` alpha; `recent-windows highlight`)
- **Why**: window borders match the shell with zero compositor patches; header says "Remove `include "dms/colors.kdl"` from your config to override."

### GTK target
- **Where**: `matugen/templates/gtk-colors.css:1-30`, import injection `quickshell/scripts/gtk.sh:130-183`, detection `core/internal/matugen/matugen.go:1470-1489`
- **Why**: libadwaita named colors; surfaces mapped to M3 containers so view < window < sidebar order keeps Adwaita contrast.

### Light/dark auto
- **Where**: `Theme.qml:1849` (mode "smart") and `Theme.qml:2514-2519` (`matugenSmartMode` flips `SessionData.isLightMode`), `Services/PortalService.qml:116,156` writes `color-scheme`
- **Why**: portal-aware apps follow with no code.

## Vitals
| Property | Value |
|----------|-------|
| state/colors file | `$XDG_CACHE_HOME/dms/dms-colors.json` (Theme.qml:25,2502) |
| matugen scheme default | `scheme-tonal-spot` (Theme.qml:1851) |
| state-layer opacities | hover .08, focus .10, pressed .10, drag .16 (:1132-1135) |

## Novel findings
- Roles go beyond M3 (host/card/chip tiers, `widget*` pill colors) and are DMS-specific; apps outside DMS should only rely on standard M3 names and libadwaita/Qt palette roles.
- Config dir layout moved `DankMaterialShell` -> `dms` in v2.0 (reference/dux-history.md).

## Unverified
matugen binary behaviour not executed; Go worker read only.
