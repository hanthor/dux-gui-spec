# Onboarding

**Humans**: read [README.md](README.md), then [skills/dux-native-ness/SKILL.md](skills/dux-native-ness/SKILL.md), then pick a lane in [QUICKSTART.md](QUICKSTART.md).
**Agents**: load [SKILL.md](SKILL.md) only.

## The mental model (one screen)
1. **Dux** (formerly DankMaterialShell, reference/dux-history.md) = Quickshell QML UI + Go backend (`dms`), Material 3 theming via matugen. Everything the user sees on the desktop that is not an app is QML in `quickshell/` of github.com/duxlabs-dev/dux-shell.
2. **niri** = scrollable-tiling compositor. It owns windows, workspaces, rules, layer-shell stacking; it draws no widgets. Docs: github.com/niri-wm/niri `docs/wiki`.
3. Two app kinds: **Dux-native pieces** (plugins, widgets, themes, settings, OSD, lock) and **regular apps** (GTK4, Qt/QML, Rust) that must not assume a tray, a titlebar or a window position.
4. Primary docs: https://duxlabs.dev/docs (v2.1 current, 2.2 next). In-repo plugin skill: `.agents/skills/dms-plugin-dev` in dux-shell.

## Set up a local checkout for verification (all optional)
```bash
git clone --depth 50 https://github.com/duxlabs-dev/dux-shell      # source of truth for QML/Go
git clone --depth 1  https://github.com/niri-wm/niri                # docs/wiki, niri-ipc
sudo apt install qt6-declarative-dev-tools sway shellcheck jq      # qmlformat, headless Wayland test compositor
```
Headless test compositor used for the verified lanes: `WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=pixman sway -c /dev/null`,
then run an app with `WAYLAND_DISPLAY=wayland-1` and read `swaymsg -t get_tree` (app_id) or `WAYLAND_DEBUG=client` (layer-shell requests).
