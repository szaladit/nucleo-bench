import QtQuick
import QtQuick.Layouts
import ".."

RowLayout {
    id: root
    property string title: "Subsection"
    Layout.fillWidth: true
    Layout.topMargin: 4
    spacing: 10

    Text {
        text: root.title
        color: Theme.textSecondary
        font.pixelSize: 10
        font.bold: true
        font.capitalization: Font.AllUppercase
    }
    Rectangle {
        Layout.fillWidth: true
        Layout.preferredHeight: 1
        color: Theme.border
    }
}
