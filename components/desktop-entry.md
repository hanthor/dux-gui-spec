# Desktop entry + app-id (regular apps)

**Kind**: regular app. On niri the **app-id is the only stable window identity**; window rules, launchers,
portals and DMS's dock/task switcher key on it, and it must equal the desktop file basename.

| Toolkit | How app-id is set | Verified |
|---------|-------------------|----------|
| GTK4 | `application_id` of `Adw.Application`/`Gtk.Application` | templates/gtk4-python run under sway: `app_id: org.example.NiriDemo` |
| Qt | `QGuiApplication::setDesktopFileName("org.example.NiriQtDemo")` | templates/qt-quick: app_id matched |
| Quickshell app | `//@ pragma AppId <id>` in shell.qml + desktop file `StartupWMClass=<id>` (dev.duxlabs.files: shell.qml:5, assets/dev.duxlabs.files.desktop); required: `lint-app.sh` fails a QML app without it | read only; see skills/standalone-quickshell-apps |
| Rust GTK | `Application::builder().application_id(...)` (walker: `dev.benz.walker`, main.rs:81-82) | read only |

Checklist: reverse-DNS id; `Icon=` set; `StartupNotify=true`; `Categories`; `MimeType` only for what you open;
`Actions=new-window` pattern (Dux Files). Find the id niri sees: `niri msg pick-window`.
