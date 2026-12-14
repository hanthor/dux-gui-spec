---
name: gtk4-app-on-niri
description: Make a GTK4/libadwaita app behave natively under niri and DMS - app-id, sizing floor, decorations, color sync via dank-colors.css, portals, no tray, Flatpak - and which skill covers the GNOME-side details. Use when building or adapting a GTK4/Adw app for niri, or auditing one that looks wrong there.
---

# Skill: GTK4 / libadwaita app on niri

The GNOME HIG-level work (widgets, Blueprint, preferences, Flatpak manifests) lives in the sibling
**gnome-gui-spec** (`/skills/gnome-gui`); do that first. This page is only the **niri delta**.

## Delta checklist
1. **app-id** = `application_id` = desktop file basename (templates/gtk4-python: verified `app_id` under sway).
2. **Size floor 480x294** (`set_size_request`; the Dux rule - core apps measure 480-500, and a niri column can be 1/3 of a monitor; 360 only for a compact single-column app); adaptive layout via `AdwBreakpoint`.
3. **Decorations**: keep `AdwHeaderBar`; do not add a second title bar; no minimize assumptions (decorations-csd-ssd).
4. **Colors**: named libadwaita colors only. On DMS, `~/.config/gtk-4.0/dank-colors.css` recolors via the user's gtk.css import
   (theming-matugen). Do not override `accent_bg_color` etc. in app CSS. Light/dark through `Adw.StyleManager` - it follows the portal.
5. **No tray**: do not depend on `GtkStatusIcon`/AppIndicator; background mode uses notifications and a re-launchable window.
6. **Dialogs** transient-for the main window (niri floats them). Use `AdwDialog`/`GtkFileDialog` (portal-backed).
7. **IM**: GTK 4.20 stopped handling dead keys/Compose itself on Wayland; users need an IME or `GTK_IM_MODULE=simple` set in the *session*, not niri's `environment {}` (Application-Issues.md).
8. **Layer-shell client** (launcher, OSD, panel): gtk4-layer-shell with namespace; fall back to a normal window when unsupported (walker pattern; layer-shell-surfaces).
9. **Never** set `GDK_BACKEND` in your Flatpak/desktop file (breaks portals/screencast).
10. Verify: `scripts/lint-app.sh .`; run under niri and `niri msg pick-window`.

## Minimal run (verified lane)
[../../templates/gtk4-python](../../templates/gtk4-python): `python3 main.py` (needs GTK4 + libadwaita 1.x typelibs) shows an
Adw window with app-id `org.example.NiriDemo`; install the `.desktop` file to make launchers/rules work.

## Real example
walker (GTK4 + gtk4-layer-shell, Rust): audits/walker.md. gtk4-layer-shell C/Python examples: audits/gtk4-layer-shell-examples.md.
