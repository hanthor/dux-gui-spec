import QtQuick
import QtQuick.Controls

ApplicationWindow {
    visible: true
    width: 720 // lint-ok: default window size, not a layout metric
    height: 480 // lint-ok: default window size
    minimumWidth: 480 // lint-ok: Dux apps work from 480 px wide (reference/core-app-conventions.md)
    minimumHeight: 294 // lint-ok: minimum window size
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
