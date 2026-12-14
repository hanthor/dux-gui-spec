# Tokens: spacing, type, icon sizes, radius

> The exact, complete table (all sizes, motion, elevation, which property supplies each) is [design-tokens.md](design-tokens.md); this page is the short form. Values missing below: `fontSizeDisplay` 36, `fontSizeDisplayLarge` 57, `buttonHeightXXS` 28, `cornerRadiusXXS` 2.

Source of truth: `quickshell/Common/Theme.qml` in duxlabs-dev/dux-shell
(formerly AvengeMedia/DankMaterialShell; see [../reference/dux-history.md](../reference/dux-history.md)),
checked at v2.2-beta. Plugins and shell code use `Theme.*`; apps that embed the
DCommon library see the same numbers through `Style.*`
(`dux-qml-common/DCommon/Common/Style.qml`, fallbacks shown there).

## Spacing (px, `Theme.spacing*`, Theme.qml:1276-1281)

| Token | px | Use |
|-------|----|-----|
| `spacingXXS` | 2 | hairline gaps |
| `spacingXS` | 4 | icon-to-label in a pill |
| `spacingS` | 8 | tight rows |
| `spacingM` | 12 | default padding / pill horizontal padding is `spacingM * 2` total |
| `spacingL` | 16 | section padding (matches niri's default `gaps 16`) |
| `spacingXL` | 24 | page padding |

`Style` (DCommon) has no `spacingXXS`; use XS as the floor in code shared with apps.

## Font sizes (`Theme.fontSize*`, Theme.qml:1283-1288, scaled by `SettingsData.fontScale`)

`fontSizeXSmall` 10, `fontSizeSmall` 12, `fontSizeMedium` 14, `fontSizeLarge` 16,
`fontSizeXLarge` 20, `fontSizeXXLarge` 28 (values at fontScale 1). Wrong names
that do not exist: `fontSizeS`, `iconSizeS` (upstream THEME_REFERENCE.md).

## Icon sizes (Theme.qml:1292-1295)

`iconSizeSmall` 16, `iconSizeMedium` 20, `iconSize` 24, `iconSizeLarge` 32.
Icons in QML are Material Symbols Rounded ligatures (`DIcon { name: "settings" }`);
valid names: [../reference/material-symbols-names.txt](../reference/material-symbols-names.txt),
checked by `scripts/check-icons.sh`.

## Bar and button sizes

`Theme.barHeight` 48 (Theme.qml:1291). Bar-pill content height comes from the host:
use `parent.widgetThickness` inside `horizontalBarPill`, never a literal.
DCommon buttons: `buttonHeightXS` 32, `buttonHeightS` 40, `buttonHeightM` 56
(Style.qml:348-350); dialogs cap at `dialogMaxWidth` 560 (Style.qml:299).

## Corner radius

Material 3 shape scale, multiplied by `radiusStrength/50` (user setting 0-100,
default 50; `dux-qml-common/SHAPES.md`):
XS 4, S 8, M 12, L 16, L-increased 20, XL 28, XL-increased 32, XXL 48; "full" =
half the shorter side. Tokens: `cornerRadiusXXS/XS/S/M/L/XL/XXL`;
`Theme.cornerRadius` aliases M (Theme.qml:1143). Windows: `Theme.windowRadius`
(Theme.qml:1164) - DMS pushes this into niri as `geometry-corner-radius` so
shell surfaces and tiled windows share corners (see
[../audits/dms-niri-service.md](../audits/dms-niri-service.md)).

Rules (SHAPES.md): pills and round controls use `Theme.fullRadius(w,h)`, not a
literal; buttons use `Theme.buttonRadius(...)`; cards 12, dialogs 28 (an in-window modal card counts as a dialog: 28, max width 560; cards inside it 12), text
fields 4, tooltips 4, filter chips 8.

## Motion

Reduced motion is a first-class flag (`Style.reduceMotion`; DIcon/StateLayer
check it). Gate timers and animations on the surface being visible (upstream
dash guide: "gate on `live`"); the shell runs 24/7 (upstream AGENTS.md).

## niri-side numbers an app should expect (niri default-config.kdl)

`gaps 16`, `focus-ring width 4`, `border width 4`, preset column widths
1/3, 1/2, 2/3, `default-column-width { proportion 0.5; }`
(resources/default-config.kdl:115-142, 163, 202). So a freshly opened window is
half a monitor wide: design for about 640-960 px wide columns and a 1/3-width
floor (about 480 px on 1440p-class monitors, less on laptops).
