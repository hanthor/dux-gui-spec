# Core app: Dux Files (file manager, the one non-shell suite app)

> **Source**: https://github.com/duxlabs-dev/dux-files @ e45db21 (`quickshell/Common/FilesMetrics.qml` = `FM:N`, `quickshell/Modules/*`), dux-qml-common @ 416b005 (`DCommon/FileBrowser/FileBrowserMetrics.qml` = `FB:N`). Architecture, Flatpak and portals: [../../audits/dux-files.md](../../audits/dux-files.md). Docs: dux-docs `docs/dfiles/{usage,keyboard,settings}.mdx`. Tokens: [../../tokens/design-tokens.md](../../tokens/design-tokens.md). This is the reference for how a regular app on the Dux toolkit looks.

## Window
- app-id `dev.duxlabs.files`; one `MainWindow : FloatingWindow` per window plus `ChooserWindow` for the portal file chooser (`shell.qml:205,217`). Not layer-shell, no tray; a Go daemon (`dfiles`) keeps running, close behaviour default `hide` (`Common/SettingsData.qml:187`).
- Default size 960 x 640 (`Common/SessionData.qml:10-11`, remembered), minimum 480 x 320 (`FM:11-12` = `smallBreakpoint` x 2/3), clamped to the screen by `WindowFit`. Chooser 860 x 624 (`FB:pickerWidth/Height` = `launcherWidthLarge`, `launcherHeightDefault + 24`).
- Surface `Theme.windowSurface` = `hostSurface` at `floatingWindowTransparency`, blur via `WindowBlur` when the compositor supports it; title = folder name; chrome follows the `windowTitleBars` setting (own buttons only when asked) (`MainWindow.qml:66-80`, `shell.qml:41`).
- Theme from the shell: `$XDG_CACHE_HOME/dms/dms-colors.json` (`Common/Theme.qml:49`), standalone fallback otherwise; typography file `dms-typography.json` is published by the shell for this purpose.

## Layout (top to bottom)
1. Tab band: tab height 40 (`buttonHeightS`), tab width 144-216 (`sidebarWidth 240 x 0.6/0.9`), gap 4, band = tab + 2 x 12 (`FM:63-72`). Up to 9 `Alt+N` tabs.
2. Topbar (`Modules/FilesTopbar.qml`): menu (sidebar toggle), back, forward, path pills, new folder, show hidden (`visibility`/`visibility_off`), view mode, sidebar, `open_in_full` (preview), `splitscreen_vertical_add` (split), search (`search`), `more_vert`. Controls 40 square, spacing 8, groups 4 (`FM:19-21`, `FB:16-17`). Path pill height 32, radius 8, padding 8, icon 16 (`FB:23-27`).
3. Sidebar (left, 240 wide; breakpoint 768 collapses to an overlay; icon rail below 2 rows): sections Places (Home, bookmarks), Devices (drives: Mount/Unmount/Eject/Lock/Unlock), Network mounts / Connect to server, Games, running Jobs (up to 40% of height) (`Modules/BookmarksSection.qml:63`, `DevicesSection.qml:92`, `NetworkMountRow.qml`, `GamesSection.qml`). Row height 40, radius 12, icon box 32 (glyph 20), padding 12, inset 8, row gap 2 (`FB:109-122`). Rail width 72.
4. Pane(s): rounded pane (radius `windowRadius` 16), margin 12 vertical / 16 horizontal, up to two panes with a 12 px splitter (`FB:123-129`); content margin 12, spacing 12 (`FB:14-15`).
5. Preview drawer (Space): min width 240, 35% of window, `previewPaneWidth` 360 in column view; card radius 16, padding 16 (`FB:45-60`).
6. Status bar: 40 high (`FM:statusBarHeight`) with selection/free-space info and jobs button + popover.

## Measurements
| What | px | Source |
|---|---|---|
| List row height / compact | 48 / 36 (`minimumTouchTargetSize` x 1 / 0.75); padding 16; gap 12 | FB:62-66 |
| List icon sizes (zoom 0-5), default 0 | 20, 24, 32, 40, 48, 64 | FB:30-32 |
| Grid icon sizes (zoom 0-7), default 2 | 48, 64, 96, 128, 160, 192, ..., 256; tile padding 12, radius 16, gap 12, name gap 4 | FB:29,31,38-41 |
| Column view pane | 240 wide (min 168, max 600), zoom factors 0.7-1.6, default 2 | FB:34-35,43-44 |
| Context menu | 216 wide (`spacingXL x 9`), margin 16, divider 8, submenu overlap 8 | FB:126-129 |
| Properties label column | 120 (`spacingXL x 5`) | FB:128 |
| Drag ghost | first grid icon size (48) | `FM:dragGhostSize` |
| Overview cards (this-PC page) | 3 columns, min 180 / max 360 wide, aspect 1.3 | `FM:overviewCard*` |

## Interaction
- Typography: names `fontSizeMedium`, secondary columns and status `fontSizeSmall` (`ListingView.qml:102-111`, `FilesPane.qml:729`).
- Drag and drop: plain drag moves on the same drive, copies otherwise (setting), drag-action chips at the pointer (`DragActionChip.qml`). Spring-load delay on folders 700 ms (`FB:149`).
- Dialogs: confirm (delete, empty trash, run executable), rename (`NameDialog`), conflict (side-by-side `ConflictDialog`), compress/extract, credentials, connect server; each a DCommon `DDialog` (max 560 wide, padding 16, radius 28), buttons right-aligned, destructive as `error`.
- Opening a folder that is a search or archive shows inline banners (`FilesPane.qml:704-786`, `fontSizeSmall`).

## Empty and error states
Text placeholders in the listing area: "This folder is empty" (`FilesPane.qml:617`), drives unavailable when the daemon is missing ("Drives are unavailable because %1 is not running", `DevicesSection.qml:100`); toast offering "Import your %1 bookmarks?" with an "Import" action once (`MainWindow.qml:135-136`).

## Keyboard (docs `keyboard.mdx`; `?`/`F1` shows the overlay)
`Return` open (`l` vim), `Shift+Return` new tab, `Alt+Up`/`Backspace` parent, `Alt+Left/Right` history, `Ctrl+L` location, `Ctrl+F`/`/` search, `Ctrl+T/W/Shift+T` tabs, `Alt+1-9`, `F3` split, `F6` switch pane, `F9`/`Ctrl+B` sidebar, `Ctrl+1/2/3` list/grid/column, `Ctrl+H` hidden, `Space` preview, `F2` rename, `Del` trash, `Shift+Del` delete, `Ctrl+Z` undo, `Ctrl+Shift+N` new folder, `Ctrl+I`/`Alt+Return` properties, `Ctrl+,` settings. Optional vim layer.

## Settings
`Ctrl+,`: General, Appearance, Behaviour, Devices on the shared settings toolkit ([settings-app.md](settings-app.md)).
