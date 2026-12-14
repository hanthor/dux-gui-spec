#!/usr/bin/env python3
"""Minimal GTK4/libadwaita app that behaves well under niri.

- application_id == desktop file basename == Wayland app_id, so niri
  `window-rule { match app-id=... }` and launchers can target it.
- Adw.ApplicationWindow keeps its AdwHeaderBar in content regardless of
  niri's `prefer-no-csd` (that option only changes the window frame/shadow
  negotiated through xdg-decoration). Test both settings; see
  skills/decorations-csd-ssd.
- No tray icon, no window positioning, no minimize button assumptions.
"""
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

APP_ID = "org.example.NiriDemo"


class Window(Adw.ApplicationWindow):
    def __init__(self, **kwargs):
        super().__init__(title="Niri Demo", default_width=720, default_height=480, **kwargs)
        # Narrow floor: niri columns can be 1/3 of a monitor.
        self.set_size_request(480, 294)
        header = Adw.HeaderBar()
        page = Adw.StatusPage(
            icon_name="applications-system-symbolic",
            title="Hello niri",
            description="Resize the column with Mod+R; this window keeps working at 480 px.",
        )
        view = Adw.ToolbarView(content=page)
        view.add_top_bar(header)
        self.set_content(view)


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)

    def do_activate(self):
        win = self.props.active_window or Window(application=self)
        win.present()


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
