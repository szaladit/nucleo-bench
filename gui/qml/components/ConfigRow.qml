import QtQuick
import QtQuick.Layouts
import ".."

RowLayout {
    id: root
    property string label: "Parameter"
    property string description: ""
    property bool alignEditorLeft: false
    default property alias editor: editorHost.data
    Layout.fillWidth: true
    spacing: 12

    ColumnLayout {
        Layout.fillWidth: !root.alignEditorLeft
        spacing: 2
        Text { text: root.label; color: Theme.textPrimary; font.pixelSize: 12 }
        Text {
            visible: root.description.length > 0
            text: root.description
            color: Theme.textSecondary
            font.pixelSize: 9
            wrapMode: Text.WordWrap
            Layout.fillWidth: true
        }
    }
    RowLayout {
        id: editorHost
        Layout.preferredWidth: 210
        Layout.maximumWidth: 210
    }
    Item {
        visible: root.alignEditorLeft
        Layout.fillWidth: true
    }
}
