# Core app: settings (DMS Settings window, and Dux Files settings)

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d (`quickshell/Modules/Settings/Widgets/SettingsMetrics.qml` = `SM:N`), dux-qml-common @ 416b005 (`DCommon/Settings/SettingsTokens.qml` = `ST:N`), dux-files @ e45db21 (`quickshell/Common/SettingsMetrics.qml`). Window architecture: [../../audits/dms-settings-window.md](../../audits/dms-settings-window.md). Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md). Plugin pages: [../../skills/dux-settings-panels/SKILL.md](../../skills/dux-settings-panels/SKILL.md).

## Window
- A normal toplevel (`FloatingWindow`, app-id `dev.duxlabs.shell`), not layer-shell. Title "Settings".
- Preferred 1100 x 940, minimum 500 x 400, clamped to the opening screen with `WindowFit` (screen inset 96, `WindowFit.js:3-4`) (`SM:13-16`).
- Compact (single-pane navigation instead of sidebar + page) when width < `sidebarWidth + windowMinWidth` = 836 (`SM:10`, `SettingsModal.qml:55`); `compactBreakpoint` 700 (`SM:9`).
- Chrome layout setting `settingsWindowLayout`: `integrated` (default), `handle`, `hidden` (`SettingsSpec.js:45,101`); own window buttons only when the compositor does not decorate (never minimize on a tiling compositor). Sidebar tone `one`/`two` (`:46`).
- Open: `dms ipc call settings open|openWith <tab>|toggle`. Keyboard starts in the sidebar search field.

## Layout
| What | px | Line |
|---|---|---|
| Sidebar width | 336 | SM:8 |
| Pane margin (window inset) / pane padding / pane radius | 12 / 24 / 16 (`cornerRadiusL`) | SM:19-21 |
| Page title band | 72 = `fieldHeightLarge` 48 + 2 x 12, aligned to the sidebar search field | SM:23 |
| Page horizontal padding | 40 (`spacingXL + spacingL`) | SM:18 |
| Page vertical padding | 32 (`spacingXL + spacingS`) | ST:10-11 |
| Content max width | 920 | ST:8 (`contentMaxWidth`) |
| Gap between cards (groups) | 16 | ST:14 |
| Row: min height / padding H / padding V | 56 / 20 (16+4) / 16 (two-line row min 72) | ST:16-19 |
| Row content spacing | 16 | ST:20 |
| Inside a group | gap 2 (`groupedListGap`), inner corner 4, outer corner 16; classic style = one continuous frame | ST:30-35 |
| Sidebar nav icon / row min height / group gap / search gap | 36 / 56 / 12 / 12 | SM:25-29 |
| Dropdown width | 220 | dux-files `Common/SettingsMetrics.qml:22` (shell value not found: unverified) |
| Focus gutter (page grows so focus rings are not clipped) | 4.5 (`focusRingOffset + focusRingWidth`) | ST:13 |
| Section label | `fontSizeMedium` Medium, 24 px icon (`DCommon/Settings/SettingsSectionLabel.qml:62-83`), top gap 8, bottom gap 12 | ST:26-27 |
| Row title / description | `fontSizeMedium` Medium / `fontSizeSmall` | `SettingsRow.qml:362-363,424` |
| Row leading icon | 24 (iconBox: 20 icon in a 36 circle) | `SettingsRow.qml:323-333` |
| Disabled row | opacity 0.38; highlight blend 0.2 of `primary` when jumping to a setting | ST:38-39 |
| Page transition / expand / fade | `expressiveFastSpatial` 350 ms / 500 ms / 200 ms | ST:45-46 (`transitionDuration` in shell `SettingsMetrics`) |
| Form dialog width | 640 | SM:17 |

## Structure
Sidebar: search field (+ avatar button) then groups of categories, each with an icon in a tile: Appearance, Interface style, Motion, Accessibility, Bar, Dock, Launcher, Desktop widgets, Notifications, On-screen displays, Digital wellbeing, Sound & media, Displays, Input, Power & battery, Network, Users & accounts, Security, Applications, Date/time & region, System & integrations, Plugins, About (`quickshell/Common/SettingsTabs.qml`; icons e.g. `wallpaper`, `layers`, `animation`, `accessibility_new`, `toolbar`, `dock_to_bottom`, `notifications`). Hub pages (Bar, Dock) start with a hub header then sub-pages. Page = title + stack of grouped cards of rows: toggle, dropdown, slider, button group, link, colour (`SettingsToggleRow`, `SettingsDropdownRow`, `SettingsSliderRow`, `SettingsButtonGroupRow`, `SettingsLinkRow`, `SettingsSurfaceColorRow`). Every control registers with `SettingsSearchRegistration` so search finds and highlights it. A per-setting reset chip appears when a value differs from default. Settings written through `SettingsData`; IPC `settings get|set` mirrors them (admin policy can lock keys).

## Keyboard (docs `keyboard-navigation.mdx`, Settings)
`Ctrl+Tab` switches sidebar/page; `Alt+Right` into page, `Alt+Left`/`Backspace` back; `Ctrl+F` search; `Up/Down`/`Tab` move; `Enter` open; `Esc` clears search, then goes back, then returns to the sidebar.

## Empty / not-applicable states
Rows for unavailable features are hidden or show a note (e.g. blur row hidden without `ext-background-effect-v1`, docs `compositor-blur.mdx`); settings controlled by policy show "Managed by administrator policy" with the control disabled (docs `plugins-overview.mdx`).

## Dux Files settings (same toolkit, own metrics)
Same 336 sidebar, 1100 x 940 window, 500 x 400 minimum and `DSettings` rows; differences: `sidebarGroupGap` 8 (`spacingS`), `navItemMinHeight` = row min height, page header = `fieldHeightLarge + 2 x paneMargin` (dux-files `SettingsMetrics.qml:7-23`). Pages: General, Appearance, Behaviour, Devices (`dux-docs docs/dfiles/settings.mdx:23-93`).
