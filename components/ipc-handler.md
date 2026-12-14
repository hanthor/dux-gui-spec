# IpcHandler (scriptable shell surface)

**Kind**: shell-native. Expose actions so niri binds, scripts and other apps can drive the shell.

```qml
import Quickshell.Io
IpcHandler {
    target: "mywidget"
    function toggle(): string { root.open = !root.open; return root.open ? "OPEN" : "CLOSED" }
    function setQuery(q: string): string { root.query = q; return "OK" }
}
```
Call: `qs ipc call mywidget toggle` (or `dms ipc call ...` in DMS); bind in niri:
`Mod+Space { spawn "qs" "ipc" "call" "mywidget" "toggle"; }`.

Facts: functions need typed args and a return type (DMSShellIPC.qml); returning a
short status string is the DMS convention (`"SCREENSHOT_MODE_ON"`, `"DRAW_FAILED"`,
DMSShellIPC.qml:311-376). `target` names must be unique across the shell; plugins
should prefix with the plugin id. Quickshell CLI: `ipc call|show|prop get`
(src/launch/parsecommand.cpp:203-250). Enumerate: `dms ipc list`.
