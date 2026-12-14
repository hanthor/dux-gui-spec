import QtQuick
import QtQuick.Layouts

// Fixture: scripts/lint-app.sh must report the literal spacing/radius/margins/size lines below.
Rectangle {
    radius: 12
    anchors.margins: 8
    Column {
        spacing: 6
        leftPadding: 10
    }
    Item {
        size: 24
    }
}
