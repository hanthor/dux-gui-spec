---
name: decorations-csd-ssd
description: How niri negotiates window decorations (xdg-decoration, prefer-no-csd, tiled state) and how GTK4, Qt and QML apps should respond - when to draw a title bar, corner rules, header bars. Use when an app shows double title bars, wrong corners, a missing title bar, or when building a custom window chrome.
---

# Skill: decorations (CSD vs SSD) on niri

## What niri does (verified in docs)
- Default (no `prefer-no-csd`): clients keep their own decorations (CSD). niri draws focus ring/border *behind* them as a solid rectangle.
- `prefer-no-csd` in config: niri asks clients to omit CSD via xdg-decoration and sets the **tiled** state; clients that negotiate SSD get a ring/border *without* a solid background. Clients that explicitly demand CSD are honoured. Restart apps after toggling (Configuration:-Miscellaneous.md:99-113).
- niri advertises `zxdg_decoration_manager_v1` only when `prefer-no-csd` is set (Development:-Releasing-niri.md:145): without it a client cannot negotiate SSD at all and always draws its own chrome.
- `tiled-state` window rule overrides the tiled flag (Window-Rules.md:1001-1020): tiled clients are expected to square corners and hide CSD shadows; terminals drop size-snapping.
- `draw-border-with-background` rule fixes apps without xdg-decoration (Window-Rules.md:843-852).
- niri draws **no title bars**: "SSD" on niri means "no client chrome, ring/border only". Maximize-to-edges tells the client it is maximized; it should square corners.

## Client rules
1. Ask the toolkit for the default; never force CSD or SSD.
2. If the compositor does not decorate, draw your own header (header bar / `DWindowHeader`). If it does, collapse yours: DCommon computes `compositorDecorated = controls !== null && !Host.ownWindowDecorations` and hides window buttons (DWindowHeader.qml:23,101-117); the settings window then uses layout "integrated" (SettingsModal.qml:57-63).
3. Never show minimize on a tiling compositor (`Compositor.supportsMinimize`).
4. Window corners come from the compositor rule, not your CSS: DMS writes `window-rule { geometry-corner-radius N; clip-to-geometry true; tiled-state true; draw-border-with-background false }` so tiled apps match shell radii (NiriService.qml:1353-1358, see audits/dms-niri-service.md).
5. Do not add drop shadows around tiled windows.

## Toolkit notes
| Toolkit | Do | Verified? |
|---------|----|-----------|
| GTK4 + libadwaita | keep `AdwHeaderBar` in content; it is part of the app's design. Plain `Gtk.Window` gets SSD (no title bar) when niri has `prefer-no-csd`. | template runs; behaviour under niri `prefer-no-csd`: unverified |
| GTK4 plain | `Gtk.HeaderBar` titlebar widget is CSD; fine, but test with `prefer-no-csd` | unverified |
| Qt Widgets / Quick | use the stock frame; Qt negotiates xdg-decoration; do not set `Qt::FramelessWindowHint` to draw a fake bar (lint flags it) | Dux's own code sets Frameless only when `Compositor.desktop === "kde"` and ownDecorations (FloatingWindowControls.qml:13-25) |
| Quickshell `FloatingWindow` | see components/floating-window.md | read |
| Electron | Application-Issues.md covers Wayland flags | docs |
| SDL2 games | niri works around an SDL2 bug when `prefer-no-csd` is on (Misc.md:109-111) | docs |

Known app bugs listed by niri: WezTerm picks a wrong size when tiled (comment out `prefer-no-csd`), OBS needs `min-width` rule under SSD (Window-Rules.md:1177-1181).
