# Core app: launcher (Spotlight modal, spotlight bar)

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · measured 2026-12-14 at defaults. Paths under `quickshell/Modals/DLauncherV2/` unless noted. Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md).

## Surface
- Layer-shell modal (keyboard OnDemand) hosted by `DLauncherV2ModalHost.qml`; also a pill-shaped "spotlight bar" (`SpotlightLauncherContent.qml`), the launcher inside the island, and niri overview search. `Mod+Space`/`Super+Space` = `spotlight toggle`, `Alt+Space` = spotlight bar (docs `keybinds-ipc`). Optional Overlay layer ("Use Overlay Layer").
- Default size preset `compact` (`SettingsSpec.js:998`); footer on (`:1019`); border off, 2 px `primary` when on (`:1010-1018`); source badges, app icons, descriptions on.

## Measurements
| What | px | Source |
|---|---|---|
| Modal width: micro / default (`compact`) / medium / large | 500 / 620 / 720 / 860 | `Components/LauncherMetrics.qml:66-77`, `Theme.qml:1381-1385` |
| Visible rows: micro / default / medium / large | 6 / 8 / 10 / 13 | `LauncherMetrics.qml:79-90` |
| Default modal height (620 wide) | 620 = chrome 64 + footer 32 + section band 36 + 8 x (56 + 2) + fade 24 | `LauncherMetrics.qml:97-100` |
| Search pill | height 48 (`fieldHeightLarge`), fully round; text `fontSizeLarge`; mode chip height 24 (`buttonHeightXS - 8`) | `LauncherMetrics.qml:23,43`, `Components/LauncherSearchField.qml:60,73` |
| Chrome above results | 12 + 48 + 4 = 64 | `LauncherMetrics.qml:36` |
| Result row | height 56 (`max(listItemHeight, buttonHeightS+4)`), padding 16, row gap 2 (`groupedListGap`) | `LauncherMetrics.qml:9-11` |
| Row icon | 36 (`avatarSize`); preview thumb 56 x 36 | `LauncherMetrics.qml:29,33-34` |
| Row text | title `fontSizeLarge` Medium (Bold for urgent dmenu), subtitle `fontSizeSmall` | `Components/LauncherRow.qml:143-176` |
| Section header band | 32 (`max(buttonHeightXXS, buttonHeightXS)`) + 4 gap | `LauncherMetrics.qml:24-26` |
| Footer | 32; hidden for micro size | `LauncherMetrics.qml:35,76` |
| Grid tile | 120 (`launcherTileSize`), gap 4, icon 48 (`iconSizeLarge + spacingL`), label `fontSizeSmall` Medium, 2 lines | `LauncherMetrics.qml:12-20`, `Theme.qml:1379-1380` |
| Spotlight bar width / position | 720 (`launcherWidthWide`); top at 33% of usable height minus half a pill | `LauncherMetrics.qml:44-46,115-120` |
| Spotlight radius | full pill; bottom corners ease to `windowRadius` (16) as results grow | `LauncherMetrics.qml:101-109` |
| Screen margin | 100 | `Theme.qml:1387` |
| Enter | `popupEnterScale` 0.92; selection highlight `shorterDuration` 100 ms | `LauncherMetrics.qml:50,60` |
| Drag (reorder/folders) | lift scale 1.08, drop-target 1.04, source opacity 0.38, drop outline 2 | `LauncherMetrics.qml:61-65` |

## Structure
1. Header: search field with leading search icon; plugin filter shows plugin icon (`extension` fallback) + name chip.
2. Mode chips: All, Apps, Files, Plugins (`Ctrl+1-4`/`Alt+1-4`).
3. Results grouped in sections (Applications, Files, Commands, Clipboard, plugin sections) each with a collapsible header; list, grid ("Grid"/"List") or icons view.
4. Footer: key hints. Actions panel (`Tab`) per item: Launch, Launch on dGPU, Open folder, Copy path, Edit App, Hide App, Add to folder, Create/Dissolve folder (`ActionPanel.qml`, `AppEditView.qml`, `LauncherContextMenu.qml`).
Pinned items show `push_pin`; apps can be arranged into folders (4 columns, 3 rows max, `LauncherMetrics.qml:54-55`).

## Empty and error states
Text only, in the results area: "No results found", "No apps found", "No files found", "No folders found", "No plugin results" (`ResultsList.qml:1091-1117`); missing search backend: "File search requires %1 / Install from %2". Plugin mode with no hits keeps the filter chip.

## Keyboard (docs `keyboard-navigation.mdx`, Launcher)
`Up/Down` or `Ctrl+J/K` move; `Left/Right`, `Ctrl+H/L` inside grids; `PgUp/PgDn`; `Ctrl+N/P` next/prev section; `Ctrl+Tab` next mode; `Enter` open; `Ctrl+Enter` new instance; `Shift+Enter` paste clipboard/plugin item; `Tab/Shift+Tab` actions; `Menu`/`F10` context menu; `Backspace` in empty field leaves a plugin filter; `Esc` closes actions, then filter, then launcher. Default action (launch vs focus) is a setting.

## Settings
Settings > Launcher: size, default action, mode shortcuts, footer, badges, border, folders (`Modules/Settings/` launcher tab).
