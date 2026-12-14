# Audit: DMS NiriService - compositor integration

> **Kind**: shell-native (QML + generated KDL)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · **Audited**: 2026-12-14 · **Toolkit**: QML singleton, `DSocket`

## Architecture
```
NiriService (singleton, 2049 lines)
├── eventStreamSocket  ($NIRI_SOCKET, sends "EventStream")   :303-326
├── requestSocket      (actions/queries)                      :328-331
├── handleNiriEvent -> windows/workspaces/outputs state
├── config generators -> ~/.config/niri/dms/{layout,alttab,wpblur,windowrules,...}.kdl   :1330-1420
└── supports(feature) <- DMSService.capabilities               :101-103
```

## Key patterns
### Two sockets, one path
- **Where**: `NiriService.qml:19` (`socketPath: Quickshell.env("NIRI_SOCKET")`), `:303-331`
- **Snippet**: `onConnectionStateChanged: { if (linkUp) { send('"EventStream"'); fetchOutputs(); } }`; parser = `SplitParser` per line `JSON.parse`.
- **Why**: niri stops reading requests on a stream connection (niri-ipc lib.rs:7), so requests need their own socket.

### Generated, owned config fragments
- **Where**: `NiriService.qml:1353-1358` (layout), `:1396` (ensure files exist), `:1412` (overview rule)
- **Snippet**: `window-rule { geometry-corner-radius ${cornerRadius}; clip-to-geometry true; tiled-state true; draw-border-with-background false }`
- **Why**: tiled apps get the same radius as shell surfaces; "DO NOT EDIT / AUTO-GENERATED" banner; user rules stay in their own files.

### Feature probing instead of version parsing
- **Where**: `NiriService.qml:101-103,1277,1347`
- **Snippet**: `const kind = supports("layer-block-out-kind") ? \` kind="hide"\` : "";` (comment: "niri 26.04 has no kind=hide")
- **Why**: rule keys differ across niri releases.

### Privacy rules for shell surfaces
- **Where**: `NiriService.qml:1273-1282` (`popupScreencastRule`) - `layer-rule { match namespace="^dms:notification-popup$"; block-out-from "screencast" }`

### Rule targets include the whole Dux suite
- **Where**: `NiriService.qml:1322-1328` - matches `^(dev.duxlabs.shell|com.danklinux.dms|dev.duxlabs.files|dev.duxlabs.calendar)$` to disable xray.

### Fullscreen detection by joining two sources
- **Where**: `Services/NiriFullscreen.js:1-36`, caller `CompositorService.qml:790-793`
- **Why**: documented limitation inside the code: "Niri IPC and wlr-foreign-toplevel have no shared window identifier"; ambiguity => false.

## Vitals
| Property | Value |
|----------|-------|
| dir written | `$XDG_CONFIG_HOME/niri/dms/` (files: outputs binds cursor windowrules colors alttab layout input animations) |
| min niri assumed | features probed; 26.04 mentioned in comments |

## Novel findings
- The shell, not a package, edits niri config; users must `include "dms/..."` lines (colors.kdl header says to remove the include to override).
- No niri IPC type bindings in QML: events are parsed as untyped JSON (`handleNiriEvent`); a protocol change shows up as warnings.

## Unverified
Read-only; not run against niri.
