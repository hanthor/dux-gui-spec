# DCommon widgets (Material 3 controls) - what exists, key props

**Kind**: shell-native and Quickshell-runtime apps. Import `qs.DCommon.Widgets`
(`dux-qml-common/DCommon/Widgets`). Old `Dank*` names in `qs.Widgets` are deprecated shims
(`Widgets/DankIcon.qml` is a one-line wrapper that logs a deprecation).

| Widget | Key props | Notes |
|--------|-----------|-------|
| `DButton` | `text`, `iconName`, `variant` filled/outlined/tonal, `shape` round, `danger`, `busy`, `buttonHeight` (`Style.buttonHeightXS/S/M`), `tooltipText` | label buttons; use `DIconButton`/`DActionButton` for icon-only |
| `DToggle` | `checked`, `text`, `description`, signal `toggled(bool)` | M3 switch |
| `DSlider` | `value/minimum/maximum/step`, `unit`, `showValue`, `startIcon/endIcon` | |
| `DTextField` | `text`, `placeholderText`, `labelText`, `outlined`, `isError`, `supportingText`, `leftIconName`, `showClearButton`, `showPasswordToggle` | `DSearchField` for search |
| `DDropdown` | `text`, `description`, `currentValue`, `options`, `optionValues`, `enableFuzzySearch` | |
| `DDialog` | `title`, `supportingText`, `actions`, `headerActions`, `windowControls`, `maximumWidth` (560) | dialog radius 28 |
| `DCard` | `title`, `tone`, `clickable`, signal `clicked` | tone-aware `contentColor`/`accentColor` |
| `DListView/DGridView/DFlickable` | | use instead of raw ListView/Flickable (upstream AGENTS.md rule) |
| `DNavigationBar` | `model`, `currentIndex`, `orientation`, signal `activated(int)` | M3 nav rail/bar |
| `DWindowHeader` | `controls`, `title`, `subtitle`, `closeVisible` | collapses under compositor decorations |
| `StateLayer` | `stateColor`, `cornerRadius`, `enableRipple` | hover/press layers; takes clicks |
| `DIcon` | `name` (Material Symbols ligature), `size`, `color`, `filled` | names: ../reference/material-symbols-names.txt |
| `StyledText`, `StyledRect` | | theme-aware Text/Rectangle |

Prop lists read from `dux-qml-common/DCommon/Widgets/<Name>.qml` (non-private `property` lines).
Full inventory: `ls dux-qml-common/DCommon/Widgets` (about 100 files incl. `DTimePicker`, `DMonthGrid`,
`DReorderList`, `DCarousel`, `DSplitter`, `DSparkline`, `M3WaveProgress`).
