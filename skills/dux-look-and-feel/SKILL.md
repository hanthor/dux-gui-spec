---
name: dux-look-and-feel
description: Make a new app, plugin surface or settings page indistinguishable in style from the Dux core apps (bar, launcher, control center, notifications, OSD, lock screen, settings, Dux Files) - exact spacing, radii, type roles, icon sizes, colour roles, motion, window and dialog patterns, with a pre-ship checklist. Use when building or restyling any Dux-facing UI, or when an app "works but looks off" next to the shell.
---

# Skill: look and feel like the Dux core apps

Numbers are measured, not guessed: [../../reference/core-app-conventions.md](../../reference/core-app-conventions.md) (house style + where practice differs from older guidance), one page per app in [../../reference/core-apps/](../../reference/core-apps/), exact tokens in [../../tokens/design-tokens.md](../../tokens/design-tokens.md). Read only the app page closest to what you build.

## 1. Pick the closest core app and copy its structure
| You build | Copy | Page |
|---|---|---|
| Bar widget / dock item / pill | bar pill: 28 px high, full radius, icon 16 + text 12, padding 8 | [bar-dock](../../reference/core-apps/bar-dock.md) |
| Popout / quick panel | control center sheet: padding 16, gap 8, tiles 64, radius 16 | [control-center](../../reference/core-apps/control-center.md) |
| Search or command palette | launcher: 620 wide, pill field 48, rows 56 | [launcher](../../reference/core-apps/launcher.md) |
| Transient toast/feedback | OSD pill 56-60 high, bottom centre, 2-3 s | [osd](../../reference/core-apps/osd.md) |
| Alerts / list of events | notification card: 400 wide, padding 12, 36 icon | [notifications](../../reference/core-apps/notifications.md) |
| Preferences UI | settings: sidebar 336, pane radius 16, grouped rows 56 | [settings-app](../../reference/core-apps/settings-app.md) |
| Document/browser style app | Dux Files: tabs 40, topbar 40, sidebar 240, panes radius 16 | [dux-files](../../reference/core-apps/dux-files.md) |
| Auth / full-screen | lock screen: pill field 56, content white over scrim | [lock-screen](../../reference/core-apps/lock-screen.md) |

## 2. Rules (each backed by >= 3 core surfaces; see the conventions page)
1. **Tokens only in widgets.** Gaps from `spacingXXS..XL` (2/4/8/12/16/24); radii from `cornerRadius*` or `fullRadius(w,h)`; icons `iconSizeSmall/Medium/Large` (16/20/24/32); fonts `fontSize*`. Surface-specific sizes live in one `Metrics.qml` singleton built from tokens. `scripts/lint-app.sh` flags literals.
2. **Surfaces by nesting**: host (window/popout) -> card -> chip -> nested chip (`hostSurface/cardSurface/chipSurface/chipSurfaceNested`). Text with `Theme.foregroundColor(surface)`. One accent (`primary`); selection is `selectedContainer`/state layers (0.08 hover, 0.10 focus/press), disabled 0.38.
3. **Shape**: windows, popouts, panes 16 (`windowRadius`); free cards 12; grouped rows 16 outer / 4 inner with 2 px gaps; dialogs 28; interactive pills full round (pressed corner 8). Never hand-roll corners: the user's radius setting must scale them.
4. **Type**: body and row titles `fontSizeMedium` (14) weight Medium for titles; secondary `fontSizeSmall` (12) in `surfaceVariantText`; section/empty-state `fontSizeLarge` (16); page title `fontSizeXXLarge` (28). Always set `font.pixelSize` (the default `StyledText` is an unscaled 14).
5. **Size**: controls 28/32/40/56; rows 56 (two-line 72); search field 48; avatar 36; min window 480 wide, compact layout below ~836 for two-pane apps; form pages max 920 wide.
6. **Spacing**: padding 16 in popouts and rows, 12 in cards and as the window inset, page padding 40 x 32, section label top 8 / bottom 12, card gap 16.
7. **Motion**: spatial moves `expressiveDefaultSpatial` (500 ms) or `FastSpatial` (350 ms) with their curves; fades `expressiveEffects` (200 ms) / `FastEffects` (150 ms); enter scale 0.92; press scale 0.98; all gated on `Theme.reduceMotion`, durations through `motionMs`.
8. **Elevation**: popouts/OSD `elevationLevel2`, notifications 3-4, tiled windows none; blur only via compositor protocol and only when transparency is on.
9. **Icons**: Material Symbols Rounded via `DIcon` (QML) with names from the list (`scripts/check-icons.sh`); app and file-type icons from the icon theme. GTK apps keep symbolic freedesktop icons.
10. **Windows**: regular toplevel with a reverse-DNS app-id, `WindowFit`-style clamp to the screen, own title bar only when the compositor draws none; dialogs parented (they float on niri); never minimise on a tiling compositor.
11. **Keyboard**: `Esc` steps back one level then closes; `Up/Down` (+ `Ctrl+J/K`) move, `Enter` activates, `Menu`/`F10` context menu, `Ctrl+Tab` switches regions, `?`/`F1` shows shortcuts, search with `Ctrl+F`. Everything reachable without a pointer; visible 1.5 px focus ring at +3 offset in `primary`.
12. **Empty and error states**: centred muted icon (32-48) over one Medium 16 sentence in plain words ("You're all caught up", "This folder is empty"); inside lists just the sentence; errors name the cause and the fix; toasts carry one action.
13. **Settings**: write through the app's settings store, register every control for search, show a reset chip when a value differs from default, mark policy-locked values as managed and disabled.

## 3. Checklist before shipping
- [ ] `scripts/lint-app.sh <dir>`, `scripts/check-icons.sh`, `scripts/validate-plugin.py` clean.
- [ ] Set density to dense and to spacious, interface style to Classic, radius to 0 and 100, font scale 1.3, light and dark, reduce motion on: nothing clips, overlaps or snaps.
- [ ] Resize to 480 wide and to a full monitor; the layout adapts without horizontal scroll.
- [ ] Screenshot beside the closest core app; gaps, radii, text sizes line up.
- [ ] Keyboard-only pass: open, move, activate, escape; focus ring visible everywhere.
- [ ] No hex, no pixel literal outside `Metrics.qml`, no `Dank*` widgets, all strings through `I18n`.
- [ ] Follows `dms-colors.json`/portal colour scheme when outside the shell (GTK: `dank-colors.css`; Qt: qt6ct/qtengine); falls back to the toolkit default without Dux.
- [ ] Documented niri window rule snippet and layer namespace (`<project>:<surface>`) if any.

Then run the audit loop: [../dux-audit/SKILL.md](../dux-audit/SKILL.md).
