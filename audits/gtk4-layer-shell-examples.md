# Audit: gtk4-layer-shell examples (C, Python) - reference for GTK4 layer clients

> **Kind**: library examples
> **Source**: https://github.com/wmww/gtk4-layer-shell @ shallow clone 2026-12-14 · **Audited**: 2026-12-14 · **Toolkit**: GTK4 + C/Python/Vala; built locally (libgtk4-layer-shell 1.3.0, meson, introspection off)

## Key patterns
### The 6-call recipe
- **Where**: `examples/simple-example.c:11-45`
- **Snippet**: `gtk_layer_init_for_window(w); gtk_layer_set_layer(w, GTK_LAYER_SHELL_LAYER_TOP); gtk_layer_auto_exclusive_zone_enable(w); gtk_layer_set_margin(w, GTK_LAYER_SHELL_EDGE_LEFT, 40); gtk_layer_set_anchor(w, edge, TRUE); gtk_window_present(w);` (keyboard mode NONE is the default, :20)
- **Why**: init before presenting; `auto_exclusive_zone_enable` turns an anchored window into a bar.

### Python needs the library loaded first
- **Where**: `examples/simple-example.py:1-12`, `linking.md`
- **Snippet**: `from ctypes import CDLL; CDLL('libgtk4-layer-shell.so')` **before** `import gi`
- **Why**: libgtk4-layer-shell must load before libwayland-client (linking.md TL;DR) or windows come out as ordinary toplevels. C: list it first in meson `dependencies`; else `LD_PRELOAD`.

### Session lock example
- **Where**: `examples/session-lock.c`, `session-lock.py` (ext-session-lock via the same library)

### Compositor support statement
- **Where**: `README.md` "Supported Desktops": supported on wlroots, Smithay-based (COSMIC; niri is Smithay-based), Mir, KDE; **not** GNOME-on-Wayland or X11.
- Project policy: AI-written production code is not accepted (README "AI policy").

## Vitals
| Property | Value |
|----------|-------|
| API shape | `gtk_layer_*` functions on a `GtkWindow` |
| build | meson; needs wayland-protocols (not packaged on the audit host: built from the 1.38 tag into a scratch prefix) |

## Verification performed
Built the library, then ran templates/rust-layer-shell (gtk4-layer-shell crate 0.8.1 over it) under headless sway: `get_layer_surface(... 2, "example:bar")`, `set_anchor(13)`, `set_exclusive_zone(36)`, `set_keyboard_interactivity(0)`.
