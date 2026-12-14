# Dux IPC: three planes

Primary doc: https://duxlabs.dev/docs/dms/keybinds-ipc (v2.1; fetched 2026-12-14). Source cross-checked in
`quickshell/**` (`IpcHandler { target: ... }` is spread over many files, not only `DMSShellIPC.qml`).

1. **Quickshell IPC** (QML `IpcHandler`): `dms ipc call <target> <function> [params...]`; discover with
   `dms ipc list` (or `dms ipc`, `--help`). Documented targets (docs): audio, mic, brightness, night, mpris, lock,
   sessions, inhibit, powerprofile, wellbeing, wallpaper, profile, theme (`toggle|light|dark|getMode`), bar, island, dot,
   dock, widget, launcher (alias spotlight), spotlight-bar, clipboard, notifications, processlist, powermenu,
   control-center, notepad, settings (`open|openWith <tab>|toggle|get <key>|set <key> <value>`), dash, file, color-picker,
   welcome, **niri** (`screenshot|screenshotScreen|screenshotWindow|showTouchpadOsd`; screenshots need niri 25.11+),
   keybinds, window-rules (niri, Hyprland, mangowm), workspace-rename, outputs (`cycle`: niri only), hypr, plugins
   (docs: `list|status <id>|reload <id>|enable <id>|disable <id>`), systemupdater, defaultApp, desktopWidget, toast.
   Source at 7c1023d also has target `plugin-scan` (`scan|rescan <id>|reload <id>|list|status <id>`, PluginService.qml:1736)
   and `plugins` with `toggle|open|close|updatestatus` (DMSShellIPC.qml:1456): **docs and source differ for plugin
   reload; run `dms ipc list` on the target version.**
   Defaults per docs: `Super+Space` -> `spotlight toggle`, `Alt+Space` -> spotlight bar. Most functions return a status string.
   niri bind example (docs): `Mod+Shift+W { spawn "dms" "ipc" "call" "dash" "toggle" "wellbeing"; }`.
2. **Go core socket**: the `dms` backend spawns Quickshell and talks to the QML UI over a unix socket, REQ/REP plus PUB/SUB
   (docs: dms overview). Methods routed by prefix in `core/internal/server/router.go`: `shell.ready`, `matugen.queue|status`,
   `clipboard.*`, `network.*`, `plugins.*` (list, listInstalled, install, uninstall, update, search), `themes.*`,
   `registries.*`, `wallpaper.*`, `loginctl.*`, `freedesktop.*`. Socket path: unverified. Rule (upstream AGENTS.md):
   `core` and `quickshell` share this protocol; change both or neither.
3. **Compositor IPC**: niri `$NIRI_SOCKET` (reference/niri-concepts.md; QML side `Services/NiriService.qml`).

CLI areas (core/cmd/dms/commands_*.go, docs /docs/dms/cli): setup, doctor, matugen, screenshot, clipboard (`dms cl copy`),
keybinds, windowrules, config, notify, open, autostart, blur, brightness, greeter, icontheme, migrate (`dms migrate dux`),
profile, randr, registry (`dms registry add <name> <url>`), systemd, trash, qr.
