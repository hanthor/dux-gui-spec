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
   (`list|status <id>|reload <id>|enable <id>|disable <id>|disableAll|restore`; source adds `toggle <id>`, DMSShellIPC.qml:1378-1456),
   systemupdater, defaultApp, desktopWidget, toast.
   Source at 7c1023d also has target `plugin-scan` (`scan|rescan <id>|reload <id>|list|status <id>`, PluginService.qml:1736):
   both are current. `plugin-scan scan` discovers plugin dirs added on disk; `plugins reload <id>` / `plugin-scan reload <id>`
   hot-reload one (resolved: [open-questions.md](open-questions.md) #2). Run `dms ipc list` on the target version for the exact set.
   Defaults per docs: `Super+Space` -> `spotlight toggle`, `Alt+Space` -> spotlight bar. Most functions return a status string.
   niri bind example (docs): `Mod+Shift+W { spawn "dms" "ipc" "call" "dash" "toggle" "wellbeing"; }`.
2. **Go core socket**: the `dms` backend spawns Quickshell and talks to the QML UI over a unix socket, REQ/REP plus PUB/SUB
   (docs: dms overview). Methods routed by prefix in `core/internal/server/router.go`: `shell.ready`, `matugen.queue|status`,
   `clipboard.*`, `network.*`, `plugins.*` (list, listInstalled, install, uninstall, update, search), `themes.*`,
   `registries.*`, `wallpaper.*`, `loginctl.*`, `freedesktop.*`. Socket path: `$XDG_RUNTIME_DIR/dms-<pid>.sock` (dux-go `paths/paths.go:48`); QML reads env `DMS_SOCKET`; CLI scans the runtime dir for `dms*.sock` (`core/cmd/dms/server_client.go:125-149`). Rule (upstream AGENTS.md):
   `core` and `quickshell` share this protocol; change both or neither.
3. **Compositor IPC**: niri `$NIRI_SOCKET` (reference/niri-concepts.md; QML side `Services/NiriService.qml`).

CLI areas (core/cmd/dms/commands_*.go, docs `docs/dms/cli-*.mdx`: brightness, clipboard, color-picker, dank16, dmenu, doctor, icc, keybinds-cheatsheets, migrate, notify, process-management, qr, screenshot, setup, switch, system-updater, systemd): setup, doctor, matugen, screenshot, clipboard (`dms cl copy`),
keybinds, windowrules, config, notify, open, autostart, blur, brightness, greeter, icontheme, migrate (`dms migrate dux`),
profile, randr, registry (`dms registry add <name> <url>`), systemd, trash, qr.
