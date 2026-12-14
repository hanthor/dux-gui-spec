import QtQuick
import qs.Common
import qs.Services
import qs.DCommon.Widgets
import qs.Modules.Plugins

PluginComponent {
    id: root

    // Settings are reactive: pluginData is auto-loaded from the plugin's saved data.
    readonly property bool showName: pluginData?.showName ?? true

    popoutWidth: 320
    popoutHeight: 0

    horizontalBarPill: Component {
        Row {
            spacing: Theme.spacingXS
            DIcon {
                name: "view_column"
                size: Theme.iconSizeSmall
                color: Theme.widgetIconColor
                anchors.verticalCenter: parent.verticalCenter
            }
            StyledText {
                visible: root.showName
                text: I18n.trFor("niriWorkspaceHint", "Workspace")
                color: Theme.widgetTextColor
                font.pixelSize: Theme.fontSizeMedium
                anchors.verticalCenter: parent.verticalCenter
            }
        }
    }

    verticalBarPill: Component {
        DIcon {
            name: "view_column"
            size: Theme.iconSizeSmall
            color: Theme.widgetIconColor
        }
    }

    popoutContent: Component {
        PopoutComponent {
            headerText: I18n.trFor("niriWorkspaceHint", "Workspaces")

            StyledText {
                width: parent.width
                text: CompositorService.isNiri ? I18n.trFor("niriWorkspaceHint", "Running on niri") : I18n.trFor("niriWorkspaceHint", "Not running on niri")
                color: Theme.surfaceText
                font.pixelSize: Theme.fontSizeMedium
            }
        }
    }
}
