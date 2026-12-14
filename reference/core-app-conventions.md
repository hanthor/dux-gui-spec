# Core-app conventions: the Dux house style, measured

Synthesis of [core-apps/](core-apps/) (bar/dock, launcher, control center, notifications, OSD, lock screen, settings, Dux Files, colour flow).
Every number is cited in the per-app page; evidence counts below come from `grep` over `dux-shell@7c1023d` and `dux-files@e45db21` on 2026-12-14.
Defaults assumed: density comfortable, expressive style, dpr 1. "Core apps agree" = at least 3 of the 8 surfaces use the value.

## Evidence that tokens are the rule
Numeric literals vs token expressions on `spacing|radius|margins|padding` lines, `font.pixelSize`, `size`/`iconSize` (QML under each module):

| Surface | space literal / token | font literal / token | icon size literal / token |
|---|---|---|---|
| bar (`DBar`) | 4 / 120 | 3 / 66 | 1 / 43 |
| dock | 3 / 32 | 0 / 17 | 7 / 1 (icon size is a user setting) |
| control center | 0 / 90 | 0 / 37 | 0 / 65 |
| notifications | 0 / 34 | 0 / 9 | 0 / 5 |
| launcher | 0 / 56 | 0 / 28 | 0 / 17 |
| OSD | 0 / 6 | 0 / 9 | 0 / 5 |
| lock screen | 0 / 29 | 0 / 15 | 0 / 18 |
| settings | 1 / 451 | 0 / 231 | 9 / 136 |
| Dux Files | 0 / 105 | - | - |

Surface-specific sizes (336, 620, 264, 308, 400...) are not scattered in widgets: each surface owns a `*Metrics` singleton (`BarMetrics`, `CcMetrics`, `NotificationMetrics`, `LauncherMetrics`, `DashMetrics`, `LockMetrics`, `SettingsMetrics`, `FileBrowserMetrics`) built from `Theme` tokens. Copy that: one small `Metrics.qml` singleton per plugin/app.

## The house style (numbers that recur)
| Aspect | Value | Evidence |
|---|---|---|
| Gap scale | 2 / 4 / 8 / 12 / 16 / 24 only | all surfaces |
| Surface padding | 16 popouts and settings rows (`spacingL`), 12 cards, windows' outer inset 12 (`windowInset`), settings page 40 x 32 | CC 16, notifications 12, settings 20 x 16, Files 12 |
| Window / popout / popup corner | 16 (`cornerRadiusL`, `windowRadius`) | bar surface, popups, settings pane, Files pane, popouts |
| Grouped rows | outer 16, inner 4, gap 2 | settings groups, launcher rows, notification cards |
| Interactive pills | fully round (`fullRadius`), pressed corner 8 | bar widgets, search, OSD, CC tiles, lock field |
| Tall tiles / dialogs | 28 (`cornerRadiusXL`) | CC tall tiles, dialogs, dash surface |
| Control heights | 28 / 32 / 40 / 56 (`buttonHeight*`); 48 for large search fields; 40 icon buttons | topbar, launcher chips, CC rows |
| Row heights | 56 one-line, 72 two-line, 40 menu items | settings, launcher, CC detail, bar popouts |
| Avatar / leading icon | 36 (`avatarSize`); glyph 20-24 inside; 16 in dense pills | launcher, notifications, settings nav |
| Icon sizes | 16 / 20 / 24 / 32 (+ 48 for empty states and launcher grid) | everywhere |
| Type | 14 body and titles (Medium), 12 secondary, 16 section/empty-state/lock details, 20 lock date, 28 page titles | settings, CC, notifications |
| Title weight | Medium (500); Bold is rare (bar 2, control center 1, launcher 1 uses per module) | 137 Medium vs 4 Bold uses over bar, CC, notifications, launcher, lock, settings |
| Borders | 1 px `outline` (2 px focused/active), focus ring 1.5 px at +3 offset in `primary` | `Theme.outlineWidth*`, `focusRing*` |
| Elevation | one level: 2 for popouts/OSD, 3-4 for notifications; no shadow on tiled windows | bar, OSD, notifications |
| Motion | spatial 350 (fast) / 500 (default) ms with overshoot, effects 150-200 ms; enter scale 0.92; press 0.98 | CC, notifications, dock, settings |
| Selection | tonal container (`Theme.selectedContainer`) or state layer 0.08/0.10; focus ring only for keyboard focus | settings sidebar (`SettingsMetrics.selectedRowColor`), state layers elsewhere |
| Empty state | centred icon (32 CC, 48 notifications; `onSurfaceVariant`) over a Medium 16 sentence; plain text inside lists | notifications, CC, launcher, Files |
| Escape | steps back one level, then closes | settings, launcher, CC, dash, notifications |
| Min window width | 480-500; compact layout below ~836 (settings) | Files 480, settings 500, launcher micro 500 |

Window pattern for regular apps (Dux Files, Settings): hostSurface fill (optionally translucent + blur), 12 px inset, rounded 16 panes inside, sidebar 240-336 wide, header/topbar controls 40 high with 8 spacing, content max 920 for forms, own title bar only when the compositor offers none.

## HIG vs practice
"HIG" = written guidance: this spec's earlier pages, `SKILL.md` defaults, `dux-qml-common/SHAPES.md`, upstream docs, Material 3 baselines.

| Written rule | Practice in core apps | Verdict |
|---|---|---|
| "Apps must work at 360 px wide" (SKILL.md) | Settings min 500 (`SettingsMetrics.windowMinWidth`), Files min 480 (`smallBreakpoint`), launcher micro 500; below ~836 settings turns single-pane | Resolved rule: **480 is the minimum width Dux apps design for** (a 1/3 niri column at 1440p; compact layout below 836). 360 is the narrowest the platform supports, an option for compact single-column apps only, never required |
| "No pixel literals" (SKILL.md) | None in widgets, but named literals in per-surface `*Metrics` singletons | Refine: literals allowed only in one Metrics singleton; lint now flags literals in spacing/radius/margins/padding/size |
| Cards radius 12 (SHAPES.md, earlier token page) | Dash cards 12, but popouts/windows/settings pane 16 and grouped rows 16 outer / 4 inner | 12 is for free-standing cards only |
| Material 3 touch target 48 | Buttons 40 / 32 / 28 high; only rows and CC tiles reach 48-64 | Desktop density wins; use 48 only for touch/list rows |
| M3 search bar 56 | Launcher/settings search 48 (`fieldHeightLarge`), lock field 56 | 48 for in-window search |
| `Theme.sliderTrackHeight` 16, handle 28 (token table) | Expressive style: 24/36 for S; CC strips 32 (`stripTrackHeight`) | Tokens are the Classic style; expressive is default |
| "Use `Theme.shortDuration`/`standardEasing`" (plugin-era API) | Shell uses `expressiveDurations` + `expressiveCurves`; legacy values marked "plugin compat" (`Theme.qml:1034-1042`) | Use expressive tokens in new code |
| "Apps follow `fontScale` via `Theme.fontSize*`" | `StyledText` default is a fixed 14 (`Appearance.fontSize.normal`) | Always set `font.pixelSize` from a token or the default will not scale |
| Notification "default timeout" is server-defined (freedesktop) | 5 s low/normal, critical never expires | Match: 5000 / 5000 / 0 |
| OSD "Top for chrome, Overlay to beat fullscreen" | OSD defaults to Overlay, notifications and launcher to Top | OSD is transient feedback: Overlay is the practice |
| Hide minimise on tiling | Settings/Files hide it when the compositor tiles; own header only when no compositor decoration | Matches |
| GNOME HIG: symbolic freedesktop icons | UI glyphs are Material Symbols Rounded ligatures via `DIcon`; only app/file-type icons come from the icon theme | Platform difference: GTK apps keep symbolic icons, QML apps use `DIcon` |
| Header bars carry the title | Window title lives in the (optional) compositor/own title bar; Files tab band + topbar replace a header bar; settings has a page title row of 72 | No libadwaita-style header bar in core apps |

## Using this
Follow [../skills/dux-look-and-feel/SKILL.md](../skills/dux-look-and-feel/SKILL.md) for the build checklist; exact tokens in [../tokens/design-tokens.md](../tokens/design-tokens.md). Least certain values: anything marked "dense/compact" (only comfortable density was computed), dock indicator sizes (setting-dependent), and OSD slider track height (not extracted).
