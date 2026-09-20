import QtQuick
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property string title: "Stage"
    property string subtitle: ""
    property string executionState: "pending"
    property color accentColor: Theme.accent
    implicitHeight: 82
    radius: Theme.radius
    color: Qt.rgba(accentColor.r, accentColor.g, accentColor.b, 0.12)
    border.color: accentColor

    RowLayout {
        anchors.fill: parent
        anchors.margins: 14
        spacing: 12

        Rectangle {
            width: 10
            height: 46
            radius: 5
            color: root.accentColor
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            Text {
                text: root.title
                color: Theme.textPrimary
                font.pixelSize: 14
                font.bold: true
            }
            Text {
                Layout.fillWidth: true
                text: root.subtitle
                color: Theme.textSecondary
                font.pixelSize: 10
                wrapMode: Text.WordWrap
            }
        }
        StageStatusIcon {
            state: root.executionState
            activeColor: root.accentColor
        }
    }
}
