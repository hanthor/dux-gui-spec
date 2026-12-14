# FloatingWindow (regular top-level window in QML)

**Kind**: both (shell settings windows, and QML-based apps like Dux Files).
`Quickshell.FloatingWindow` creates an xdg-toplevel: it tiles in a niri column
like any app. DMS wraps it as `DFloatingWindow` (`quickshell/Widgets/DFloatingWindow.qml:8-50`):
`color: "transparent"` + own surface rectangle, `fittedWidth()/fittedHeight()/fittedMinimumSize()`
clamp the preferred size to the opening screen (`WindowFit.js`).

Required behaviours under a tiling compositor:
- Set `title`, `minimumSize` (SettingsModal.qml:242-244). Niri can make the column narrower than your preferred width; the layout must survive the minimum.
- Do not offer minimize: `Compositor.supportsMinimize` is `!tiling`, and tiling is detected from `NIRI_SOCKET` (DCommon/Common/Compositor.qml:7-14).
- Draw your own title bar only when the compositor does not: `Host.ownWindowDecorations` (bound to a user setting, shell.qml:50); `DWindowHeader.compositorDecorated` collapses the header when the compositor decorates (DWindowHeader.qml:23-25). See [../skills/decorations-csd-ssd/SKILL.md](../skills/decorations-csd-ssd/SKILL.md).
- Dragging: `targetWindow.startSystemMove()` (FloatingWindowControls.qml:9,31), never manual `x/y`.
- Dialogs with a parent float automatically in niri; independent windows tile.
