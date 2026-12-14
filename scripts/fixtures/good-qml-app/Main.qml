import QtQuick
Rectangle {
    width: Theme.dialogWidth
    height: parent.height
    color: Theme.surface
    radius: 0
    Rectangle { width: 96; height: 96; color: "black" } // lint-ok: QR code module
    Rectangle { color: "transparent"; width: Theme.iconSizeL; height: Theme.iconSizeL }
    Text { text: qsTr("Install now"); font.pixelSize: Theme.fontSizeMedium }
    Behavior on opacity { NumberAnimation { duration: Theme.reduceMotion ? 0 : 200 } }
}
