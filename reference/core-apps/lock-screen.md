# Core app: lock screen

> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d (`quickshell/Modules/Lock/`), dux-qml-common @ 416b005 (`DCommon/Session/LockMetrics.qml` = `LM:N`). Protocol, PAM and retry logic: [../../audits/dms-lock-session.md](../../audits/dms-lock-session.md). Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md).

## Surface
`ext-session-lock-v1` surface per output (`LockSurface.qml` -> `LockScreenContent.qml`), not layer-shell; the greeter (`Modals/Greeter`, dux-greeter) reuses the same widgets and `LockMetrics`. Content is a set of placeable widgets over a background: clock, date, auth, status, notifications, power (`Modules/Lock/Widgets/*`, desktop widgets can also be added). Background: wallpaper blurred and scrimmed, or video screensaver. Defaults: blur 80 (`lockScreenBlurStrength`, 0-100 of `lockScreenBlurMax` 32 px), scrim 40% (`lockScreenScrimOpacity`), animations on (`SettingsSpec.js:1637-1645`).

## Measurements
| What | px | Source |
|---|---|---|
| Clock | digit size 114 (`fontSizeDisplayLarge 57 x 2`), digit slot 0.625 x 114 | LM:7-8 |
| Date | `fontSizeXLarge` (20), format long by default (`lockDateFormat` overrides) | `Widgets/LockDateWidget.qml:31-36` |
| Content colour | `Theme.lockScreenContentColor` white (literal `#ffffff`), or `primary`/`secondary`/custom per widget | `Theme.qml:1342`, `LockScreenContent.qml:62-72` |
| Password field | height 56 (`buttonHeightM`), width 200 + 112 = 312 | LM:9-10 |
| Avatar | 56 circle, `avatarRing` outline 1 px (setting) | LM:11, `Theme.qml:608-609` |
| Password row | field 312 + avatar 56 + gap 12 = 380; implicit width min(380, screen - 48) | LM:12, `LockAuthWidget.qml:72` |
| Field shape | full pill (expressive style: `cornerRadiusXL` 28 with `chipSurface` fill; plain: `cardSurface`) | `LockAuthWidget.qml:374-378` |
| Field border | 1 px `outlineMedium`; focused: focus ring colour, 2 px underline `primary` | `LockAuthWidget.qml:383-407` |
| Password mask | dots 16 px (`iconSizeSmall`) with 2 px ring, 8 apart; error colour `error`; leading status chip `primaryContainer` / `errorContainer` | `LockAuthWidget.qml:443-492` |
| Ring variant | diameter 2.5 x 56 = 140, stroke 8 | `LockAuthWidget.qml:37-38` |
| Wrong password | field shakes +-8 px (`shakeDistance`), colour -> `error`; shake 350 ms, settle 500 ms, effects 200 ms | LM:24-27 |
| Notification cards | width = password row (380), up to 5, max height 288 (`listItemTwoLineHeight x 4`) | LM:13-15 |
| On-screen keyboard | key 56, width 10 x 56 + 11 x 8 = 648, height 4 x 56 + 5 x 8 = 264 | LM:16-18 |
| Power menu | list 400 wide; grid 400 + 168 = 568; button 56, grid button 88 | LM:19-23 |
| Message icons | `iconSizeSmall` 16 (caps lock `shift_lock`, success `check_circle`) | `LockAuthWidget.qml:1126,1228` |

## Behaviour
- Messages (all `I18n.tr`): "Incorrect password - try again", "Too many attempts - locked out", "Insert/Touch your security key...", "Fingerprint not recognized (%1/%2)...", "Authentication error - try again" (`LockAuthWidget.qml:94-112`). Caps-lock row under the field.
- Factors: password, fingerprint (`dankshell-fprint`), security key (`dankshell-u2f`), AND/OR mode; PAM services per docs `lock-screen-authentication.mdx`.
- Entrance and fade-to-lock/DPMS helper surfaces (`LockEntrance.qml`, `FadeToLockWindow.qml`) are layer windows before the lock exists.
- Admin policy keys can disable IPC unlock, logind unlock, custom PAM (`plugins-overview.mdx`, "Administrator Lock Policy").

## Keyboard (docs `keyboard-navigation.mdx`, Lock Screen)
Type + `Enter` unlock; readline-style editing (`Ctrl+A/E/B/F/H/D/W/U/K`); `Tab` to the on-screen keyboard button; `Esc` hides keyboard / cancels security-key prompt / clears field; `Ctrl+Q` security-key unlock (off by default); any key dismisses the video screensaver. Power menu keys `R X P S H`; niri has no Log out entry.

## Settings
Settings > Lock screen: widgets layout, blur/scrim, video, auth factors, date format, security-key shortcut, fade-to-lock timers (`Modules/Settings/LockScreenTab.qml`).
