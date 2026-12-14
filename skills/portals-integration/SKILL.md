---
name: portals-integration
description: How apps and shells integrate with niri's session services - xdg-desktop-portal-gnome/gtk routing (niri-portals.conf), file chooser, screencast, Global Shortcuts, notifications, polkit, secrets, autostart and single-instance D-Bus activation. Use when file dialogs, screen sharing, notifications or global hotkeys do not work on niri, or when writing a portal backend or sandboxed app.
---

# Skill: portals and session services on niri

## Routing (resources/niri-portals.conf, verbatim keys)
`[preferred] default=gnome;gtk;` `Access=gtk` `Notification=gtk` `Secret=oo7-portal;gnome-keyring`.
- `xdg-desktop-portal-gnome`: screencast (required), and file chooser **via nautilus** since 47; if nautilus is absent set `org.freedesktop.impl.portal.FileChooser=gtk;`.
- `xdg-desktop-portal-gtk`: fallback for the rest. Portals need niri run as a session (`niri-session`/display manager).
- Never set `GDK_BACKEND` globally: breaks the screencast portal (Important-Software.md).
- A shell/app may register its **own** FileChooser backend: Dux Files ships `assets/portal/dfiles.portal`
  (`DBusName=org.freedesktop.impl.portal.desktop.dfiles`, `Interfaces=org.freedesktop.impl.portal.FileChooser;`) plus a D-Bus service file.

## What apps should call
| Need | Use | Not |
|------|-----|-----|
| open/save file | FileChooser portal (`GtkFileDialog`, `QFileDialog` w/ xdg portal) | custom X11-era dialogs |
| open URL/file | OpenURI / Launcher | `xdg-open` in a sandbox |
| notify | `org.freedesktop.Notifications` (native) or Notification portal (sandbox) | tray balloons |
| screen capture | ScreenCast portal + PipeWire; or `ext-image-copy-capture` | X11 grabs |
| global hotkeys | **GlobalShortcuts portal** (niri "next release" docs; needs xdg-desktop-portal-gnome + `gnome-control-center` or DMS >= 2.2 for the confirm/config UI) | `XGrabKey` |
| auth elevation | polkit (`pkexec`) with an installed agent; Dux Files ships a `.policy` and offers "Retry as administrator" | `sudo` in a terminal |
| secrets | Secret portal / libsecret | files |
| settings | Settings portal (`org.freedesktop.appearance`) | reading dconf directly in a sandbox |

## Session services niri expects you to bring (Important-Software.md)
notification daemon, polkit agent, secret service, portals, and (for X11 apps) `xwayland-satellite`. A full
shell (DMS) provides notifications, polkit (`Services/PolkitService.qml`), lock, idle, bar, launcher; it
does **not** replace portals.

## Autostart and single instance
niri's `niri.service` pulls `xdg-desktop-autostart.target`; use an autostart `.desktop` or a user unit
`WantedBy=graphical-session.target` (DMS ships `assets/systemd/dms.service`: `ExecStart=dms run --session`,
`PartOf/After=graphical-session.target`). Use D-Bus activation (`GApplication`, or own a well-known name) so launching twice raises
the first window instead of opening a second (Dux Files: `dfiles open` + `dev.duxlabs.files` desktop actions).

## Sandboxed apps
`--socket=wayland`, `--socket=fallback-x11` (never bare `x11`), `--device=dri`, `--share=ipc`. Portals need no
finish-args (Dux Files README: "Portals need no finish-args"). See [../packaging/SKILL.md](../packaging/SKILL.md).
