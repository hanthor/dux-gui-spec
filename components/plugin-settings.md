# PluginSettings + setting components

**Kind**: shell-native. Wrap everything in `PluginSettings { pluginId: "<id>" }`; values auto-save/load
under the plugin's data. Manifest must declare `"settings": "./Settings.qml"` and `permissions` containing `settings_write`.

| Component | Required | Optional |
|-----------|----------|----------|
| `ToggleSetting` | `settingKey`, `label` | `description`, `defaultValue: bool` |
| `StringSetting` | `settingKey`, `label` | `description`, `placeholder`, `defaultValue` |
| `SelectionSetting` | `settingKey`, `label`, `options` (`[{label, value}]`) | `description`, `defaultValue` |
| `SliderSetting` | `settingKey`, `label` | `minimum`, `maximum`, `defaultValue`, `unit`, `startIcon`, `endIcon` |
| `ColorSetting` | `settingKey`, `label` | `description`, `defaultValue: color` (default `Theme.primary`) |
| `ListSetting`, `ListSettingWithInput` | `settingKey`, `label` | `items`, `delegate`, `inputs` |

Source: `quickshell/Modules/Plugins/*Setting.qml` property declarations. Some upstream
examples build settings by hand with a `FocusScope` and `pluginService.savePluginData`
(LauncherExample settings); prefer `PluginSettings`.
Persistence tiers: `savePluginData/loadPluginData` (settings.json), `savePluginState/loadPluginState`
(separate state file), `PluginGlobalVar` (runtime only) - PluginService.qml:1139-1210.
