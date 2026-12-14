# Core app: on-screen displays (OSD) and toast

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · measured 2026-12-14 at defaults. Paths under `quickshell/`. Layer behaviour: [../../audits/dms-notifications-osd.md](../../audits/dms-notifications-osd.md). Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md).

## Surface
`Widgets/DOSDSurface.qml` hosts one `DOSD` (`Widgets/DOSD.qml`) per kind; layer-shell namespace `dms:osd`, layer Overlay (Top allowed via `DMS_OSD_LAYER`), keyboard None. Default position 5 = `BottomCenter` (`SettingsSpec.js:1722`, `SettingsData.qml:31-40`), per-output overrides in `osdPositionOverrides`. Position offsets by the bar thickness + spacing + bottom gap so the OSD clears the bar (`DOSD.qml:199-200`).

## Kinds (`Modules/OSD/`)
Level OSDs (`LevelOSD.qml` base): volume, mic volume, media volume, brightness. Icon-only: caps lock, num lock, airplane mode, do not disturb, idle inhibitor, power profile, touchpad, keyboard layout, input method, audio output. Label OSDs (`LabelOSD.qml`). Media playback (`MediaPlaybackOSD.qml`), workspace (`WorkspaceOSD.qml`), break warning. Each kind has an `osd*Enabled` setting (`SettingsSpec.js:1728-1755`). Icons come from services (`AudioService.sinkVolumeIconName`, `BrightnessService.brightnessIconName`, `shift_lock`/`shift_lock_off`).

## Measurements
| What | px / ms | Source |
|---|---|---|
| Level OSD (horizontal) | 264 wide (+ value column when "always show value"), `buttonHeightS + 2 x spacingS` = 56 high | `Modules/OSD/LevelOSD.qml:73-74`, `Theme.qml:1359` |
| Level OSD (vertical) | 60 wide, 352 high (clamped to screen - 24) | `LevelOSD.qml:73-74`, `Theme.qml:1358-1360` |
| Row height inside the sheet | 60 (`osdHeight`) | `Modules/OSD/OsdLevelRow.qml:53` |
| Icon-only OSD | 60 x 60 | `Modules/OSD/IconOSD.qml:14-15` |
| Label OSD | height 60, width = content, min 140, screen - 24 max | `LabelOSD.qml:23-24` |
| Media OSD | 308 wide, 60 high | `MediaPlaybackOSD.qml:14-15`, `Theme.qml:1361` |
| Screen margin | 12 (`spacingM`) each side | `LevelOSD.qml:73` |
| Shape | full pill (`fullRadius(w, h)`) | `DOSD.qml:23` |
| Elevation | `elevationLevel2` shadow + `standaloneBorderColor` outline, optional compositor blur | `DOSD.qml:346-362` |
| Inner padding | 8 (`spacingS`, `effectiveHorizontalPadding`) | `OsdLevelRow.qml:37` |
| Icon extent | `min(buttonHeightS 40, cross extent)` | `OsdLevelRow.qml:40` |
| Value text | `fontSizeSmall` | `OsdLevelRow.qml:131` |
| Auto-hide | 2000 ms default; level OSDs 3000; media `Timing.mediaPlaybackHold`; hover/drag restarts | `DOSD.qml:18`, `LevelOSD.qml:75` |
| Click-through | none: level OSDs accept mouse (`enableMouseInteraction: true`) so the slider can be dragged; clicking the end icon mutes | `LevelOSD.qml:77` |
| Detail sheet | opens a `CcMetrics` sheet 6 columns wide (`sheetWidthFor(6)` = 2 x 16 + 6 x 64 + 5 x 8 = 456) | `LevelOSD.qml:76`, `CcMetrics.qml:9,12` |


## Rules the OSDs follow (copy for any transient feedback)
- Never take keyboard focus; never steal pointer outside their pill.
- Pill, bottom centre, above the bar; re-triggering resets the hide timer (`resetHideTimer`).
- Icon + level bar + number; the icon is the state (muted variants), not a separate label.
- Respect `Theme.reduceMotion` and `motionScale`; enter/exit use a spring (`osdScaleSpring`, `DOSD.qml:313`).
