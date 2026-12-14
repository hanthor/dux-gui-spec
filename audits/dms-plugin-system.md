# Audit: DMS plugin system (PluginService, PluginComponent, manifest, examples)

> **Kind**: shell-native (QML)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · **Audited**: 2026-12-14 · **Toolkit**: QML + JSON manifest

## Architecture
```
~/.config/dms/plugins/<Name>/plugin.json  (+ /etc/xdg/quickshell/dms-plugins/)   PluginService.qml:25,28
   -> FolderListModel watcher (:106) -> manifest parse (:400-430) -> availablePlugins[id]
   -> surfaces (widget|daemon|launcher|desktop|dash|dashCard) instantiate component with injected pluginService
   -> PluginComponent (bar pill + popout + CC tile)  Modules/Plugins/PluginComponent.qml
   -> PluginSettings / *Setting (Modules/Plugins) -> SettingsData.setPluginSetting
```

## Key patterns
### Discovery, precedence, admin policy
- **Where**: `PluginService.qml:25-28,99-100,425-429`; `Common/AdminPolicy.qml:12`
- **Snippet**: `shouldReplace = (!existing) || (existing && existing.source === "system" && sourceTag === "user")`
- **Why**: user plugins override system ones of the same id; `DMS_POLICY_DISABLE_USER_PLUGINS=1` empties the user watcher folder.

### Injection, not import
- **Where**: `PluginComponent.qml:29-31` (`pluginId`, `pluginService`), bar geometry props :21-40
- **Why**: plugins never reach into Service singletons for their own data; they receive `pluginService` (savePluginData/loadPluginData/savePluginState, `PluginService.qml:1139-1210`).

### Schema-driven manifest
- **Where**: `quickshell/PLUGINS/plugin-schema.json` (`$id https://duxlabs.dev/schemas/plugin.json`), reproduced in `scripts/validate-plugin.py`
- **Why**: required `id name description version author type capabilities`; launcher => `trigger`; `component` xor `components` per upstream skill.

### Permissions are informational except settings_write
- **Where**: parse `PluginService.qml:408-415`; only gate `Modules/Plugins/PluginSettings.qml:31-38`; display `Modules/Settings/PluginBrowser.qml:1637-1649`
- **Finding**: `process` and `network` entries are listed to the user but not enforced anywhere in QML (grep over Services/Common/Modules/Settings/Modals). A plugin runs with the shell's privileges. Treat third-party plugins as trusted code; review before install.

### Compatibility gate
- **Where**: `PluginService.qml:1716-1730` (`checkPluginCompatibility(requires_dms)`), `:496-501` registry updates
- **Why**: `"requires_dms": ">=2.0.0"` blocks load and shows "Requires DMS x".

### Startup check
- **Where**: `PluginService.qml:37,390,920-926` (`pluginLoadErrors`, `startupCheckPath`), upstream SKILL Step 4
- **Why**: block activation if a tool (`dependencies`) is missing, with a user-visible reason.

### Launcher provider contract
- **Where**: `PLUGINS/LauncherExample/LauncherExampleLauncher.qml:10-40`
- **Snippet**: `property string trigger: "#"` / `signal itemsChanged()` / `function getItems(query)` returning `{name, icon:"material:star", comment, action:"toast:...", categories:[...]}`
- **Why**: plain `Item`, no UI; the launcher renders results.

## Vitals
| Property | Value |
|----------|-------|
| plugin types | widget, daemon, launcher, desktop, dash, dashCard, composite (schema enum) |
| id regex | `^[a-zA-Z][a-zA-Z0-9]*$` (schema); runtime IPC ids `^[a-zA-Z0-9_\-:]{1,64}$` (upstream skill) |
| examples shipped | 17 dirs under `quickshell/PLUGINS/`; all import `qs.DCommon.Widgets`/`qs.Common`, none the deprecated `qs.Widgets` |

## Deviations & novel findings
- `scripts/validate-plugin.py` over all upstream examples: **ColorDemoPlugin and LauncherImageExample lack `capabilities`** (required by their own schema).
- `scripts/lint-app.sh quickshell/PLUGINS` flags hard-coded hex colors in `LauncherExample/LauncherExampleSettings.qml:24,30,38,...` - examples do not follow the "Theme tokens only" rule they teach.

## Unverified
Plugins not loaded in a live shell.
