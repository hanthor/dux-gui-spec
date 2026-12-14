---
name: layer-shell-surfaces
description: Deciding layer, anchors, exclusive zone, keyboard mode and namespace for any layer-shell client on niri (QML PanelWindow, gtk4-layer-shell, Rust), and the niri-specific behaviours (fullscreen, Overview, Bottom/Background focus). Use when a panel, launcher or overlay is hidden by fullscreen windows, steals focus, misplaces, or cannot be targeted by layer-rule.
---

# Skill: layer-shell surfaces on niri

Reference tables: [../../tokens/layer-shell.md](../../tokens/layer-shell.md). Components: [../../components/panel-window.md](../../components/panel-window.md).

## Decision procedure
1. **Layer**: needs to cover fullscreen windows -> Overlay. Persistent chrome -> Top. Wallpaper/widgets -> Background/Bottom (they zoom out in the Overview).
2. **Anchors/zone**: three connected anchors + exclusive zone = bar; four anchors + zone 0 = scrim/overlay; no anchors = centered popup.
3. **Keyboard**: None unless typing; OnDemand for launchers; Exclusive only when you intentionally grab input (then release on close).
4. **Namespace**: `<project>:<surface>`; document it; never reuse another project's.
5. **Outputs**: one surface per output; handle hotplug.
6. **Fallback**: if the compositor lacks layer-shell, degrade to a normal window (walker: `gtk4_layer_shell::is_supported()` else a titlebar window, theme/mod.rs:275-280).

## GTK4 specifics (gtk4-layer-shell)
Init before the window is mapped: `gtk_layer_init_for_window`, `set_layer`, `set_anchor`, `set_margin`, `auto_exclusive_zone_enable`
(examples/simple-example.c:11-45). **Link order**: libgtk4-layer-shell must load before libwayland-client
(linking.md): meson - list it first; Python - `CDLL('libgtk4-layer-shell.so')` before `import gi`; or `LD_PRELOAD`.
Supported on wlroots, Smithay (niri's base), KDE; not GNOME-on-Wayland.

## Debug
`WAYLAND_DEBUG=client app 2>&1 | grep -E 'get_layer_surface|set_(anchor|exclusive_zone|keyboard_interactivity)'`
(this is how templates/rust-layer-shell was verified: layer 2, namespace, anchor 13, zone 36).
In niri: `niri msg layers` lists surfaces and namespaces; `niri msg action` cannot move them.

## Pitfalls
- Bar on Top covered by a fullscreen window: expected on niri. DMS's answer is a user option: bar on Overlay + `hideOnFullscreen` (DBarBody.qml:29). Detecting niri fullscreen needs a join of niri IPC windows with wlr-foreign-toplevel because the two share no window id (Services/NiriFullscreen.js:25-33).
- Bottom-layer launcher never gets keyboard when windows exist (Layer-Shell-Components.md).
- Env set in niri's `environment {}` does not reach systemd-started shells.
- gtk4-layer-shell upstream bans AI-written production code in its own repo (README "AI policy"): do not submit agent-written patches there.
