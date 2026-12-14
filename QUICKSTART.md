# Quickstart: zero to a Dux-native piece or a well-behaved app

Pick a lane; each ends with a check you can run. "Verified" says exactly what was executed on 2026-12-14
(host: Ubuntu 24.04, GTK 4.24, libadwaita 1.10, Qt 6.4.2, headless sway as the Wayland test compositor; **no live niri or Dux
shell was available**, see [reference/unverified.md](reference/unverified.md)).

## Lane A - Dux plugin (QML)
```bash
mkdir -p ~/.config/dms/plugins && cp -r templates/dms-widget-plugin ~/.config/dms/plugins/NiriWorkspaceHint
python3 -I scripts/validate-plugin.py ~/.config/dms/plugins/NiriWorkspaceHint     # manifest rules
scripts/lint-app.sh ~/.config/dms/plugins/NiriWorkspaceHint                        # qmlformat parse, Theme tokens, i18n, icons
dms ipc call plugin-scan scan      # or Settings > Plugins > Scan; then add the widget to a bar section
dms ipc call plugins reload niriWorkspaceHint       # hot-reload after an edit (`plugin-scan reload <id>` is equivalent; both exist, see reference/open-questions.md #2)
```
Details: [skills/dux-plugin-authoring](skills/dux-plugin-authoring/SKILL.md). **Verified**: `validate-plugin.py` clean on the template and on
15 of 17 upstream examples (2 lack `capabilities`), `qmlformat` parses it, `check-icons.sh` clean. **Not verified**: loading in a running `dms`.

## Lane A2 - Dux theme
```bash
cp templates/dux-theme/theme.json mytheme.json && $EDITOR mytheme.json
python3 -I scripts/validate-theme.py mytheme.json
# Settings > Theme & Colors > Custom > mytheme.json   (or customThemeFile in ~/.config/dms/settings.json)
```
**Verified**: validator (19 colors x dark/light, hex, contrast) on the template and a bad fixture. **Not verified**: application in Dux.

## Lane B - GTK4 / libadwaita app
```bash
python3 templates/gtk4-python/main.py            # needs python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1
sudo install -Dm644 templates/gtk4-python/org.example.NiriDemo.desktop /usr/local/share/applications/
desktop-file-validate templates/gtk4-python/org.example.NiriDemo.desktop
scripts/lint-app.sh templates/gtk4-python
```
GNOME widgets/Blueprint/Flatpak depth: sibling `gnome-gui-spec`; Dux delta: [skills/gtk4-app-on-niri](skills/gtk4-app-on-niri/SKILL.md).
**Verified**: ran under headless sway, `app_id` = `org.example.NiriDemo`, window 1276x693; lint clean; desktop file valid. In niri: `niri msg pick-window`.

## Lane C - Qt / QML app
```bash
cmake -S templates/qt-quick -B build -GNinja && ninja -C build       # Qt >= 6.4, qt6-declarative-dev + qml6-module-qtquick(-controls)
QT_QPA_PLATFORM=wayland ./build/niri-qt-demo
```
[skills/qt-qml-app-on-niri](skills/qt-qml-app-on-niri/SKILL.md) (also covers the Quickshell-runtime route used by Dux Files).
**Verified** with Qt 6.4.2 (QML modules extracted from Ubuntu debs into a scratch dir and `QML_IMPORT_PATH`): built, ran under headless sway, `app_id` = `org.example.NiriQtDemo`.
`loadFromModule` (Qt >= 6.5) is noted in `main.cpp`, not exercised. Quickshell-runtime lane: **not built** (needs Qt 6.8 + dux-qt-base).

## Lane D - Rust layer-shell client
```bash
# system libgtk4-layer-shell-dev, or build github.com/wmww/gtk4-layer-shell (meson; needs wayland-protocols)
cd templates/rust-layer-shell && cargo build
WAYLAND_DEBUG=client ./target/debug/niri-layer-shell-example 2>&1 | grep -E 'get_layer_surface|set_anchor|set_exclusive_zone'
```
[skills/rust-layer-shell-client](skills/rust-layer-shell-client/SKILL.md). **Verified**: `cargo build` (gtk4 0.11.5, gtk4-layer-shell 0.8.1) and a run under headless sway printed
`get_layer_surface(... 2, "example:bar")`, `set_anchor(13)`, `set_exclusive_zone(36)`, `set_keyboard_interactivity(0)`. Not run on niri.

## Everyone: before calling it done
- [ ] `scripts/lint-app.sh <dir>` clean (or each finding understood); deeper pass [skills/dux-audit](skills/dux-audit/SKILL.md)
- [ ] app-id == desktop file name; window usable at 480 px wide (compact single-column apps may go down to 360); works with no tray
- [ ] colors only from tokens / named colors; flip dark/light and change the wallpaper: it follows ([skills/theming-matugen](skills/theming-matugen/SKILL.md))
- [ ] layer surfaces have a namespace; `niri msg layers` shows it; a fullscreen window does not leave your overlay stranded
- [ ] packaging: [skills/packaging](skills/packaging/SKILL.md); plugins/themes: [skills/dux-registry-publishing](skills/dux-registry-publishing/SKILL.md)
