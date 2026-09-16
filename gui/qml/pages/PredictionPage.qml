import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import ".."
import "../components"

Item {
    FileDialog {
        id: inputFileDialog
        title: "Select an input image"
        nameFilters: ["Images (*.png *.jpg *.jpeg *.tif *.tiff *.bmp)", "All files (*)"]
        onAccepted: inputPath.text = selectedFile.toString()
    }
    FolderDialog {
        id: inputFolderDialog
        title: "Select an input folder"
        onAccepted: inputPath.text = selectedFolder.toString()
    }
    FolderDialog {
        id: outputFolderDialog
        title: "Select an output folder"
        onAccepted: outputPath.text = selectedFolder.toString()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.bottomMargin: 24
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Text { text: "Prediction workspace"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
            Item { Layout.fillWidth: true }
            StatusBadge {
                text: predictionController.status
                tone: predictionController.running
                    ? "active"
                    : (predictionController.status === "Completed" ? "success"
                    : (predictionController.errorMessage.length > 0 ? "error" : "neutral"))
            }
            Button { text: "Refresh runs"; enabled: !predictionController.running; onClicked: runModel.refresh() }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 254
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            GridLayout {
                anchors.fill: parent
                anchors.margins: 18
                columns: 4
                columnSpacing: 12
                rowSpacing: 10

                Text { text: "Source run"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormComboBox {
                    id: runSelector
                    Layout.fillWidth: true
                    Layout.columnSpan: 3
                    model: runModel
                    textRole: "name"
                    valueRole: "runPath"
                    enabled: runModel.count > 0 && !predictionController.running
                }

                Text { text: "Input"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormTextField {
                    id: inputPath
                    Layout.fillWidth: true
                    placeholderText: "Image file or directory"
                    enabled: !predictionController.running
                }
                Button { text: "Select image"; enabled: !predictionController.running; onClicked: inputFileDialog.open() }
                Button { text: "Select folder"; enabled: !predictionController.running; onClicked: inputFolderDialog.open() }

                Text { text: "Output"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormTextField {
                    id: outputPath
                    Layout.fillWidth: true
                    Layout.columnSpan: 2
                    placeholderText: "Optional; default prediction folder is used when empty"
                    enabled: !predictionController.running
                }
                Button { text: "Select folder"; enabled: !predictionController.running; onClicked: outputFolderDialog.open() }

                Text { text: "Threshold"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormTextField {
                    id: threshold
                    Layout.preferredWidth: 150
                    placeholderText: "Saved threshold"
                    enabled: !predictionController.running
                }
                Text { text: "Device"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormComboBox {
                    id: device
                    Layout.fillWidth: true
                    model: ["Default", "CPU", "CUDA"]
                    enabled: !predictionController.running
                }

                Item { Layout.preferredWidth: 1 }
                CheckBox { id: recursive; text: "Recursive folder search"; enabled: !predictionController.running }
                CheckBox { id: disableTiling; text: "Disable tiled inference"; enabled: !predictionController.running }
                RowLayout {
                    Button {
                        text: "Execute prediction"
                        enabled: runModel.count > 0 && inputPath.text.length > 0
                            && !predictionController.running && !testController.running
                            && !queueController.running && !compareController.running
                        onClicked: predictionController.startPrediction(
                            String(runSelector.currentValue || ""),
                            inputPath.text,
                            outputPath.text,
                            threshold.text,
                            device.currentText,
                            recursive.checked,
                            disableTiling.checked
                        )
                    }
                    Button { text: "Stop"; enabled: predictionController.running; onClicked: predictionController.stop() }
                }
            }
        }

        Text {
            visible: predictionController.errorMessage.length > 0
            Layout.fillWidth: true
            text: predictionController.errorMessage
            color: Theme.red
            font.pixelSize: 11
            wrapMode: Text.WordWrap
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 5
            RowLayout {
                Layout.fillWidth: true
                Text { Layout.preferredWidth: 210; text: predictionController.progressLabel; color: Theme.textSecondary; font.pixelSize: 11 }
                Text { Layout.fillWidth: true; text: predictionController.progressDetail; color: Theme.textPrimary; font.pixelSize: 11 }
            }
            ProgressBar { Layout.fillWidth: true; from: 0; to: 1; value: predictionController.progressValue }
        }

        Text {
            visible: predictionController.resultPath.length > 0
            Layout.fillWidth: true
            text: "Created predictions: " + predictionController.resultPath
            color: Theme.green
            font.pixelSize: 11
            elide: Text.ElideMiddle
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 14
                spacing: 8
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Execution output"; color: Theme.textPrimary; font.pixelSize: 14; font.bold: true }
                    Item { Layout.fillWidth: true }
                    Button { text: "Clear"; onClicked: predictionController.clearOutput() }
                }
                ScrollView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    TextArea {
                        text: predictionController.outputText
                        readOnly: true
                        wrapMode: TextEdit.WrapAnywhere
                        color: "#c8d1e8"
                        font.family: "Cascadia Mono"
                        font.pixelSize: 11
                        background: Rectangle { color: "#0c1120"; radius: Theme.radiusSmall; border.color: Theme.border }
                        onTextChanged: cursorPosition = length
                    }
                }
            }
        }
    }
}
