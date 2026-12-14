# Audit: walker - GTK4 (Rust) layer-shell launcher with niri event-stream integration

> **Kind**: regular GTK4 app / layer-shell client
> **Source**: https://github.com/abenz1267/walker @ shallow clone 2026-12-14 (v2.17.2, Cargo.toml) · **Audited**: 2026-12-14 · **Toolkit**: gtk4-rs 0.11, gtk4-layer-shell 0.8.1, niri-ipc =26.4.0

## Window architecture
`gtk4::Application` (`dev.benz.walker`, HANDLES_COMMAND_LINE, service mode via hold guard `main.rs:76-90`) -> `ui/window.rs` window -> layer-shell setup in `theme/mod.rs:275-307`.

## Key patterns
### Layer shell with graceful fallback and a user escape hatch
- **Where**: `src/theme/mod.rs:275-307`
- **Snippet**: `if !gtk4_layer_shell::is_supported() { win.set_titlebar(Some(&gtk4::Box::new(Vertical,0))); return; }` ... `if cfg.as_window { return; }` ... `win.init_layer_shell(); win.set_namespace(Some("walker")); win.set_exclusive_zone(cfg.shell.exclusive_zone); win.set_layer(match cfg.shell.layer {Top|Overlay}); win.set_keyboard_mode(if cfg.force_keyboard_focus {Exclusive} else {OnDemand});` then four anchors from config
- **Why**: one binary works as a layer surface on niri/Sway and as a normal window elsewhere; layer limited to Top/Overlay; keyboard OnDemand by default.

### Config defaults (resources/config.toml)
`[shell] exclusive_zone = -1, layer = "overlay", anchors all true` (fullscreen overlay), `as_window = false`, `force_keyboard_focus = false`, `[niri] launch_on_empty_workspace`, `launch_on_startup`, `cmd_on_esc` (config.toml:1-35).

### niri event stream on a worker thread, reconnect loop
- **Where**: `src/niri.rs:150-200` (`watch_empty_workspace_focuses`: loop { `Socket::connect()`, `send(Request::EventStream)`, handle events; on error print once and `sleep(1s)` }), `src/main.rs:815-840` (UnixStream pair wakes the GLib main loop; refuses unless started as service)
- **Why**: the canonical shape for a GTK app reacting to niri state (empty workspace focused => show launcher), reusing `niri-ipc`.

### Theme via GTK named colors
- **Where**: `resources/themes/default/style.css:1-5` (`@define-color window_bg_color #1f1f28;` ...) and `@define-color` references in rules
- **Finding**: ships hard-coded palette definitions rather than inheriting libadwaita/theme colors, so Dux's `dank-colors.css` does not recolor it automatically; users must supply a theme (lint-app flags only the `rgba(...)` shadows at :32-33).

### Other
- `Cargo.toml:9,32`: `gtk4-layer-shell = "0.8.1"`, `niri-ipc = "=26.4.0"` (exact pin).
- `set_keyboard_mode(Exclusive)` only under an opt-in flag (`theme/mod.rs:299-303`).

## Vitals
| Property | Value |
|----------|-------|
| app-id | `dev.benz.walker` |
| namespace | `walker` (no project prefix) |
| layer / keyboard | overlay or top / OnDemand |
| desktop file | none in repo (service-style launch) |

## Novel findings
- Namespace is bare `walker`, fine because unique; convention recommends `project:surface`.
- exact niri-ipc pin means walker breaks on niri upgrades until rebuilt (Application-Issues does not mention it; IPC.md warns about version skew).

## Unverified
Not built or run.
