import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property var controller: queueController
    property bool showOverall: true
    implicitHeight: showOverall ? 112 : 68
    radius: Theme.radius
    color: Theme.surface
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 7

        RowLayout {
            Layout.fillWidth: true
            Text {
                Layout.preferredWidth: 120
                text: root.controller.progressLabel
                color: Theme.textPrimary
                font.pixelSize: 11
                font.bold: true
                elide: Text.ElideRight
            }
            Text {
                Layout.fillWidth: true
                text: root.controller.progressDetail
                color: Theme.textSecondary
                font.pixelSize: 10
                elide: Text.ElideRight
                horizontalAlignment: Text.AlignLeft
            }
            Text {
                Layout.preferredWidth: 58
                text: (root.controller.progressValue * 100).toFixed(2) + "%"
                color: root.controller.running ? Theme.cyan : Theme.textSecondary
                font.pixelSize: 11
                font.bold: true
                horizontalAlignment: Text.AlignRight
            }
        }

        ProgressBar {
            Layout.fillWidth: true
            from: 0
            to: 1
            value: root.controller.progressValue
            background: Rectangle {
                implicitHeight: 9
                radius: 5
                color: "#0c1120"
                border.color: Theme.border
            }
            contentItem: Item {
                implicitHeight: 9
                Rectangle {
                    width: parent.width * root.controller.progressValue
                    height: parent.height
                    radius: 5
                    color: root.controller.running ? Theme.cyan : Theme.accent
                }
            }
        }

        RowLayout {
            visible: root.showOverall
            Layout.fillWidth: true
            Text {
                Layout.preferredWidth: 120
                text: "Overall progress"
                color: Theme.textPrimary
                font.pixelSize: 11
                font.bold: true
            }
            Text {
                Layout.fillWidth: true
                text: queueController.overallProgressDetail
                    + " | Estimated Time: "
                    + queueController.estimatedTimeRemaining
                color: Theme.textSecondary
                font.pixelSize: 10
                elide: Text.ElideRight
                horizontalAlignment: Text.AlignLeft
            }
            Text {
                Layout.preferredWidth: 58
                text: (queueController.overallProgressValue * 100).toFixed(2) + "%"
                color: queueController.running ? Theme.green : Theme.textSecondary
                font.pixelSize: 11
                font.bold: true
                horizontalAlignment: Text.AlignRight
            }
        }

        ProgressBar {
            visible: root.showOverall
            Layout.fillWidth: true
            from: 0
            to: 1
            value: queueController.overallProgressValue
            background: Rectangle {
                implicitHeight: 9
                radius: 5
                color: "#0c1120"
                border.color: Theme.border
            }
            contentItem: Item {
                implicitHeight: 9
                Rectangle {
                    width: parent.width * queueController.overallProgressValue
                    height: parent.height
                    radius: 5
                    color: queueController.running ? Theme.green : Theme.accent
                }
            }
        }
    }
}
