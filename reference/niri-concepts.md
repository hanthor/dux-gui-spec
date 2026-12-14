# niri concepts an app or shell piece must know

Sources: niri-wm/niri (formerly YaLTeR/niri) `docs/wiki/*`, `resources/*`, v26.4.0
(Cargo.toml) plus "next release" wiki text. "Since" tags are the wiki's.

## Model
- Scrollable tiling: windows live in **columns** on an infinite horizontal strip per workspace; workspaces are vertical per output. Opening a window never resizes others; the focused window does not move on its own (Design-Principles.md).
- No window position/size API for clients. Floating windows exist (since 25.01): dialogs (windows with a parent) and fixed-size windows float automatically; `open-floating` rule overrides.
- Maximize variants: maximize column (`Mod+F`), maximize-window-to-edges (`Mod+M`, since 25.11; clients get the maximized state and should square corners), fullscreen.
- Tabbed columns (Tabs.md) and an Overview (zoomed-out workspaces).

## Config (KDL)
- `$XDG_CONFIG_HOME/niri/config.kdl`, else `/etc/niri/config.kdl`; `include` splits files (since 25.11). DMS writes `~/.config/niri/dms/{colors,layout,binds,windowrules,outputs,cursor,input,alttab,animations}.kdl` and expects the user's config.kdl to include them (NiriService.qml:1396).
- `prefer-no-csd`: asks clients to omit CSD, marks them tiled; clients that insist on CSD are honoured. Restart apps after changing it.
- `window-rule { match app-id="regex" title="regex" is-floating=... ; exclude ...; open-floating / open-on-output / open-on-workspace / default-column-width {} / block-out-from "screencast" / geometry-corner-radius / clip-to-geometry / background-effect {} ... }` - regexes match anywhere unless anchored. Find values with `niri msg pick-window`.
- `layer-rule { match namespace="^x$" layer="top"; opacity; block-out-from; shadow; geometry-corner-radius; place-within-backdrop; background-effect {} }` (since 25.01; effects since 26.04).
- `spawn-at-startup`, `spawn-sh-at-startup`, `environment {}` (not inherited by systemd-started apps).

## IPC
- `$NIRI_SOCKET`: line-delimited JSON. `niri msg --json <req>`; `niri msg event-stream` pushes the full state first, then deltas (Workspaces/Windows changed, WindowFocusChanged, ...). Requests include Version, Outputs, Workspaces, Windows, **Layers**, KeyboardLayouts, FocusedOutput, FocusedWindow, PickWindow, PickColor, Action (niri-ipc/src/lib.rs). Rust crate `niri-ipc` (walker depends on `niri-ipc = "=26.4.0"`; exact pin means client and compositor version must match).
- Run a newer `niri msg` against an older compositor and parsing fails: restart niri after upgrade (IPC.md).

## Session and services
- Run as a session (`niri-session` or a display manager) so systemd units and portals work: `niri.service` binds `graphical-session.target`.
- Portals: `xdg-desktop-portal-gnome` (screencast, file chooser via nautilus unless overridden) + `-gtk` fallback; `niri-portals.conf` prefers `gnome;gtk` and routes Access and Notification to gtk, Secret to `oo7-portal;gnome-keyring`. Never set `GDK_BACKEND` globally (breaks screencast portal).
- Needs a notification daemon, polkit agent, secret service; **no system tray** and no built-in bar (default config spawns waybar).
- Xwayland via `xwayland-satellite` (>= 0.7, since 25.08), auto-managed.
- Global Shortcuts portal (next release): needs xdg-desktop-portal-gnome plus `gnome-control-center` or DMS >= 2.2 as the confirmation/config UI.
- niri's own UI is drawn in the compositor (no toolkit): screenshot UI, hotkey overlay ("Important Hotkeys"), alt-tab MRU, exit dialog, config-error banner (`src/ui/*.rs`). There is **no config GUI**.
