import QtQuick
import QtQuick.Layouts
import qs.Common

// Fixture: token-based values and literal 0 must not be reported.
Rectangle {
    radius: Theme.cornerRadiusL
    anchors.margins: Theme.spacingM
    Column {
        spacing: Theme.spacingS
        leftPadding: 0
    }
    Item {
        size: Metrics.iconBox
    }
}
