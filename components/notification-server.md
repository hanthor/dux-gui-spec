# NotificationServer (notification daemon UI)

**Kind**: shell-native. niri ships no notification daemon (Important-Software.md); a shell
that owns `org.freedesktop.Notifications` replaces mako/swaync.
`Quickshell.Services.Notifications.NotificationServer` with capability flags; DMS sets `keepOnReload: false`, `actionsSupported`, `actionIconsSupported`,
`bodyHyperlinksSupported`, `bodyImagesSupported`, `bodyMarkupSupported`, `imageSupported`,
`inlineReplySupported`, `persistenceSupported` all true (Services/NotificationService.qml:724-735). Popups: one `PanelWindow` on layer Top (Overlay when
a fullscreen window needs it), namespace `dms:notification-popup`, `keyboardFocus: None`
(Modules/Notifications/Popup/NotificationPopupManager.qml:53-55). Privacy: DMS emits a niri
`layer-rule { match namespace="^dms:notification-popup$"; block-out-from "screencast" }`
when the user hides popups from screen sharing (NiriService.qml:1273-1282).
Apps do not talk to this directly: they use `org.freedesktop.Notifications`
(or the Notification portal when sandboxed; niri-portals.conf routes it to gtk).
