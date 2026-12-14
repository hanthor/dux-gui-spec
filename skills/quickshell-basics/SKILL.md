---
name: quickshell-basics
description: Quickshell fundamentals for niri shell work - config layout, qs CLI, PanelWindow/Variants/Singleton/IpcHandler/Process/FileView, services modules, hot reload, and the Dux runtime fork (dux-qt-base). Use when writing QML for a Quickshell-based shell or app outside DMS conventions, or when a plain-quickshell concept is needed before touching DMS.
---

# Skill: Quickshell basics (for niri)

API table with sources: [../../reference/quickshell-api.md](../../reference/quickshell-api.md).

## Run
`qs -c <name>` loads `~/.config/quickshell/<name>/shell.qml`; `qs -p <path>` a path; `qs list/kill/log`;
`qs ipc call|show`. Config reloads on file save. Niri: `spawn-at-startup "qs" "-c" "mybar"` (niri docs'
Miscellaneous.md example uses `spawn-sh-at-startup "qs -c ~/source/qs/MyAwesomeShell"`) or a systemd user unit.
In DMS use `dms run` (it starts the runtime, `dms qs` dlopens `libdux-qt-base.so.0`; AGENTS.md).

## Minimal shell
```qml
// shell.qml
import Quickshell
import Quickshell.Wayland
ShellRoot {
    Variants {
        model: Quickshell.screens
        PanelWindow {
            required property var modelData
            screen: modelData
            anchors { top: true; left: true; right: true }
            implicitHeight: 32
            WlrLayershell.namespace: "demo:bar"
        }
    }
}
```
(`Variants`/`PanelWindow`: components/panel-window.md. Pattern is the same in DBar.qml:81.)

## Patterns that matter in a 24/7 shell
- State in `pragma Singleton` objects (`Singleton {}`), one per concern (DMS: `Services/*Service.qml`, `Common/Theme.qml`).
- Per-screen UI in `Variants`; per-item handlers on the source, not `Connections` (upstream AGENTS.md rule).
- External data: `Process` with `StdioCollector`, or `Quickshell.execDetached([...])` for fire-and-forget; `FileView` with `watchChanges` for files; `DSocket`/`Socket` for unix sockets (niri's `$NIRI_SOCKET` in NiriService.qml:303,328).
- Timers and animations only while visible.
- Prefer a typed `property` over `var`; use `required property var modelData` in delegates.

## Dux runtime differences (dux-qt-base, UPSTREAM.md)
Fork of quickshell master `9b0f339b` + cherry-picked PRs; keeps QML imports/pragmas/IPC; loads into the app's own
process under its own name, supports apps that are not shells (`dfiles qs`). Requires Qt 6.8+ to build (install docs advise 6.10+: older Qt crashes the lock screen on fractional-scale outputs).

## Tooling
`qmlformat` (parses QML: used by lint-app.sh), `qmllint` needs import paths for `qs.*` (set `-I` to the shell root).
`qs -v`/`dms qs -v -p <shell.qml>` for verbose logs (upstream plugin skill Step 11).
