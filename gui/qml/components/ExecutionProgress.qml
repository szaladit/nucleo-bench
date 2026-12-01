import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property var controller: queueController
    property bool showOverall: true
    implicitHeight: showOverall ? 200 : 68
    radius: Theme.radius
    color: Theme.surface
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 12
        spacing: 7

        Repeater {
            model: root.showOverall ? [
                { label: "Preprocessing", detail: queueController.stageProgress.preprocess.detail,
                    value: queueController.stageProgress.preprocess.value },
                { label: "Training batches", detail: queueController.stageProgress.train.detail,
                    value: queueController.stageProgress.train.value },
                { label: "Epochs completed", detail: queueController.epochProgressDetail,
                    value: queueController.epochProgressValue },
                { label: "Evaluation", detail: queueController.stageProgress.eval.detail,
                    value: queueController.stageProgress.eval.value }
            ] : [
                { label: root.controller.progressLabel, detail: root.controller.progressDetail,
                    value: root.controller.progressValue }
            ]

            delegate: ColumnLayout {
                required property var modelData
                Layout.fillWidth: true
                spacing: 7

                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        Layout.preferredWidth: 120
                        text: modelData.label
                        color: Theme.textPrimary
                        font.pixelSize: 11
                        font.bold: true
                        elide: Text.ElideRight
                    }
                    Text {
                        Layout.fillWidth: true
                        text: modelData.detail
                        color: Theme.textSecondary
                        font.pixelSize: 10
                        elide: Text.ElideRight
                    }
                    Text {
                        Layout.preferredWidth: 58
                        text: (modelData.value * 100).toFixed(2) + "%"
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
                    value: modelData.value
                    background: Rectangle {
                        implicitHeight: 9
                        radius: 5
                        color: "#0c1120"
                        border.color: Theme.border
                    }
                    contentItem: Item {
                        implicitHeight: 9
                        Rectangle {
                            width: parent.width * modelData.value
                            height: parent.height
                            radius: 5
                            color: root.controller.running ? Theme.cyan : Theme.accent
                        }
                    }
                }
            }
        }
    }
}
