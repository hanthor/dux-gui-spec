import QtQuick

Item {
    DIcon {
        name: "view_column"
        size: 16
    }
    DIcon { name: "settings" }
    // `name:` outside an icon block is not an icon name.
    Text {
        name: "not_an_icon_name"
    }
}
