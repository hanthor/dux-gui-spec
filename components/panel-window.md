# PanelWindow + WlrLayershell (bars, docks, OSDs, overlays)

**Kind**: shell-native (QML). **Import**: `import Quickshell` and `import Quickshell.Wayland`.
Values/semantics: [../tokens/layer-shell.md](../tokens/layer-shell.md).

```qml
Variants {
    model: Quickshell.screens
    PanelWindow {
        required property var modelData
        screen: modelData
        anchors { top: true; left: true; right: true }
        implicitHeight: 36
        exclusiveZone: implicitHeight        // or exclusionMode: ExclusionMode.Auto (3 anchors)
        WlrLayershell.namespace: "myshell:bar"
        WlrLayershell.layer: WlrLayer.Top
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
    }
}
```

Real instance: `Modules/DBar/DBarWindow.qml:9` (PanelWindow), `:61` layer picked via
`LayerShell.fromEnv`, `:66` map hold under fullscreen (Hyprland only: `fullscreenCoversTopLayer` returns false unless `isHyprland`, CompositorService.qml:1202-1204; niri path is `hideOnFullscreen`, DBarBody.qml:29), `:85-87` namespace/layer/keyboard, `:103` `exclusiveZone: -1`
when manually placed. One window per screen through `Variants` (`DBar.qml:81`).

Rules: always set `namespace`; keep `keyboardFocus: None` unless the surface
takes input (use `OnDemand` for launchers; `Exclusive` only briefly - it steals typing from every window);
bar on `Top` (stays above Overview); anything that must show over a fullscreen
window goes on `Overlay`.
