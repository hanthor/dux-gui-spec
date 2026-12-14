import QtQuick
import QtQuick.Controls

ApplicationWindow {
    visible: true
    width: 720
    height: 480
    minimumWidth: 360
    minimumHeight: 294
    title: qsTr("Niri Qt Demo")

    // SystemPalette follows the platform theme (qt6ct / KDE color scheme),
    // so matugen-generated schemes apply without hard-coded colors.
    SystemPalette { id: pal }
    color: pal.window

    Label {
        anchors.centerIn: parent
        text: qsTr("Hello niri")
        color: pal.windowText
        font.pointSize: 18
    }
}
