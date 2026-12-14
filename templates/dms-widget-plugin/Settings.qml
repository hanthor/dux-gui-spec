import QtQuick
import qs.Common
import qs.Modules.Plugins

PluginSettings {
    pluginId: "niriWorkspaceHint"

    ToggleSetting {
        settingKey: "showName"
        label: I18n.trFor("niriWorkspaceHint", "Show label")
        description: I18n.trFor("niriWorkspaceHint", "Show the text next to the icon in horizontal bars")
        defaultValue: true
    }
}
