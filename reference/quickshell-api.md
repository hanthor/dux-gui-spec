# Quickshell API facts used by this spec

Verified against quickshell master source (github.com/quickshell-mirror/quickshell
= git.outfoxxed.me/quickshell/quickshell) and the dux-qt-base fork notes. The
docs site pages (quickshell.org/docs/master/types/...) returned 404 to our fetcher,
so everything below was read from `src/`.

| Need | Type / API | Source |
|------|-----------|--------|
| Bar/panel/overlay | `PanelWindow` (`anchors`, `margins`, `exclusiveZone`, `exclusionMode` Normal/Ignore/Auto, `aboveWindows`, `focusable`) + `WlrLayershell` attached (`layer`, `namespace`, `keyboardFocus`) | src/window/panelinterface.hpp:105-124, src/wayland/wlr_layershell/wlr_layershell.hpp:32-115 |
| Regular window | `FloatingWindow` (title, minimumSize; `minimized`/`maximized`/`fullscreen` added in v0.3.0; `startSystemMove()`) | src/window/floatingwindow.hpp; changelog/v0.3.0.md |
| One window per screen | `Variants { model: Quickshell.screens; PanelWindow { required property var modelData ... } }` | src/core/variants.cpp; DBar.qml:81 |
| Singletons | `pragma Singleton` + `Singleton {}` | src/core/singleton.cpp |
| Run commands | `Process` / `Quickshell.execDetached([...])` (Quickshell.Io) | src/io/process.hpp |
| Files / JSON | `FileView` (`watchChanges`, `blockLoading`), `JsonAdapter` | src/io/fileview.hpp, jsonadapter.hpp |
| Sockets | `Socket`, `SocketServer` (Quickshell.Io) | src/io/socket.hpp |
| IPC from CLI | `IpcHandler { target: "name"; function f(arg: string): string {...} }`; call with `qs ipc call <target> <function> [args]`; `qs ipc show`, `qs ipc prop get` | src/io/ipchandler.hpp:225-228; src/launch/parsecommand.cpp:203-250 |
| Services | `Quickshell.Services.{Mpris,Notifications,Pipewire,Pam,Polkit,SystemTray (status_notifier),Greetd,UPower}`; DMS uses `NotificationServer` with `actionsSupported/imageSupported/persistenceSupported` | src/services/*; NotificationService.qml:724-735 |
| Session lock | `WlSessionLock` + `WlSessionLockSurface` (ext-session-lock) | Modules/Lock/Lock.qml:423-428 |
| Wayland extras | idle inhibitor/notify, shortcuts-inhibit, screencopy, background-effect, toplevel mgmt | src/wayland/* |
| CLI | `qs -c <name>` / `-p <path>`, `qs list`, `qs kill`, `qs log`, `qs ipc ...` | parsecommand.cpp:150-258 |
| QML import root | `qs.<Dir>` resolves directories under the shell's root (DMS: `qs.Common`, `qs.Services`, `qs.Widgets`, `qs.Modules.*`, `qs.DCommon.*`) | DMS tree |

Min Qt: dux-qt-base requires Qt 6.8+ (BUILD.md:181); the install docs say build against 6.10+ (lock screen on fractional-scale outputs). Private Qt APIs: rebuild after each Qt update. Plain quickshell: see its BUILD.md.
Upstream licence LGPL-3.0; dux-qt-base is a fork (UPSTREAM.md).
