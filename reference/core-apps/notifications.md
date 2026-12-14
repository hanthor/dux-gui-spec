# Core app: notification popups and notification center

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · measured 2026-12-14 at defaults. Metrics: `quickshell/Modules/Notifications/NotificationMetrics.qml` (`NM:N`). Architecture and layer behaviour: [../../audits/dms-notifications-osd.md](../../audits/dms-notifications-osd.md). Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md).

## Surfaces
1. **Popup stack** (`Popup/NotificationPopupManager.qml`, namespace `dms:notification-popup`, keyboard None, layer Top or Overlay). Default position `Top` = top-right (`SettingsSpec.js:1676`, `NotificationPopup.qml:480`), distance from bar/edge `Theme.popupDistance` (4, `NotificationPopup.qml:440-489`).
2. **Center** (`Center/NotificationCenterPopout.qml`): bar popout with Current and History tabs, bell pill in the bar (`notificationButton`).
3. **Modal** (`Modals/NotificationModal*.qml`): 500 x 700, 85% of screen max (`NM:38-41`). Lock screen has its own card (`DCommon/Session/LockNotificationCard.qml`).

## Measurements
| What | px | Line |
|---|---|---|
| Popup width / min width | 400 / 320 (and 23% of screen) | NM:28,32,33 |
| Card padding | 12 (`notificationCardPadding`); compact 8 | NM:9, `Theme.qml:1129-1130` |
| Popup radius | `windowRadius` 16; grouped inner rows 4 (`groupedListInnerRadius`), outer 16 | NM:26, `Notifications/NotificationCard.qml:110` |
| App icon | 36 (compact 28), radius `cornerRadiusM` 12 | NM:10-11 |
| Thumbnail / image max height | 56 (compact 32) / 224 (`listItemHeight x 4`) | NM:17-18 |
| Action button height | 40 (compact 32), padding 8 | NM:20-21 |
| Close/control button | 32 (compact 28) | NM:22 |
| Icon-to-text spacing / content spacing | 12 (compact 8) / 4 (compact 2) | NM:16,25 |
| Summary / body text | `fontSizeMedium` Medium (14) / `fontSizeSmall` (12), line height 1.2, 2 collapsed lines (1 compact) | NM:58-61, `Notifications/NotificationCard.qml:349-364` |
| Timeout rail | 4 high, `spacingXS` | NM:23 |
| Unread dot | 6 (`spacingXS + spacingXXS`) | NM:42 |
| Shadow | levels 3 and 4 (blur 12-16, offset 6-8) + 8 pad | NM:29-31 |
| Context menu | 280 wide, radius 12 | NM:27,34 |
| Center height | 300 min, 600 max; empty 200; 10 expanded items | NM:35-37,57 |
| Swipe to dismiss | threshold 35% of width, detach 72, attach 56; springs 800/0.95, 550/0.6, 850/0.95 | NM:43-53 |
| Enter / exit | `expressiveDefaultSpatial` 500 ms / `expressiveFastSpatial` 350 ms; stack stagger 100 ms | NM:65-71 |
| Default timeouts | low 5 s, normal 5 s, critical 0 (sticky) | `SettingsSpec.js:1655-1662` |

## Behaviour
- Content order: app icon, summary (+ app name/time in `fontSizeSmall`), body (expand with `E`), image, action row (buttons from the sender's actions, `1-9` in the center), inline reply when supported. Capabilities advertised: actions, action icons, hyperlinks, images, markup, inline reply, persistence (`Services/NotificationService.qml:724-735`).
- Popups never take focus; hover pauses the rail; swipe left/right dismisses; groups collapse by app.
- Critical urgency ignores DND and does not time out. DND presets in `DndPresets.qml`; the center's two shortcut slots default to DND and settings (docs).
- Hide from screencasts via `layer-rule block-out-from "screencast"` (niri) written by DMS ([../../skills/niri-window-rules/SKILL.md](../../skills/niri-window-rules/SKILL.md)).

## Empty state
Centre, 48 px icon `emoji_events` in `onSurfaceVariant`, text "You're all caught up" `fontSizeLarge` Medium, `spacingM` apart (`Center/NotificationEmptyState.qml:15-31`).

## Keyboard (docs `keyboard-navigation.mdx`, Notification Center)
First `Down`/`Up` selects the newest; `Up/Down`, `Tab`, `Ctrl+N/P`, `Ctrl+J/K` move; `Enter` open; `1-9` actions; `Space` expand group; `E` expand text; `Delete`/`Backspace` dismiss; `Shift+Delete` clear all; `Left/Right` Current/History; `F10` hints; `Esc` close.

## Settings
Settings > Notifications: position, compact mode, timeouts per urgency, popup shadow, font sizes (`notificationSummaryFontSize`, `notificationBodyFontSize` override 14/12), DND, history.
