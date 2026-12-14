# Core app: bar and dock

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d (+ dux-qml-common @ 416b005) · measured 2026-12-14 at default settings (density comfortable, dpr 1, expressive style). Paths relative to `quickshell/`. Token names: [../../tokens/design-tokens.md](../../tokens/design-tokens.md).

## Surface
- Layer-shell `PanelWindow`, namespace `dms:*`, layer Top (Overlay + `hideOnFullscreen` are user options: `useOverlayLayer`, `hideOnFullscreen`, `Common/settings/SettingsSpec.js:1948-1949`). See [../../audits/dms-bar-layershell.md](../../audits/dms-bar-layershell.md).
- Default bar: position 0 (top), left `launcherButton workspaceSwitcher focusedWindow`, centre `music clock weather`, right `systemTray clipboard sysmon notificationButton battery controlCenterButton` (`SettingsSpec.js:1878-1903`).
- Default dock: bottom (`position: 1`), mode `compact`, `indicatorStyle "circle"`, launcher button on, trash off, magnification off (`Common/settings/DockConfig.js:18-60`).

## Measurements
| What | px | Source |
|---|---|---|
| Bar thickness (bar band) | 38 = `barThickness(innerPadding 2)`: `max(widgetThickness + 2 + 4, 48 - 4 - (8-2))`, even-snapped | `Common/Theme.qml:2405` |
| Widget (pill) thickness | 28 = `max(20, 26 + 0.6 x innerPadding)` snapped | `Theme.qml:2401`, `SettingsSpec.js:1905` |
| Gap from screen edge and between sections | 4 (`spacing`) | `SettingsSpec.js:1904` |
| Widget horizontal padding | 8 (`widgetPadding`; density 10/8/7/5) | `SettingsSpec.js:1923`, `settings/DensityPresets.js:9` |
| Pill radius | full (`fullRadius`) when thickness >= 28 (`compactPillThickness = barHeight - iconSizeMedium`), else `min(cornerRadiusM, t/2)`; "flat" style = `innerRadius("s")` | `Modules/DBar/BarMetrics.qml:32-38` |
| Pressed pill radius | 8 (`cornerRadiusS`); joined (segment) inner 8-> 4 on press | `BarMetrics.qml:10-12,41-48` |
| Bar surface radius | `windowRadius` = 16 (0 when attached to the screen edge) | `Modules/DBar/BarSurface.qml:46-51,116` |
| Pill gap / bare gap | 4 (`spacingXS`) / 2 | `BarMetrics.qml:14-15` |
| Icon in pill | 16 (`barIconSize(thickness, -4)`, 2 x round(t/48 x 20 / 2)) | `Theme.qml:1733`, e.g. `Widgets/SystemUpdate.qml:73` |
| Text in pill | 12 (`barTextSize`: `fontSizeSmall` for 0.75 < t/48 < 1.25) | `Theme.qml:1741-1749` |
| Popout distance from bar | `max(4, bar spacing)` = 4; popout padding 16, content gap 12 | `Theme.qml:31-40`, `Common/PopoutMetrics.qml:7-8` |
| Popout/menu row | menu item 40, menu padding 8; popout row `max(56, 40+4)` = 56, two-line 72 | `BarMetrics.qml:24-25,27-28` |
| Shadow | `elevationLevel2` for menus (bar shadow off: `shadowIntensity 0`) | `BarMetrics.qml:29`, `SettingsSpec.js:1959` |
| Auto-hide delay / hover popout delay | 250 ms / 150 ms (both off by default) | `SettingsSpec.js:1941,1967` |
| Dock icon size / item spacing / padding / margin from edge | 42 / 8 / 8 / 8 (density 46-36, 10-4) | `DockConfig.js:23-26`, `DensityPresets.js:14-18` |
| Dock indicator (circle style) | `max(4, icon x 0.1)` = 4.2 px dot, focused app = 3x wide pill, `primary`; running unfocused `surfaceTextSecondary` | `Modules/Dock/DockAppButton.qml:676-692` |
| Dock item radius | `cornerRadius` 12; hover label radius 8; minimized icon opacity 0.4 | `DockAppButton.qml:208,478,563,584` |
| Dock motion | surface slide `expressiveDefaultSpatial` 500 ms, fade `expressiveFastEffects` 150 ms; headroom for magnification `ceil(icon x 0.35)` | `Modules/Dock/DockBody.qml:498,688,898` |

## Layout and behaviour
- Three sections (left/centre/right) of widgets; each widget is a pill: icon (16) + text (12, `surfaceText`), `widgetPadding` each side, `pillEntryGap` 10 (`BarMetrics.qml:20`) between entries. Widgets declare `pillIcon`/`pillText`; custom pills read `parent.widgetThickness`, never a literal ([../../components/plugin-component.md](../../components/plugin-component.md)).
- Widget styles: `pills` (default), flat/island variants; workspace indicator styles pills/dots/lines/cards/expressive with ratios in `BarMetrics.qml:60-95`.
- Click opens a popout (control center, dash, calendar, battery...) anchored to the pill; right-click default `edit-widgets` (`SettingsSpec.js:1957`); scroll defaults: Y switches workspace, X focuses window (`:1951-1952`).
- Dock: pinned + running apps, drag to reorder, trash/folder menus, window preview on hover (`Modules/Dock/*`). `groupByApp` off, `showRunningApps` on (`DockConfig.js:37-39`).

## Icons
Material Symbols Rounded in widgets (`DIcon`); app icons come from the icon theme (Dux Icons tiles are dropped in the bar's running-app strip: "tile is too small to read", docs `icon-theming.mdx`). Dock/launcher keep the tile.

## Empty / edge states
Hidden widgets draw at `onSurface_38` alpha (0.38) in the editor (`BarMetrics.qml:30`); bar with nothing to show collapses (`maskThickness = 1` when hidden, `DBarBody.qml:1075`).

## Shortcuts
Bar has no own key map. Defaults are compositor binds from `dms setup binds`: `Mod+Space` launcher, `Mod+Alt+L` lock (docs `compositors`); IPC: `dms ipc call bar toggle`, `dock toggle` ([../dms-ipc.md](../dms-ipc.md)).

## Settings layout
Settings > Bar (`Modules/Settings/DBarTab.qml`, `DBarAppearanceTab.qml`, `BarWidgetTab.qml`) and Dock (`DockGeneralTab`, `DockAppearanceTab`, `DockWidgetsTab`, `DockAdvancedTab`): hub header, then grouped cards; see [settings-app.md](settings-app.md).
