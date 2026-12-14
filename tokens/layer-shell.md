# Tokens: layer-shell values and DMS namespaces

Protocol: wlr-layer-shell (niri implements it). Quickshell exposes it as
`PanelWindow` + attached `WlrLayershell` (src/wayland/wlr_layershell/wlr_layershell.hpp);
GTK4 uses `gtk4-layer-shell`.

| Concept | Quickshell | gtk4-layer-shell (C / Rust) | Notes |
|---------|-----------|-----------------------------|-------|
| Layer | `WlrLayershell.layer: WlrLayer.Background/Bottom/Top/Overlay` (values 0-3) | `GTK_LAYER_SHELL_LAYER_TOP` / `Layer::Top` | verified: quickshell wlr_layershell.hpp:32-39 |
| Namespace | `WlrLayershell.namespace` | `gtk_layer_set_namespace` / `set_namespace(Some(..))` | what `layer-rule match namespace=` sees |
| Keyboard | `WlrLayershell.keyboardFocus: WlrKeyboardFocus.None/Exclusive/OnDemand` | `KeyboardMode::None/Exclusive/OnDemand` | default None |
| Exclusive zone | `exclusiveZone`, `exclusionMode` (`ExclusionMode.Normal/Ignore/Auto`) | `auto_exclusive_zone_enable()` / `set_exclusive_zone` | bars reserve space; niri adds it to struts/gaps |
| Anchors | `anchors { left right top bottom }` | `set_anchor(Edge, bool)` | all four = fullscreen overlay |
| Margins | `margins { ... }` | `set_margin(Edge, i32)` | |

## niri behaviours that decide the layer (docs/wiki/Layer-Shell-Components.md)

1. Fullscreen window covering the output draws above `Top` and gets keyboard
   priority: a launcher on `Top` will not show over it. Only `Overlay` does.
2. `Bottom`/`Background` get on-demand focus, but exclusive focus only when the
   workspace has no windows.
3. In the Overview, `Bottom`/`Background` zoom out with the workspaces; `Top`
   and `Overlay` stay put. A bar belongs on `Top`.

## Layer choice

| Surface | Layer | Keyboard |
|---------|-------|----------|
| Bar, dock | Top | None |
| Notification popups, OSD | Top or Overlay (DMS: OSD defaults Overlay, notifications Top unless fullscreen needs Overlay) | None |
| Launcher/spotlight, modal | Overlay | OnDemand/Exclusive while open |
| Lock screen | `ext-session-lock` (`WlSessionLock`), not layer-shell | Exclusive via lock |
| Wallpaper, desktop widgets | Background / Bottom | None |

## DMS namespace convention: `dms:<surface>`

Collected from `WlrLayershell.namespace` assignments: `dms:bar`, `dms:dankisland`,
`dms:dock`, `dms:osd`, `dms:notification-popup`, `dms:toast`, `dms:popout`,
`dms:popout-dismiss`, `dms:context-menu`, `dms:tooltip`, `dms:spotlight`,
`dms:frame`, `dms:screen-corners`, `dms:annotate`, `dms:screenshot-markup`,
`dms:lock-curtain`, `dms:fade-to-lock`, `dms:desktop-widget:<pluginId>[:<instance>]`
(Modules/DBar/DBarWindow.qml:86; Widgets/DOSDSurface.qml:37;
Modules/Notifications/Popup/NotificationPopupManager.qml:53;
Modules/Plugins/DesktopPluginWrapper.qml:83; ...). Plugins add
`dms:desktop-widget:<id>` automatically; third-party layer clients should use
`<project>:<surface>` so users can write
`layer-rule { match namespace="^myapp:panel$" ... }`.

User overrides (read through `LayerShell.fromEnv`, Common/LayerShell.qml): env
vars `DMS_DANKBAR_LAYER`, `DMS_DANKISLAND_LAYER`, `DMS_OSD_LAYER`,
`DMS_NOTIFICATION_LAYER` accept `background|bottom|top|overlay`.
Note from niri's Application-Issues: variables in niri's `environment {}` do not
reach apps started by systemd (e.g. DMS); set them in the login shell or the unit.

## Namespaces per the Dux docs (https://duxlabs.dev/docs/dms/layers, v2.1)

All start with `dms:` except `dock-context-menu`. Modals: `dms:clipboard`, `dms:file-browser`, `dms:settings`, `dms:spotlight`,
`dms:power-menu`, `dms:confirm-modal`, fallback `dms:modal`. Popouts: `dms:app-launcher`, `dms:control-center`, `dms:battery`,
`dms:vpn`, `dms:dash`, `dms:notification-center-popout`, fallback `dms:popout`; **plugin popouts `dms:plugins:<namespace>`**
(fallback `dms:plugins:plugin`). Desktop widgets `dms:desktop-widget:<plugin id>`, `-preview`, `-grid`, `-helper`.
Misc: `dms:bar`, `dms:dock`, `dms:workspace-overview`, `dms:notification-popup`, `dms:osd`, `dms:slideout`, `dms:tooltip`,
`dms:toast`, `dms:tray-menu-window`. Find yours with `niri msg layers`. DMS only sets namespaces; the compositor does blur/shadow.
Settings, Notepad, Polkit, Process List, the greeter and app/widget browsers are **xdg toplevels with app-id `dev.duxlabs.shell`**
(window rules, not layer rules). The docs also list `dms:settings` under modals; treat as unverified which applies on your build.
niri examples from the docs: `layer-rule { match namespace="^dms:clipboard$"; block-out-from "screencast" }`,
`match namespace=r#"^dms:.*"#`, and `layer-rule { match namespace="^quickshell$"; place-within-backdrop true }`.
