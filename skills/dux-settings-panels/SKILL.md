---
name: dux-settings-panels
description: Build settings UI for Dux - a plugin's settings page (PluginSettings and the *Setting controls) and core-style settings tabs (SettingsPage/SettingsCard/SettingsToggleRow with search tags, SettingsData.set), including persistence, IPC access and window behavior. Use when adding preferences to a plugin, extending the Dux Settings app, or reviewing a settings page.
---

# Skill: Dux settings panels

## A. Plugin settings (most authors)
`Settings.qml` root = `PluginSettings { pluginId: "<id>" ... }` with children `ToggleSetting`, `StringSetting`, `SelectionSetting`,
`SliderSetting`, `ColorSetting`, `ListSetting`/`ListSettingWithInput` (props: components/plugin-settings.md). Manifest: `"settings": "./Settings.qml"`
and `"permissions": ["settings_read","settings_write"]` (without `settings_write` the page shows an error: PluginSettings.qml:31-38).
Values persist per plugin (`SettingsData.setPluginSetting`, PluginService.qml:1139); the widget reads `pluginData?.key ?? default` and reacts to
`pluginService.onPluginDataChanged(id)`. Runtime state (history, caches) uses `savePluginState`, which needs no permission (docs).
Template: [../../templates/dms-widget-plugin/Settings.qml](../../templates/dms-widget-plugin/Settings.qml). Strings via `I18n.trFor("<id>", ...)`.

## B. Core-style settings tabs (contributing to Dux itself)
Pattern from `quickshell/Modules/Settings/AccessibilityTab.qml`:
```qml
SettingsPage { SettingsDeferred { SettingsCard {
    tab: "accessibility"; tags: ["a11y","motion"]; settingKey: "accessibility"; iconName: "accessibility_new"
    SettingsToggleRow { tab: "accessibility"; tags: ["animation","reduce"]; settingKey: "reduceMotion"
        text: I18n.tr("Reduce motion"); checked: SettingsData.reduceMotion
        onToggled: checked => SettingsData.set("reduceMotion", checked) } } } }
```
Rows live in `dux-qml-common/DCommon/Settings`: `SettingsToggleRow`, `SettingsDropdownRow`, `SettingsSliderRow`, `SettingsButtonGroupRow`,
`SettingsLinkRow`, `SettingsSurfaceColorRow`, `SettingsGroup`, `SettingsCard`, `SettingsPage`, `SettingsSectionLabel`.
Every row carries `tab`, `tags` (feeds the sidebar search, `SettingsSearchRegistration`) and `settingKey`. Register new settings in the settings spec
(`Spec.SPEC.<key>.def` in SettingsData.qml:544) so defaults, persistence and `dms ipc call settings get|set <key> <value>` work.
Shape: sidebar + pages, compact mode under `splitBreakpoint` (audits/dms-settings-window.md). 135 files in `Modules/Settings` at 7c1023d.

## Rules
- One setting = one row, label sentence case, description only when needed; icon names from reference/material-symbols-names.txt.
- Never hard-code metrics: `SettingsMetrics`/`Theme`. Accessibility: `reduceMotion`, density respected.
- AGENTS.md: guard clauses, no `Connections` for `on<Prop>Changed` in per-item components, no editing translation catalogs.
- `SettingsDeferred` defers heavy pages until visible (idle cost).
- Not-in-config alternative: `config.d/*.json` fragments let users split settings (docs blog v2.0; unverified details).
