# Audit: DMS bar (DBar) - layer-shell panel per screen

> **Kind**: shell-native (QML)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d (v2.2-beta) · **Audited**: 2026-12-14 · **Toolkit**: Quickshell QML

## Surface architecture
```
DBar (Modules/DBar/DBar.qml)
└── Variants { model: ShellLayout.hostedScreens(barConfig.id) }   :81
    └── DBarWindow : PanelWindow                                   DBarWindow.qml:9
        ├── EdgeExclusion (reserves the edge for other surfaces)   :77
        ├── IslandHostChrome (keyboard policy, island sheets)
        └── DBarBody -> LeftSection / CenterSection / RightSection -> plugin pills
```

## Key patterns
### Layer selection with user override
- **Where**: `Modules/DBar/DBarWindow.qml:61-62`, `Common/LayerShell.qml`
- **Snippet**: `LayerShell.fromEnv(isIsland ? "DMS_DANKISLAND_LAYER" : "DMS_DANKBAR_LAYER", usesOverlayLayer ? WlrLayer.Overlay : WlrLayer.Top)`
- **Why**: Top is the right default (stays above niri's Overview); Overlay is opt-in per bar config or env for covering fullscreen.

### Namespace + keyboard policy
- **Where**: `DBarWindow.qml:85-87`
- **Snippet**: `WlrLayershell.layer: dBarLayer` / `WlrLayershell.namespace: isIsland ? "dms:dankisland" : "dms:bar"` / `WlrLayershell.keyboardFocus: islandChrome.keyboardFocusPolicy`
- **Why**: users target `dms:bar` in `layer-rule` (DMS itself writes xray/blur excludes for it, NiriService.qml:1308-1314).

### Position from anchors, space from exclusive zone
- **Where**: `DBarWindow.qml:96-103`
- **Snippet**: four `anchors.*` bound to bar position and orientation; `exclusiveZone: manualPlacement ? -1 : body.surfaceExclusiveZone`
- **Why**: one window type serves top/bottom/left/right bars; vertical bars are first-class, so plugins must supply `verticalBarPill`.

### Per-screen instances
- **Where**: `DBar.qml:81-91` (`Variants`), lookups by screen name `DBar.qml:61-62`
- **Why**: hotplug-safe; each output gets its own surface.

### Fullscreen handling is per-compositor
- **Where**: `DBarWindow.qml:66` (Hyprland-only map hold, `CompositorService.qml:1202-1204`), niri path `DBarBody.qml:29` (`hideOnFullscreen` + `CompositorService.isNiri` + `visibleNiriFullscreenToplevelOnScreen`), `Services/NiriFullscreen.js:25-33`
- **Why**: niri IPC lacks a fullscreen flag usable alone; DMS joins niri windows with wlr-foreign-toplevel by app-id+title and refuses to guess when ambiguous.

### Compositor effects
- **Where**: `DBarWindow.qml:105` `BackgroundEffect.blurRegion: BlurService.enabled ? body.blurRegion : null` (ext-background-effect; niri 26.04+ blur docs: Window-Effects.md)

## Vitals
| Property | Value |
|----------|-------|
| layer / namespace / keyboard | Top (Overlay optional) / `dms:bar`, `dms:dankisland` / policy-driven |
| bar height | `Theme.barHeight` 48 default (Theme.qml:1291) |
| surface background | `color: "transparent"`, drawing inside body (DBarWindow.qml:83) |

## Deviations & novel findings
- Bar is not a fixed `Rectangle`: connected "frame" chrome and islands share geometry (`ConnectedSurface*.js`); heavy for a spec baseline - start from `PanelWindow` in components/panel-window.md.
- Margin "nudge" (`SurfaceRecovery.marginNudge`, DBarWindow.qml:72-75) forces compositor re-layout after output changes.

## Unverified
Read only; not run on niri.
