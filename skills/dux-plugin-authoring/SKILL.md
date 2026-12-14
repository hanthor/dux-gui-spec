---
name: dux-plugin-authoring
description: Author DMS/Dux shell plugins in QML - widget (bar pill, popout, Control Center tile), daemon, launcher provider, desktop widget, dash tab/card, composite; manifest, settings, persistence, theming, i18n, validation. Use when asked to build, extend or review a plugin, bar module, launcher provider or settings panel for DankMaterialShell/Dux Shell.
---

# Skill: shell plugin authoring (DMS / Dux)

Upstream ships a complete skill with 12 reference guides and templates:
`.agents/skills/dms-plugin-dev/` in duxlabs-dev/dux-shell. **Read it for depth; this page is the verified
short path plus what upstream does not say** (niri-specific and lint).

## Workflow
1. Pick the type by surface (components/plugin-component.md table): `widget` bar/dock pill (+popout, +Control Center),
   `daemon` background, `launcher` search provider (needs `trigger`), `desktop` draggable widget, `dash` tab,
   `dashCard`, `lyrics` (data-only provider, DMS >= 2.0.0), `iconFolders` (data-only folder-colour recipes, DMS >= 2.2.0), `composite` (several
   `components`). Admin policy can load only `/etc/xdg/quickshell/dms-plugins` (`disable_user_plugins`); reproducible installs: `dms plugins lock|restore` (docs `plugins-overview.mdx`).
2. Copy [../../templates/dms-widget-plugin](../../templates/dms-widget-plugin) to `~/.config/dms/plugins/<Name>/`
   (`Paths.config + "/plugins"`, PluginService.qml:25; system dir `/etc/xdg/quickshell/dms-plugins`, :28).
3. Manifest rules (schema `quickshell/PLUGINS/plugin-schema.json`): required `id name description version author type capabilities`
   (+ `component` xor `components`); `id` camelCase `^[a-zA-Z][a-zA-Z0-9]*$`; semver; paths `./*.qml`;
   `permissions` from `settings_read settings_write process network`; `settings_write` is required when `settings` is set;
   `requires_dms` like `>=2.0.0`; `dependencies` (not deprecated `requires`).
4. Validate: `python3 -I scripts/validate-plugin.py <dir>` and `scripts/lint-app.sh <dir>`.
5. Load: Settings > Plugins > Scan, or `dms ipc call plugin-scan scan` (new dir) / `dms ipc call plugins reload <id>` (edited; `plugin-scan reload <id>` also works); add the widget to a bar section.
6. Iterate with `dms qs -v -p <shell.qml>` logs.

## Conventions that review will check
- Colors/sizes only via `Theme.*`; pill content colors `Theme.widgetIconColor/widgetTextColor`; size from `parent.widgetThickness` (tokens/).
- Provide both `horizontalBarPill` and `verticalBarPill` (vertical bars exist).
- Strings: `I18n.trFor("<pluginId>", "text")`, translations in `translations/<locale>.json` (no `en.json`).
- Imports: `qs.Common`, `qs.Services`, `qs.Modules.Plugins`, `qs.DCommon.Widgets` (not deprecated `Dank*`).
- Run commands via `Proc.runCommand(id, argv, cb, debounceMs)` or `Quickshell.execDetached`; clipboard via `dms cl copy`; no browser JS globals.
- Persist with `pluginService.savePluginData` (prefs) / `savePluginState` (runtime state); react with
  `Connections { target: pluginService; function onPluginDataChanged(id) }`.
- Gate timers/animations on `live`/visibility; shell runs 24/7.
- Optional `startupCheck` QML (`check(done)`) blocks load when a tool is missing.

## niri-specific
- `CompositorService.isNiri` (CompositorService.qml:21) gates niri-only features; niri state arrives from `NiriService`
  (windows/workspaces via the event stream) - consume services, do not open `$NIRI_SOCKET` yourself.
- Drive niri from a plugin through `NiriService`/`niri msg action ...` via `Quickshell.execDetached`.
- Desktop-widget plugins get layer namespace `dms:desktop-widget:<pluginId>` automatically (DesktopPluginWrapper.qml:83): target it in `layer-rule`.

## Known upstream gaps (verified by scripts/validate-plugin.py, 2026-12-14)
`quickshell/PLUGINS/ColorDemoPlugin` and `LauncherImageExample` omit the schema-required `capabilities`.
See [../../audits/dms-plugin-system.md](../../audits/dms-plugin-system.md).
