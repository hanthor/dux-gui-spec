pragma Singleton
import QtQuick
// Token definitions: hex and literals belong here and must not be flagged.
QtObject {
    readonly property bool reduceMotion: Quickshell.env("APP_REDUCED_MOTION") === "1"
    readonly property int width: 480
    property int minimumWidth: 480
    readonly property color surface: "#141218"
    readonly property int spacingM: 12
}
// reduceMotion gate lives with the tokens
