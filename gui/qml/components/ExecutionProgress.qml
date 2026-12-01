import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property var controller: queueController
    property bool showOverall: true
    implicitHeight: progressLayout.implicitHeight + 24
    radius: Theme.radius
    color: Theme.surface
    border.color: Theme.border

    ColumnLayout {
        id: progressLayout
        anchors.fill: parent
        anchors.margins: 12
        spacing: 7

        Repeater {
            model: root.showOverall ? [
                { label: "Preprocessing", detail: queueController.stageProgress.preprocess.detail,
                    value: queueController.stageProgress.preprocess.value, timing: queueController.stageProgress.preprocess },
                { label: "Training batches", detail: queueController.stageProgress.train.detail,
                    value: queueController.stageProgress.train.value, timing: queueController.stageProgress.train },
                { label: "Epochs completed", detail: queueController.epochProgressDetail,
                    value: queueController.epochProgressValue, timing: queueController.epochProgressTiming },
                { label: "Evaluation", detail: queueController.stageProgress.eval.detail,
                    value: queueController.stageProgress.eval.value, timing: queueController.stageProgress.eval }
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
                        Layout.fillWidth: true
                        text: modelData.label
                        color: Theme.textPrimary
                        font.pixelSize: 11
                        font.bold: true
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

                Text {
                    objectName: "executionProgressDetail_" + modelData.label
                    Layout.fillWidth: true
                    text: modelData.detail
                    color: Theme.textSecondary
                    font.pixelSize: 10
                    wrapMode: Text.WrapAnywhere
                }

                Text {
                    objectName: "executionProgressTime_" + modelData.label
                    visible: root.showOverall
                    Layout.fillWidth: true
                    text: modelData.timing
                        ? "Elapsed Time: " + modelData.timing.elapsedTime
                            + " | Estimated Time: " + modelData.timing.estimatedTime
                        : ""
                    color: Theme.textSecondary
                    font.pixelSize: 10
                    wrapMode: Text.WrapAnywhere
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
