import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    implicitHeight: 112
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
                text: queueController.progressLabel
                color: Theme.textPrimary
                font.pixelSize: 11
                font.bold: true
                elide: Text.ElideRight
            }
            Text {
                Layout.fillWidth: true
                text: queueController.progressDetail
                color: Theme.textSecondary
                font.pixelSize: 10
                elide: Text.ElideRight
                horizontalAlignment: Text.AlignLeft
            }
            Text {
                Layout.preferredWidth: 58
                text: (queueController.progressValue * 100).toFixed(2) + "%"
                color: queueController.running ? Theme.cyan : Theme.textSecondary
                font.pixelSize: 11
                font.bold: true
                horizontalAlignment: Text.AlignRight
            }
        }

        ProgressBar {
            Layout.fillWidth: true
            from: 0
            to: 1
            value: queueController.progressValue
            background: Rectangle {
                implicitHeight: 9
                radius: 5
                color: "#0c1120"
                border.color: Theme.border
            }
            contentItem: Item {
                implicitHeight: 9
                Rectangle {
                    width: parent.width * queueController.progressValue
                    height: parent.height
                    radius: 5
                    color: queueController.running ? Theme.cyan : Theme.accent
                }
            }
        }

        RowLayout {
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
