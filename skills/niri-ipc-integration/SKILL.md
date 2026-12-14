---
name: niri-ipc-integration
description: Query and control niri from shells, plugins and tools - NIRI_SOCKET JSON protocol, event stream, niri msg, niri-ipc crate, and how DMS NiriService consumes it; includes version-skew handling. Use when building a workspace/window indicator, task switcher, window-rule editor or any tool that reacts to niri state.
---

# Skill: niri IPC integration

- Socket: `$NIRI_SOCKET`; one JSON request per line, one JSON reply (`{"Ok":{...}}`/`{"Err":...}`); test with `socat STDIO "$NIRI_SOCKET"` and `"FocusedWindow"`.
- Requests (niri-ipc/src/lib.rs): `Version`, `Outputs`, `Workspaces`, `Windows`, `Layers`, `KeyboardLayouts`, `FocusedOutput`, `FocusedWindow`, `PickWindow`, `PickColor`, `Action(...)`, `Output{...}`, and `EventStream`.
- Event stream: first message carries the **complete** state, then deltas (`WorkspacesChanged`, `WorkspaceActivated`, `WindowsChanged`, `WindowOpenedOrChanged`, `WindowClosed`, `WindowFocusChanged`, `WindowUrgencyChanged`, ...). Build a reducer; never poll. A window may reference a just-removed workspace id: events are not always atomic.
- Format of `Action` JSON: `niri msg --print-request action focus-workspace 2` (next-release feature) or read `niri_ipc::Action`.
- Shell side: `NiriService.qml` opens two sockets - event stream (`eventStreamSocket`, :303) and requests (`requestSocket`, :328) via `DCommon.DSocket`; sends actions with `requestSocket.send(request)` (:893). Reuse it from plugins.
- Version skew: DMS probes features (`supports("...")` from `DMSService.capabilities`, NiriService.qml:101) before writing config keys; a newer `niri msg` fails against an older compositor until restarted (IPC.md tip).
- Config reload: write includes, then niri reloads automatically; or `niri msg action load-config-file --path ...` (since 26.04).
- Bind-driven integration: `Mod+X { spawn "dms" "ipc" "call" "<target>" "<fn>"; }` (reference/dms-ipc.md).
- Rust: `niri-ipc` crate, pin the exact version. Python/shell: `niri msg --json`.
