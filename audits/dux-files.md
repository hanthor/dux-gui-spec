# Audit: Dux Files - a regular Qt/QML app on the Quickshell runtime

> **Kind**: regular app (Qt Quick via Quickshell runtime + Go daemon)
> **Source**: https://github.com/duxlabs-dev/dux-files @ shallow clone 2026-12-14 · **Audited**: 2026-12-14 · **Toolkit**: Quickshell `FloatingWindow`, DCommon, Go

## Window architecture
```
shell.qml (ShellRoot)                                   pragmas: AppId dev.duxlabs.files, UseQApplication, RenderControl, DiskCache  :1-7
├── one MainWindow : FloatingWindow per window           Modules/MainWindow.qml:13   (title = folder, minimumSize via WindowFit)
│   ├── tabs + split panes (FilesPane), sidebar, jobs popover, dialogs (Modules/*Dialog.qml)
│   └── FloatingWindowControls (own chrome only when asked)  :461
├── ChooserWindow  (portal FileChooser UI)               Modules/ChooserWindow.qml:11 (controls :955)
└── Go daemon `dfiles` (core/): unix sockets request + subscription
```

## Key patterns
### App identity through a runtime pragma
- **Where**: `quickshell/shell.qml:5` `//@ pragma AppId dev.duxlabs.files` (upstream quickshell parses `AppId` in `src/launch/launch.cpp:117`); desktop file `assets/dev.duxlabs.files.desktop` (`StartupWMClass=dev.duxlabs.files`, `Exec=dfiles open %U`, `Actions=new-window`)
- **Why**: without it Quickshell windows carry a generic app-id and cannot be matched by niri rules.

### Disable Qt's fallback decorations, decide chrome yourself
- **Where**: `shell.qml:1` `//@ pragma Env QT_WAYLAND_DISABLE_WINDOWDECORATION=1`; `shell.qml:41` `DC.Host.ownWindowDecorations = Qt.binding(() => SettingsData.windowTitleBars)`
- **Why**: on niri there is no server title bar unless you opt in; a setting chooses.

### Size policy and breakpoints
- **Where**: `MainWindow.qml:68-70` (`WindowFit.width/height/minimumSize`), `Common/FilesMetrics.qml:11-12` (`windowMinWidth = Theme.smallBreakpoint` = 480, height 2/3 of it; Theme.qml:436)
- **Why**: usable in a 1/3 niri column.

### Daemon + UI split
- **Where**: `AGENTS.md` ("core ... runs the unix socket server the UI talks to ... two unix sockets: one for requests, one for the event subscription stream"); `core/internal/ipc/`
- **Why**: file operations survive UI reloads; `dfiles ipc list` documents the protocol.

### Theme injection from the host, with standalone fallback
- **Where**: `shell.qml:33-41` (`DC.Style.theme = Theme; DC.I18n.backend...`), `Common/Theme.qml:40-56` (reads `$XDG_CACHE_HOME/dms/dms-colors.json`, `HOST_XDG_CACHE_HOME` inside Flatpak, `dmsColorsAvailable`)
- **Why**: DCommon is host-agnostic; the app looks like Dux when Dux runs, stock otherwise. Also follows portal color-scheme (`core/internal/desktopsettings/watcher.go:21-22`).

### Provides desktop services
- **Where**: `assets/portal/dfiles.portal` (`org.freedesktop.impl.portal.FileChooser`), `assets/dbus/org.freedesktop.impl.portal.desktop.dfiles.service`, `dev.duxlabs.files.FileManager1.service`, `dev.duxlabs.files.policy` (polkit), `assets/systemd/dfiles.service`
- **Why**: shows what "first-class integration" ships beyond a window.

### Flatpak posture documented line by line
- **Where**: `distro/flatpak/dev.duxlabs.files.yml:1-24`, `distro/flatpak/README.md` permission table; builds `dux-qt-base` into `/app/lib/dfiles`; `runtime: org.kde.Platform 6.11`.

## Vitals
| Property | Value |
|----------|-------|
| app-id | `dev.duxlabs.files` |
| min size | width 480 (`smallBreakpoint`) |
| tray | none (window + daemon; `keepRunning`/`closeBehavior` settings) |
| decorations | setting `windowTitleBars` |

## Deviations & novel findings
- Hard-coded hex remain in settings/default tables (`Common/SettingsData.qml:22`, `FolderAppearances.qml:13`, `Theme.qml:237-238,486,526`): palette data and black/white constants, not widget colors (lint-app hits are expected here).
- Uses `--filesystem=host` deliberately; the README lists the four `flatpak-builder-lint` exceptions.

## Unverified
Not built or run (needs dux-qt-base, Go toolchain, Qt 6.8).
