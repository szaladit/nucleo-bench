import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property string title: "Live output"
    property string content: logModel.text
    property var clearAction: function() { logModel.clear() }
    radius: Theme.radiusLarge
    color: Theme.surface
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10
        RowLayout {
            Layout.fillWidth: true
            Text { text: root.title; color: Theme.textPrimary; font.pixelSize: 15; font.bold: true }
            Item { Layout.fillWidth: true }
            Button {
                text: "Clear"
                onClicked: root.clearAction()
                background: Rectangle { radius: 7; color: parent.hovered ? Theme.surfaceRaised : "transparent" }
                contentItem: Text { text: parent.text; color: Theme.textSecondary; font.pixelSize: 11; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
            }
        }
        ScrollView {
            objectName: "trainEvalLogScrollView"
            Layout.fillWidth: true
            Layout.fillHeight: true
            TextArea {
                id: logArea
                objectName: "trainEvalLogTextArea"
                text: root.content
                readOnly: true
                wrapMode: TextEdit.WrapAnywhere
                color: "#c8d1e8"
                selectionColor: Theme.accent
                selectedTextColor: "white"
                font.family: "Cascadia Mono"
                font.pixelSize: 11
                background: Rectangle { color: "#0c1120"; radius: Theme.radiusSmall; border.color: Theme.border }
                onTextChanged: cursorPosition = length
            }
        }
    }
}
