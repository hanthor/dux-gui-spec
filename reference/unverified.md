# What this spec could not verify (read before trusting a detail)

Resolved items moved to [open-questions.md](open-questions.md) with their sources. What remains:

- Outside-the-shell apps: no Dux doc says how an app obtains `reduceMotion` (shell user setting); the stock-palette hex fallback of `Common/Theme.qml:49-56` is not recorded; whether Qt Quick `Popup` works under Quickshell `FloatingWindow`; niri `open-fullscreen` not re-verified (skills/standalone-quickshell-apps).
- **Nothing here was run inside a live niri or a live DMS.** Templates were run under a headless sway (layer-shell, xdg-shell, app-id) and compiled; see QUICKSTART verification notes. niri-specific behaviour is from its docs/source only.
- DMS plugin templates: manifest validated with `scripts/validate-plugin.py`, QML parsed with `qmlformat`; not loaded by a running `dms`.
- Quickshell docs site pages were unreachable (404); API facts come from quickshell `src/`.
- The Go core socket's wire protocol (methods are listed from `router.go`; framing not documented). Exact IPC function names per DMS version: use `dms ipc list`.
- GTK colours inside Flatpak: whether `~/.config/gtk-4.0/dank-colors.css` is reachable needs `--filesystem=xdg-config/gtk-4.0:ro` (Flatpak convention); Dux documents only the `xdg-cache/dms:ro` override for its own apps.
- Which GTK4 dev release honours `prefer-no-csd` for libadwaita windows (see skills/decorations-csd-ssd).
- Nix modules and the nixpkgs `programs.dux-shell` module are read, not built.
- Qt: sandbox had Qt 6.4.2 (QML modules fetched from Ubuntu debs into a scratch dir). Quickshell-runtime lane (Qt 6.8 minimum, 6.10 advised by the install docs) never built here.
- Core-app measurements ([core-app-conventions.md](core-app-conventions.md)) are computed from QML source at default settings (density "comfortable", dpr 1, `radiusStrength` 50, `fontScale` 1); nothing was screenshotted. Values that depend on a user setting say so.
- Version drift: DMS v2.2-beta (quickshell/VERSION), niri 26.4.0 + "next release" doc text, as of 2026-12-14.
