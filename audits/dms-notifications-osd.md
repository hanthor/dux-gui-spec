# Audit: DMS notifications and OSD surfaces

> **Kind**: shell-native (QML)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · **Audited**: 2026-12-14 · **Toolkit**: Quickshell.Services.Notifications, PanelWindow

## Architecture
```
NotificationService (singleton) -- NotificationServer {...}                 Services/NotificationService.qml:724
  ├─> Modules/Notifications/Popup/NotificationPopupManager (PanelWindow, dms:notification-popup)
  ├─> Modules/Notifications/Center (history)   ├─> Modals/NotificationModal*.qml
  └─> DND presets, interceptors (Common/NotificationInterceptors.js)
OSD: Widgets/DOSDSurface (dms:osd) hosting Modules/OSD/*OSD.qml (Volume, Brightness, CapsLock, ...)
```

## Key patterns
### Declare every capability you implement
- **Where**: `NotificationService.qml:724-735`
- **Snippet**: `keepOnReload: false; actionsSupported: true; actionIconsSupported: true; bodyHyperlinksSupported: true; bodyImagesSupported: true; bodyMarkupSupported: true; imageSupported: true; inlineReplySupported: true; persistenceSupported: true`
- **Why**: senders adapt output to advertised capabilities.

### Popups never take focus
- **Where**: `NotificationPopupManager.qml:53-55`
- **Snippet**: `WlrLayershell.namespace: "dms:notification-popup"` / `layer: LayerShell.fromEnv("DMS_NOTIFICATION_LAYER", overlayWanted ? WlrLayer.Overlay : WlrLayer.Top)` / `keyboardFocus: WlrKeyboardFocus.None`

### OSD layer allow-list
- **Where**: `Widgets/DOSDSurface.qml:37-43`
- **Snippet**: `LayerShell.fromEnv("DMS_OSD_LAYER", WlrLayer.Overlay, { "allow": ["top","overlay"], "invalidLayer": WlrLayer.Overlay, "label": "OSDs" })`
- **Why**: bottom/background make no sense for transient feedback; invalid user value logs a labeled warning (LayerShell.qml:66-71).

### Popup behaviours
- Swipe-to-dismiss rows/groups (`NotificationSwipeRow/Group/Wheel.qml`), height motion, context menu; DND presets (`DndPresets.qml`); hide-from-screencast via niri layer-rule (NiriService.qml:1273-1282); `BackgroundEffect.blurRegion` for compositor blur (DOSDSurface.qml:44).

## Vitals
| Property | Value |
|----------|-------|
| layer | notifications Top/Overlay; OSD Overlay (Top allowed) |
| keyboard | None |
| namespaces | `dms:notification-popup`, `dms:osd` |

## Novel findings
- niri has no notification UI; this is a complete replacement for mako. Apps using the Notification portal under niri are routed to `xdg-desktop-portal-gtk` (niri-portals.conf), which forwards to the freedesktop daemon: the shell's server must own the bus name.
- `keepOnReload: false`: notifications do not survive a shell reload; persistence is the service's own store (`persistenceSupported`).

## Unverified
Bus-name ownership and portal forwarding read from docs/config, not exercised.
