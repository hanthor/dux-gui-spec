# Audit: DMS settings window (FloatingWindow app inside the shell)

> **Kind**: shell-native, behaves like a regular window
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d (+ dux-qml-common) · **Audited**: 2026-12-14 · **Toolkit**: Quickshell `FloatingWindow`

## Architecture
```
SettingsModal : DFloatingWindow (Modals/Settings/SettingsModal.qml:14)  -> FloatingWindow (Widgets/DFloatingWindow.qml:8)
├── SettingsSidebar (search, groups)  ├── SettingsContent (pages: Modules/Settings/*Tab.qml, PluginSettingsPage.qml)
├── DWindowHeader / FloatingWindowControls (own chrome only when needed)
└── FileBrowser dialogs (profile image, wallpaper)  :328,349
```

## Key patterns
### Chrome layout depends on who decorates
- **Where**: `SettingsModal.qml:57-63` (`chromeLayout`: "integrated" unless `windowControls.ownDecorations`), `DCommon/Widgets/DWindowHeader.qml:23-25,101-117`, `FloatingWindowControls.qml:12-26`
- **Snippet**: `readonly property bool compositorDecorated: controls !== null && !Host.ownWindowDecorations`
- **Why**: on niri (no title bars) the user chooses `floatingWindowTitleBars` (shell.qml:50); otherwise the window shows its own buttons. Qt cannot re-create xdg-decoration on a mapped window, so the Frameless hint changes apply on next map (FloatingWindowControls.qml:21).

### Size policy
- **Where**: `SettingsModal.qml:242-246`; `WindowFit.js` via `DFloatingWindow.fittedWidth()`
- **Snippet**: `minimumSize: fittedMinimumSize(SettingsMetrics.windowMinWidth, SettingsMetrics.windowMinHeight)` / `implicitWidth: fittedWidth(SettingsMetrics.windowWidth)`
- **Why**: clamps the preferred size to the opening screen so a column or small laptop screen never gets an oversized window.

### Compact mode by width, not by device
- **Where**: `SettingsModal.qml:55` `isCompactMode: width < SettingsMetrics.splitBreakpoint`; sidebar becomes navigation (`SettingsPaneNavigation.qml`)
- **Why**: niri columns resize at will; adapt to width.

### Tiling awareness
- **Where**: `DCommon/Common/Compositor.qml:7-27` (`tiling` from `NIRI_SOCKET`, `HYPRLAND_INSTANCE_SIGNATURE`, `SWAYSOCK`, ... or `XDG_CURRENT_DESKTOP`), `supportsMinimize: !tiling`
- **Why**: hide minimize on tiling WMs.

### Hot-reload-safe window lifetime
- **Where**: `SettingsModal.qml:72-91` (`backingWindowVisible`, delayed show/hide), focus revision guard :293-295

## Vitals
| Property | Value |
|----------|-------|
| title | `I18n.tr("Settings", "settings window title")` (:242) |
| app-id | `dev.duxlabs.shell` (shell.qml pragma AppId, line 7) |
| min size | `SettingsMetrics.windowMinWidth/Height` |
| default visible | false (:246) |

## Novel findings
- A shell's settings app is just an ordinary toplevel: tile, float via rule, focus; no special layer. Window rule for it keys on `dev.duxlabs.shell` (renamed from `com.danklinux.dms`, reference/dux-history.md).
- Sidebar search + hub pages (`SettingsTabs`, `hubHeader`) is the most complete in-repo example of a settings IA for a Quickshell app.

## Unverified
Layout metrics (`SettingsMetrics`) values not extracted.
