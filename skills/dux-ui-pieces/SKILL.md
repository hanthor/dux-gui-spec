---
name: dux-ui-pieces
description: Building the shell-native UI pieces that niri leaves to a shell - bar, dock, popouts, notifications, OSD, lock screen, launcher/spotlight, settings window, toasts - with the layer, keyboard-focus and focus-grab rules each needs. Use when creating or reviewing a bar module, OSD, notification popup, lock UI, launcher or settings panel in QML.
---

# Skill: shell UI pieces (QML)

Each piece: surface type, layer, keyboard mode, source to copy. Layer semantics: [../../tokens/layer-shell.md](../../tokens/layer-shell.md).

| Piece | Surface | Layer / keyboard | Copy from | Notes |
|-------|---------|------------------|-----------|-------|
| Bar / dock | `PanelWindow` per screen | Top / None | Modules/DBar/DBarWindow.qml, Modules/Dock/Dock.qml:46 | exclusive zone; on niri an Overlay-layer bar auto-hides under fullscreen (`hideOnFullscreen`, DBarBody.qml:29); Hyprland-only map hold at DBarWindow.qml:66 |
| Popout from pill | `DPopoutSurface` (`dms:popout`) + `dms:popout-dismiss` click-catcher | Top-Overlay / OnDemand | Widgets/DPopoutSurface.qml:41,54 | closes on outside click |
| Notification popups | one PanelWindow stack, `dms:notification-popup` | Top (Overlay if fullscreen) / None | NotificationPopupManager.qml:53-55 | server in NotificationService.qml:724 |
| OSD (volume, brightness) | `dms:osd` | Overlay / None | Widgets/DOSDSurface.qml:37-43 | auto-hide timer; one OSD manager (Common/OSDManager.qml) |
| Launcher / spotlight | modal host `dms:spotlight` | Overlay / OnDemand | Modals/DLauncherV2/DLauncherV2ModalHost.qml:761 | IPC `launcher`/`spotlight` toggle, bind from niri |
| Launcher provider | plugin of type `launcher` | n/a | dux-plugin-authoring | items `{name, icon, comment, action, categories}` |
| Lock | `WlSessionLock` surfaces | session lock | Modules/Lock/Lock.qml:423 | components/session-lock.md |
| Settings window | `FloatingWindow` (tiles as a normal window) | n/a | Modals/Settings/SettingsModal.qml:14,242 | components/floating-window.md; sidebar+pages, search, compact mode below `splitBreakpoint` |
| Toasts | `dms:toast` | Top | Modules/Toast.qml | `ToastService.showInfo(msg)` |
| Desktop widgets | layer `Background/Bottom`, `dms:desktop-widget:*` | None | Modules/Plugins/DesktopPluginWrapper.qml:83 | edit mode via DesktopWidgetEditor |

## Rules distilled
- Every surface gets a `dms:`-style namespace (so users can blur, shadow or block it from screencasts).
- Anything that must appear above a fullscreen game/video is Overlay; everything else Top or lower.
- Keyboard: None by default; OnDemand for text entry; `Exclusive` only for lock-like modals. a fullscreen window takes keyboard priority over Top surfaces and draws above them; only Overlay is above it (Layer-Shell-Components.md).
- Input regions: popups must not block clicks outside their visible content; use a transparent dismiss layer instead of a full-screen surface when possible.
- Respect user switches: `DMS_*_LAYER` env overrides via `LayerShell.fromEnv`.
- Screens come and go: one `Variants` model over `Quickshell.screens`; surfaces recover (SurfaceRecovery.qml).
- Strings through `I18n.tr`; colors through `Theme`; no hardcoded sizes.
