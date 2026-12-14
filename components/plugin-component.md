# PluginComponent / PopoutComponent (bar widget plugin base)

**Kind**: shell-native. **Imports**: `qs.Common`, `qs.DCommon.Widgets` (or `qs.Widgets`), `qs.Modules.Plugins`.
Source: `quickshell/Modules/Plugins/PluginComponent.qml`, `PopoutComponent.qml`.

| Member | Notes |
|--------|-------|
| `horizontalBarPill`, `verticalBarPill` (Component) | provide both; inside, size with `parent.widgetThickness` |
| `pillIcon`, `pillText`, `pillActive`, `pillIconColor/TextColor` | simple pill without custom Component (PluginComponent.qml:58-63) |
| `popoutContent` (Component), `popoutWidth` 400, `popoutHeight` 0 (auto) | wrap content in `PopoutComponent { headerText; detailsText }` |
| `pillClickAction`, `pillRightClickAction`, `pillMiddleClickAction` | override default popout toggle |
| `pluginId`, `pluginService`, `pluginData` | injected; `pluginData` reactive from saved settings |
| `ccWidgetIcon/PrimaryText/SecondaryText/IsActive`, `ccDetailContent`, signal `onCcWidgetToggled` | Control Center tile (upstream SKILL.md step 9) |
| bar geometry: `axis`, `section`, `barThickness`, `barSpacing`, `isFirst/isLast`, `segmentRole` | read-only context for custom pills |
| `visibilityCommand`, `visibilityInterval` | conditional visibility via a shell command (PluginComponent.qml:41-42) |

PopoutComponent: `headerText`, `detailsText`, `showCloseButton`, `closePopout`, `headerActions`.
Other bases: launcher = plain `Item` with `getItems(query)`/`executeItem(item)`/`signal itemsChanged`/`trigger`;
`DesktopPluginComponent` (`widgetWidth/Height`, `minWidth/Height`, `instanceId`, `instanceData`, `lockScreen`);
`DashTabComponent`, `DashCardComponent` (`live`, `pluginData`, `popoutService`).
Full authoring guide: [../skills/dux-plugin-authoring/SKILL.md](../skills/dux-plugin-authoring/SKILL.md).
