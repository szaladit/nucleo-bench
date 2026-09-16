import QtQuick
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property string title: "Section"
    default property alias content: body.data
    implicitHeight: layout.implicitHeight + 30
    radius: Theme.radius
    color: Theme.surfaceRaised
    border.color: Theme.border

    ColumnLayout {
        id: layout
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10
        Text {
            text: root.title
            color: Theme.accentBright
            font.pixelSize: 13
            font.bold: true
        }
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }
        ColumnLayout {
            id: body
            Layout.fillWidth: true
            spacing: 9
        }
    }
}
