# Tokens: exact design values and the property that supplies each

Measured from `quickshell/Common/Theme.qml` (dux-shell@7c1023d, `Theme.qml:N` below) and the shared library
`dux-qml-common@416b005` (`DCommon/Common/Style.qml`, `Shape.js`, `Tonal.js`). Apps that embed DCommon read the same names off
`Style.*`; the shell's `Theme` overrides them. Defaults assumed: density "comfortable", interface style "expressive"
(`SettingsSpec.js:610-611`), `radiusStrength` 50 (`SharedSettingsSpec.js:92`), `fontScale` 1.0 (`:202`), motion scale 1 (`motionDuration` 2 = 1x, `Theme.qml:1021`, `SharedSettingsSpec.js:121`),
`springBounce` 1. Companion: [spacing-type-radius.md](spacing-type-radius.md) (older, shorter), [color-roles.md](color-roles.md).

## Spacing and sizing (px)

| Value | Property | Where | Notes |
|---|---|---|---|
| 2 / 4 / 8 / 12 / 16 / 24 | `spacingXXS` `XS` `S` `M` `L` `XL` | Theme.qml:1276-1281 | the only gap values core apps use; arithmetic combinations (`spacingM + spacingXXS`) appear for bar rules |
| 12 | `windowInset` | :1282 | outer margin of floating windows/panes; `FileBrowserMetrics.contentMargin` |
| 28 / 32 / 40 / 56 | `buttonHeightXXS` `XS` `S` `M` | :1351-1354 | button, field, row-control heights; min width `buttonMinWidth` 58 |
| 40 | `iconButtonSize` | :1298 | icon-button hit box (Dux Files topbar uses `buttonHeightS + densityStepS` = 40) |
| 48 | `minimumTouchTargetSize` | :1299 | touch floor; control-center slider row, list row base |
| 56 / 72 | `listItemHeight` / `listItemTwoLineHeight` | :1300-1301 | list rows (settings rows, launcher rows) |
| 36 | `avatarSize` | :1124 | app icon in notifications, nav icon in settings, launcher result icon |
| 40 | `menuItemHeight` | :1324 | context-menu row; `Style.menuRowHeight` adds density |
| 48 (+density) | `fieldHeightLarge` | :1391 | search pill (launcher, settings search); `fieldHeight` = `round(fontSizeMedium*3)` = 42 |
| 1 / 2 | `outlineWidth` / `outlineWidthFocused` | :1325-1326 | borders, focused border; `dividerWidth` 1 |
| 3 / 1.5 | `focusRingOffset` / `focusRingWidth` (user setting, default 1.5, colour `primary`; an app outside the shell cannot read the setting: use 1.5 at offset 3, see skills/standalone-quickshell-apps) | :1329, SettingsSpec.js:675 | focus ring is drawn `focusRingOffset` outside the control |
| 6 | `scrollbarThickness` | :1397 | gap `spacingXS`, hides after 1200 ms |
| 300 / 400 ms | `tooltipMaxWidth` / `tooltipDelay` | :1394-1395 | tooltip padding 12 x 8, radius `cornerRadiusXS`, text `fontSizeSmall` (DTooltipV2.qml:184-214) |
| 52x32, thumb 16/24/28 | `switchTrackWidth/Height`, `switchThumbUnselected/Selected/Pressed` | :1316-1321 | outline 2 |
| 16, handle 4x28 (gap 6); M 40/52, L 56/68 | `sliderTrackHeight`, `sliderHandleWidth/Height`, `sliderTrackHeightS` 24 (expressive) | :1303-1315 | Classic style keeps 16/28 |
| 64 tab min, indicator 3 | `tabMinWidth`, `tabIndicatorHeight` | :1369-1370 | tabs: `fontSizeMedium` Medium, radius `cornerRadiusM` (DTabBar.qml:82-116) |
| 560 | `dialogMaxWidth` | :1362 | dialog padding `spacingL`, radius `cornerRadiusXL` (28) |
| 480 / 768 | `smallBreakpoint` / `mediumBreakpoint` | :1296-1297 | Dux Files min width = 480 (the Dux app minimum; 360 only for compact apps) |
| 4 / 8 / 12 / -4.. | `densityStepS/M/XS` = `densityLevel` x 4 / 8 / 2 | :1221-1223 | levels spacious +1, comfortable 0, compact -1, dense -2; only surface metrics add them |

## Typography

| Value | Property | Notes |
|---|---|---|
| Google Sans Flex (bundled, weights 100-900) | `Theme.fontFamily` -> `DCommon.Fonts.sans` | `Theme.qml:27`, `Fonts.qml:11`; mono Fira Code, display DM Serif Display |
| 10 / 12 / 14 / 16 / 20 / 28 / 36 / 57 | `fontSizeXSmall` ... `fontSizeXXLarge`, `fontSizeDisplay`, `fontSizeDisplayLarge` (x `fontScale`, rounded) | :1283-1290 |
| weight 400 / Medium 500 / Bold 700, shifted by the user weight | `Theme.fontWeight`, `fontWeightMedium`, `fontWeightBold` | :1265-1268; titles and labels use Medium, body Normal |
| 14 (not scaled) | `StyledText` default `Appearance.fontSize.normal` | DCommon `StyledText.qml:39`; always set `font.pixelSize: Theme.fontSize*` to follow `fontScale` |
| bar text 12 | `Theme.barTextSize(thickness)` returns `fontSizeSmall` for thickness/48 in (0.75, 1.25) | :1741-1749 |

Roles (what core apps actually pick): page title `fontSizeXXLarge` (28, control-center and settings page headers, `CcMetrics.pageTitleSize`); window/dialog title `fontSizeLarge` Medium (`DWindowHeader.qml:9-10`); row title and section label `fontSizeMedium` Medium (`SettingsRow.qml:362-363`, `SettingsSectionLabel.qml:62-63`); row description, notification body, tile label `fontSizeSmall`; button label `fontSizeMedium`, or `fontSizeLarge` at `buttonHeightM` (`DButton.qml:40`); lock date `fontSizeXLarge`, lock clock `fontSizeDisplayLarge * 2` = 114 (`LockMetrics.clockSize`); empty-state text `fontSizeLarge` Medium (`NotificationEmptyState.qml`).

## Icons

Material Symbols Rounded ligatures via `DIcon { name: "..." }`; sizes `iconSizeSmall` 16, `iconSizeMedium` 20, `iconSize` 24, `iconSizeLarge` 32 (Theme.qml:1292-1295, `chipIconSize` :1408); `chipIconSize` 18; button icon 20 up to `buttonHeightS`, else 24 (`DButton.qml:13`). Bar icons: `barIconSize(thickness, -4, ...)` = 16 at the default bar. Empty-state icon `iconSizeLarge + spacingL` = 48 (`NotificationEmptyState.qml:17-20`).

## Radius (`radiusStrength/50` x base; `Shape.js:3-14`)

| px | Token | Used by (measured) |
|---|---|---|
| 2 | `cornerRadiusXXS` | DMS-only small details |
| 4 | `cornerRadiusXS` | tooltips, outlined text fields, press-state inner corner of grouped rows (`groupedListInnerRadius` = `innerRadius("xs")` = 4) |
| 8 | `cornerRadiusS` | pressed pill corner (`BarMetrics.pressedRadius`), menu items, filter chips, path pills |
| 12 | `cornerRadiusM` (= `Theme.cornerRadius`) | cards (`DashMetrics.cardRadius`), notification app icon, tabs |
| 16 | `cornerRadiusL` = `windowRadius` (unless the compositor override is set) | windows, popouts, popup surfaces, settings pane, grouped-list outer corner (`groupedListOuterRadius`) |
| 20 / 28 / 32 / 48 | `cornerRadiusLIncreased` / `XL` / `XLIncreased` / `XXL` | `XL` 28: dialogs, tall control-center tiles, dash surface (`DashMetrics.surfaceRadius`) |
| half the short side | `fullRadius(w, h)` | pills, switches, search field, OSD, bar widgets, lock field |

Pill controls and the press morph are on in "expressive" and off in "classic" (`Theme.pillControls` :1202, `classicStyle`/`shapeMorph` just above; `buttonRadius()` returns one `L` corner when classic).

## Motion

| Value | Property | Notes |
|---|---|---|
| 100 / 150 / 300 / 500 / 1000 ms | `shorterDuration` ... `extraLongDuration` | legacy; "plugin compat" (Theme.qml:1034-1040) |
| 350 / 500 / 650 ms | `expressiveDurations.expressiveFastSpatial` / `DefaultSpatial` / `SlowSpatial` | movement and size; curves `expressiveCurves` (e.g. default `[0.38,1.21,0.22,1,1,1]`, overshoots) |
| 150 / 200 / 300 ms | `expressiveFastEffects` / `expressiveEffects` / `expressiveSlowEffects` | opacity, colour; curve `[0.34,0.8,0.34,1,1,1]` for default |
| popouts 200, modals 150 | `popoutAnimationDuration`, `modalAnimationDuration` | :1137-1138 |
| springs | `springPreset("defaultSpatial")` stiffness 380 damping ratio 0.8, `fastSpatial` 800/0.6, `defaultEffects` 1600/1.0 | :1089-1097; `springBounce` setting scales damping |
| 0.92 / 0.98 / 0.6 / 0.2 / 0.8 | `popupEnterScale`, `pressScale`, `iconEnterScale`, `fabEnterScale`, `tooltipEnterScale` | 1356-1396 |
| 0.08 / 0.10 / 0.10 / 0.16 | `stateLayerHover/Focus/Pressed/Drag` | :1132-1135 |

All durations pass through `motionMs()` (user scale 0.5-2x; "off" gives 0). Every animated surface checks `Theme.reduceMotion`.

## Elevation and surfaces

Shadow levels (`elevationLevel1..5`, Theme.qml:868-900): blur 4/8/12/16/20 px, offset 1/4/6/8/10 px, alpha 0.2/0.25/0.3/0.3/0.3 each x `m3ElevationOpacity/60` (default 30 -> x0.5) and blur x `m3ElevationIntensity/12`. Popouts, OSD and bar menus use level 2; notification popups use levels 3-4. Scrim `scrimAlpha` 0.55 (:1347).

| Role | Dark | Light | Property |
|---|---|---|---|
| host (popout, window, panel) | `surface` | dropped from card | `Theme.hostSurface` (:395) |
| card | `surfaceContainer` | `lighterOf(surface, low)` | `Theme.cardSurface` |
| chip / control | `surfaceContainerHigh` | card dropped | `Theme.chipSurface` |
| nested chip | `surfaceContainerHighest` | card dropped | `Theme.chipSurfaceNested` |

Ladder = `Tonal.surfaceLadder` (`Tonal.js:47-62`); users can remap each role. Choose the role by what the surface sits on (host -> card -> chip -> nested), never a raw `surfaceContainer*`. Text on each: `Theme.foregroundColor(surface)`; accents `primary`/`onPrimary`, tonal `secondaryContainer`/`onSecondaryContainer`, destructive `error`/`errorContainer`; selection `Theme.selectedContainer`; tooltip `tooltipSurface` (inverse); scrim/lock content `lockScreenContentColor` is the one literal white (#ffffff, :1342).

## Colour pipeline (matugen -> Theme)

wallpaper or chosen primary -> `dms matugen queue` (Go worker) -> `matugen` scheme (default `scheme-tonal-spot`) -> writes `$XDG_CACHE_HOME/dms/dms-colors.json` (`Theme.qml:2502`) plus per-app files -> `Theme.primary` etc. (`currentThemeData`, :358-373) -> HCT tonal ladder (`Tonal.js`, `Hct.js`) -> role properties above. DMS also publishes `$XDG_CACHE_HOME/dms/dms-typography.json` (`fontFamily`, `monoFontFamily`, `displayFontFamily`, `fontWeight`, `fontScale`; `Theme.qml:2584-2609` after commit `8f2a48600`, 2026-10-21) so Dux apps can follow the user's font. Detail: [color-roles.md](color-roles.md), [../audits/dms-theme-matugen.md](../audits/dms-theme-matugen.md).
