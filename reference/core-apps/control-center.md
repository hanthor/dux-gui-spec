# Core app: control center (quick settings popout)

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · measured 2026-12-14 at defaults. Paths under `quickshell/Modules/ControlCenter/` unless noted. Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md). The same grid/sheet metrics size the OSD detail sheets (`CcMetrics.osdSheetColumns` 6).

## Surface
Bar popout opened from the `controlCenterButton` pill (`ControlCenterPopout.qml`); on connected bars it grows out of the bar, otherwise it floats `popupDistance` (4) away. Content is a paged grid of tiles and slider rows, plus detail sheets (Wi-Fi, Bluetooth, audio, VPN...). Plugins add tiles (`ccWidget*`, [../../components/plugin-component.md](../../components/plugin-component.md)). Default widget set: user, settings, lock, power, brightnessSlider, volumeSlider, wifi, bluetooth, audioOutput, audioInput, airplaneMode, diskUsage, doNotDisturb, idleInhibitor (`Common/settings/SettingsSpec.js:716-760`).

## Measurements (`CcMetrics.qml`, comfortable density, icon scale 1)
| What | px | Line |
|---|---|---|
| Columns: default / minimum | 7 / 4 | :9-10 |
| Column width (= tile height) | 64 (`minimumTouchTargetSize 48 + 2 x spacingS`) | :63,68 |
| Grid gap | 8 (`max(spacingXS + spacingXXS, spacingS)`) | :30 |
| Sheet padding | 16 (`PopoutMetrics.contentPadding`) | :13, `Common/PopoutMetrics.qml:7` |
| Sheet width (7 columns) | 528 = 2 x 16 + 7 x 64 + 6 x 8 (`sheetWidthFor`) | :9 |
| Touch target / slider row | 48 (`max(buttonHeightXS+4, 48)`) | :67,74 |
| Tile icon / icon box | 32 / 48 (dense: 20 / box 48) | :81-82 |
| Tile radius | pill (`fullRadius`) for one-row tiles; active tile `scaledRadius(24, tileHeight/2)`; tall tiles `cornerRadiusXL` 28 | :83-84 |
| Icon-box radius when active | `cornerRadiusL` 16 | :85 |
| Tile text | title `fontSizeLarge` (14 when dense) Medium; subtitle `fontSizeMedium` (12 dense) | `Widgets/CcTile.qml:401-416` |
| Row (list inside a detail) | `max(buttonHeightXS + 12, 56)` = 56, horizontal padding 16 | :123,125 |
| Detail header | 40 (`iconButtonSize`); title `fontSizeLarge` | :109-110 |
| Page title | 28 (`fontSizeXXLarge`) in a header of 28 + 12 | :115-116 |
| Detail heights | list 350, brightness 400, default 250 | :117-119 |
| Page dots | 8 px, active 24 wide (3x); swipe distance 0.2 of width | :184-185,187 |
| Menu min width / dialog width | 180 / 320 | :136-137 |
| Status dot / spinner stroke | 8 / 2 | :131-132 |
| Max pins (quick-action chips) | 3 | :130 |
| Page transition | `expressiveFastSpatial` 350 ms; fades `expressiveEffects` 200 ms | :120-121 |
| Edit-mode widget library | 400 x 400, docked panel 4 columns | :138,152 |

## Colours
Active tile `Theme.ccTileActiveBg` / text `ccTileActiveText`; inactive pill `ccPillInactiveBg`, icon box `ccIconBoxInactiveBg`, text `surfaceText`, subtitle `surfaceVariantText`; bare active icon `primary`; rows sit on `cardSurface`, dialogs on `hostSurface` (`CcMetrics.qml:170-178`). Surface = host role; no raw `surfaceContainer*`.

## Behaviour
- Tile with details: click opens the detail (page slides), the icon box toggles. Sliders: brightness, volume (`CcSliderRow`, track `stripTrackHeight` 32 + handle).
- Edit mode (`F2`/`Ctrl+E`): drag tiles, resize via corner snapping to full/half rows, drop on the library to remove; undo `Ctrl+Z`; `Esc` discards. Several pages via dots or `Ctrl+PgUp/PgDn`.
- Empty state: centred 32 px icon + text (`Widgets/CcEmptyState.qml`, min height 100); "Add a widget here" dashed slot in edit mode (`CcMetrics.addHintDashPattern [3,2]`).

## Keyboard
`Tab`/`Shift+Tab` between tiles and toggle buttons; `Enter`/`Space` activate; `Ctrl+PgUp/PgDn` pages; `F2`/`Ctrl+E` edit; `Ctrl+Z` undo; `Esc` closes picker, then goes back, then edit, then the popout (docs `keyboard-navigation.mdx`, Control Center).

## Settings
Settings > Interface style / Control center: columns, icon scale, tile colour mode (`controlCenterTileColorMode`), layout editor; see [settings-app.md](settings-app.md).
