---
name: packaging
description: Package niri-targeted apps and shell plugins - desktop file/metainfo, Flatpak (sockets, portals, theming and filesystem caveats, KDE vs GNOME runtime, runtime-fork libs), distro packages (RPM/deb/AUR/OBS), Nix modules, plugin registry distribution. Use when shipping a GUI app or DMS plugin for niri users, or reviewing a Flatpak manifest or distro spec.
---

# Skill: packaging for niri desktops

## Apps (all kinds)
Install: binary, `<app-id>.desktop`, `<app-id>.metainfo.xml` (validate: `appstreamcli validate`), icon `<app-id>.svg`
(hicolor), optional `systemd/user` unit, D-Bus service file, `.portal` file if you provide a backend (Dux Files assets/:
desktop, metainfo, policy, portal, systemd, dbus). `desktop-file-validate` is clean for templates/*.

## Flatpak
Verified example: Dux Files `distro/flatpak/dev.duxlabs.files.yml` + its README permission table.
- Runtime: `org.kde.Platform//6.11` for the Qt/Quickshell app (`runtime-version: '6.11'`); use `org.gnome.Platform` for GTK4/Adw (see sibling gnome-gui-spec).
- Minimal finish-args for any Wayland app: `--socket=wayland`, `--socket=fallback-x11`, `--share=ipc`, `--device=dri`. Portals need none.
- Anything extra must be justified in the README: Dux Files grants `--filesystem=host` (it is a file manager), gvfs sockets, `--system-talk-name=org.freedesktop.UDisks2`, `--talk-name=org.freedesktop.Flatpak` (host spawn), `--own-name=org.freedesktop.FileManager1`, and documents what breaks without each; ships `flatpak-builder-lint` exceptions list.
- **Theming across the sandbox**: portal color-scheme works; host `~/.config/gtk-4.0/dank-colors.css` and `qt6ct` files are invisible unless granted; DMS cache json needs `HOST_XDG_CACHE_HOME` handling (dux-files Theme.qml:40-49). See theming-matugen. Dux's own documented override: `flatpak override --user --filesystem=xdg-cache/dms:ro <app-id>` (dcal docs; [../../reference/open-questions.md](../../reference/open-questions.md) #5).
- **Tray/StatusNotifier** access (`--talk-name=org.kde.StatusNotifierWatcher`) is pointless on niri without a shell tray; DMS provides one.
- Runtime fork libs: a Quickshell-runtime app builds `dux-qt-base` into `/app/lib/<app>` and cleans its dev files (manifest `cleanup:` list).
- Do not set `GDK_BACKEND`/`QT_QPA_PLATFORM` in finish-args.
- Layer-shell clients in Flatpak: allowed (they are just Wayland clients); verify the compositor exposes the global to sandboxed clients (niri: yes by default; no per-app restriction known: unverified).
- Lint: `flatpak-builder-lint manifest <file>`; our `scripts/lint-app.sh` flags bare `--socket=x11` and `--filesystem=home|host`.

## Distro packages
- niri itself (Packaging-niri.md): install session files `niri-session`, `niri.desktop`, `niri-portals.conf`, `niri.service`; depend on `libwayland-server`, recommend portals/xwayland-satellite/polkit agent/notification daemon. Never build with `--all-features`.
- DMS: upstream packages: Arch (`dux-shell`, AUR `dux-shell-git`), Fedora/openSUSE specs (`distro/fedora/dms.spec`, `distro/opensuse`), Debian/Ubuntu (`distro/debian`, `distro/ubuntu`, OBS), Void, FreeBSD, Nix. Source tarballs unpack as `dux-shell-<ver>/` since v2.0.0 (old: `DankMaterialShell-<ver>/`). Needs Go >= 1.27.1 (v2.0.0 notes). Package `dux-qt-base` (the runtime) or build with `QTBASE=1` (AGENTS.md). Fedora spec still lists `Requires: (quickshell or quickshell-git)` (read at HEAD; may lag the embedded runtime).
- A third-party **plugin** is a directory of QML + `plugin.json`; distribute via the plugin registry (https://duxlabs.dev/plugins, the canonical directory; plugins.duxlabs.dev redirects) or a git tag; `dms registry add <name> <url>` adds a registry (core/cmd/dms commands_registry). Distro packaging of plugins: install to `/etc/xdg/quickshell/dms-plugins/<Name>/` (system plugin dir, PluginService.qml:28).

## Nix (optional)
Two routes (docs `nixos.mdx`, `nixos-flake.mdx`): nixpkgs module `programs.dux-shell` on NixOS 26.11 (`programs.dms-shell` on 26.05, deprecated alias kept), and the upstream flake whose options are still `programs.dank-material-shell.*` (distro/nix/options.nix:31). Plugin ids come from the directory's install URL.
`flake.nix` + `distro/nix/{nixos,home,options}.nix`: module `programs.dank-material-shell` (old `dankMaterialShell` renamed via `dms-rename.nix`), `duxQtBase.package` option replaced `quickshell.package`. `distro/nix/niri.nix` and tests `niri-home-module.nix`, `nixos-service-start-module.nix` cover niri wiring. Not built here.
