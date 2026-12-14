---
name: rust-layer-shell-client
description: Write a Rust layer-shell client for niri (panel, launcher, OSD, widget) with gtk4-rs and the gtk4-layer-shell crate, optionally querying niri via niri-ipc; build, run and verify the protocol requests. Use when asked for a Rust niri companion app or bar/launcher component.
---

# Skill: Rust layer-shell client

Verified template: [../../templates/rust-layer-shell](../../templates/rust-layer-shell) - builds with
`gtk4 = "0.11"` + `gtk4-layer-shell = "0.8"` (resolved gtk4 0.11.5, gtk4-layer-shell 0.8.1) against GTK 4.24 and system
`libgtk4-layer-shell` 1.3.0; ran under headless sway and emitted `get_layer_surface(... layer=2 "example:bar")`,
`set_anchor(13)`, `set_exclusive_zone(36)`, `set_keyboard_interactivity(0)`.

## Steps
1. System deps: `libgtk-4-dev`, `libgtk4-layer-shell-dev` (distro name varies; or build from github.com/wmww/gtk4-layer-shell with meson; it also needs wayland-protocols).
2. `cargo build`; if pkg-config cannot find `gtk4-layer-shell-0`, set `PKG_CONFIG_PATH` to the prefix.
3. Code order: create window -> `init_layer_shell()` -> `set_namespace`, `set_layer`, anchors/margins, `set_keyboard_mode`, exclusive zone -> `present()`.
4. Runtime: the crate links the C library; if windows come out as normal toplevels, fix library load order (`LD_PRELOAD=libgtk4-layer-shell.so`; linking.md).
5. Check support at runtime: `gtk4_layer_shell::is_supported()`; fall back to a normal window (walker theme/mod.rs:275-280).
6. Style with GTK CSS using named colors so matugen recolors you (theming-matugen). walker depends on `grass` (a Sass compiler crate) for theme styling - audits/walker.md.

## Talking to niri
Use the `niri-ipc` crate (walker: `niri-ipc = "=26.4.0"`): connect to `$NIRI_SOCKET`, send a request, or subscribe to the event stream
(IPC.md). The crate version must match the running niri (exact pin recommended; `niri msg` errors after upgrades until niri restarts).
Alternative: shell out to `niri msg --json ...`.

## Pitfalls
- A GTK layer window sizes from content: set `set_height_request` / default size for bars.
- Keyboard mode `Exclusive` on a launcher is acceptable only while visible (walker: `force_keyboard_focus` option, theme/mod.rs:299-303).
- Do not use `std::env::set_var("GDK_BACKEND", ...)`.
