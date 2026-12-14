---
name: dux-native-ness
description: What makes an app or shell piece feel native on a Dux desktop (Dux Shell on the niri compositor) versus a GTK/Qt/Electron port - window model, identity, decorations, tray, theming, portals, keyboard, storage, sizing. Use when designing or reviewing any GUI for Dux, or when an app "looks off" or misbehaves on Dux/niri.
---

# Skill: Dux-native-ness

Dux is the GUI layer; niri is only the compositor underneath and has no HIG or GUI of its own. "Native" means: follow Dux's
conventions (Theme tokens, D* widgets, `dms:` namespaces, matugen colors), behave well in a niri column, take identity and
colors from the session, and assume nothing the session does not provide.
Concepts: [../../reference/niri-concepts.md](../../reference/niri-concepts.md).

| Area | Native behaviour | Port smell | Details |
|------|------------------|-----------|---------|
| Size | Works from 480 px wide (the rule: Dux core apps measure 480-500, Files 480, Settings 500; 360 is only the narrowest the platform supports, for compact single-column apps) up to a full monitor; default column is half a monitor, presets 1/3, 1/2, 2/3 (`resources/default-config.kdl:126-142`) | fixed 1280x800, min width > 480, content clipped when narrow | tokens/spacing-type-radius.md |
| Position | never positions itself | `gtk_window_move`, `setGeometry(x,y,..)`, xdotool/wmctrl | niri-window-rules |
| Identity | reverse-DNS app-id == desktop file name == `StartupWMClass`; stable, unique | app-id `python3`, `electron`, `Main`; changing id between releases | components/desktop-entry.md |
| Decorations | follows xdg-decoration; no fake title bar when SSD is offered; square corners when tiled/maximized | custom CSD drawn on top of compositor decorations; hard-coded rounded corners | decorations-csd-ssd |
| Tray | works fully **without** a tray (bare niri has none); may also expose a StatusNotifierItem because Dux Shell renders a system tray (docs: dms overview; `tray` IPC target) | tray as the only way back to a hidden window; AppIndicator-only apps | components/desktop-entry.md |
| Minimize | not offered (`Compositor.supportsMinimize` is false on tiling) | minimize button / minimize-to-tray as the only way to dismiss | components/floating-window.md |
| Notifications | plain `org.freedesktop.Notifications` with a desktop-entry hint; Dux's server advertises actions, action icons, body markup+hyperlinks+images, inline reply, persistence (NotificationService.qml:724-735), so use actions and `markup` sparingly and degrade gracefully | custom popup windows for transient messages; relying on sound/tray balloons | components/notification-server.md |
| Dialogs | parented (`transient-for`) so niri floats them over their parent | unparented top-level dialogs that open as new columns | Floating-Windows.md |
| Theming | reads portal `color-scheme` and the toolkit palette; recolors live; honours accent/`dank-colors.css` imports | own dark mode toggle that ignores the session; hex literals | theming-matugen |
| Portals | file chooser, open-uri, notifications, screencast, global shortcuts via portals | direct `GtkFileChooserNative` X11 fallbacks, `xdg-open` only, X11 grabs | portals-integration |
| Keyboard | in-app shortcuts on Ctrl/Alt; never claims `Super/Mod`-chords (niri `Mod` is the compositor's) | Super+key app shortcuts; global hotkeys via X11 grabs | portals-integration (Global Shortcuts) |
| Multi-monitor | per-output scale; follows window between outputs without restart | caches scale factor at start | Wayland scale events; niri supports fractional scale (Configuration:-Outputs.md:145) |
| Storage | XDG dirs; GSettings/dconf or a plain file under `$XDG_CONFIG_HOME/<app>`; hot-reload on change | `~/.myapp`, writes at exit only | components/ for shell-owned settings |
| Autostart | `.desktop` in autostart or a `--user` unit `WantedBy=graphical-session.target`; D-Bus activation for single instance | spawns itself from niri config only | niri Integrating-niri.md "Autostart" |
| Screen sharing | sensitive windows can be hidden by a user rule: document the `app-id` so users can `block-out-from "screencast"` | assumes it can hide itself | Screencasting.md |
| Resource use | idle = zero timers (shell runs 24/7) | polling loops, always-on animations | dux-shell AGENTS.md |

Shell-native pieces add: namespace `<project>:<surface>` on every layer surface
(tokens/layer-shell.md), `Theme.*` tokens only, `I18n.tr`/`trFor` for strings,
`IpcHandler` for anything a niri bind might trigger, and gating of timers/animations on visibility.

Lint what is lintable: `scripts/lint-app.sh <dir>`; then run [../dux-audit/SKILL.md](../dux-audit/SKILL.md).
