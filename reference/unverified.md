# What this spec could not verify (read before trusting a detail)

- **Nothing here was run inside a live niri or a live DMS.** Templates were run under a headless sway (layer-shell, xdg-shell, app-id) and compiled; see QUICKSTART verification notes. niri-specific behaviour is from its docs/source only.
- DMS plugin templates: manifest validated with `scripts/validate-plugin.py`, QML parsed with `qmlformat`; not loaded by a running `dms`.
- Dux docs (duxlabs.dev/docs v2.1) were fetched through a summarizing fetcher, not read verbatim; pages not fetched: plugins-overview, installation, cli, advanced-configuration, icon-theming, compositor-blur, keyboard-navigation, plugin registry repo contents. Docs vs source differ on plugin IPC (see reference/dms-ipc.md).
- Quickshell docs site pages were unreachable (404); API facts come from quickshell `src/`.
- Go core socket path, exact IPC function names per DMS version (use `dms ipc list`).
- Flatpak behaviour of `~/.config/gtk-4.0` overrides: stated from Flatpak/xdg-desktop-portal conventions; Dux Files' own manifest is the verified example.
- Which GTK4 dev release honours `prefer-no-csd` for libadwaita windows (see skills/decorations-csd-ssd).
- Nix packaging is read from `distro/nix` only; not built.
- Qt versions: sandbox had Qt 6.4.2 (QML modules fetched from Ubuntu debs into a scratch dir); `loadFromModule` needs Qt >= 6.5; dux-qt-base needs Qt >= 6.8 (its BUILD.md).
- Version drift: DMS v2.2-beta (quickshell/VERSION), niri 26.4.0 + "next release" doc text, as of 2026-12-14.
