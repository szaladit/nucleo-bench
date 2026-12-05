import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import ".."
import "../components"

Item {
    id: page

    FileDialog {
        id: inputFileDialog
        objectName: "nativeFileDialog"
        title: "Select an input image"
        nameFilters: ["Images (*.png *.jpg *.jpeg *.tif *.tiff *.bmp)", "All files (*)"]
        onAccepted: {
            inputPath.text = selectedFile.toString()
            predictionController.inspectInput(inputPath.text, recursive.checked)
        }
    }
    FolderDialog {
        id: inputFolderDialog
        objectName: "nativeFolderDialog"
        title: "Select an input folder"
        onAccepted: {
            inputPath.text = selectedFolder.toString()
            predictionController.inspectInput(inputPath.text, recursive.checked)
        }
    }
    FolderDialog {
        id: outputFolderDialog
        objectName: "nativeFolderDialog"
        title: "Select an output folder"
        onAccepted: outputPath.text = selectedFolder.toString()
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 24
        anchors.rightMargin: 24
        anchors.bottomMargin: 22
        spacing: 14

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredWidth: 700
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ScrollView {
                id: setupScroll
                anchors.fill: parent
                anchors.margins: 16
                clip: true
                contentWidth: availableWidth
                ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                ColumnLayout {
                    width: setupScroll.availableWidth
                    spacing: 14

                    RowLayout {
                        Layout.fillWidth: true
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 3
                            Text { text: "Prediction setup"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                            Text { text: "Run inference on an image or a folder using a saved model"; color: Theme.textSecondary; font.pixelSize: 10 }
                        }
                        Button {
                            text: "Refresh runs"
                            enabled: !predictionController.running
                            onClicked: {
                                runModel.refresh()
                                predictionController.inspectSource(String(runSelector.currentValue || ""))
                            }
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Source model"

                        ConfigRow {
                            label: "Saved run"
                            description: "The run provides the architecture, checkpoint and inference defaults"
                            alignEditorLeft: true
                            FormComboBox {
                                id: runSelector
                                Layout.fillWidth: true
                                model: runModel
                                textRole: "name"
                                valueRole: "runPath"
                                enabled: runModel.count > 0 && !predictionController.running
                                onCurrentValueChanged: {
                                    thresholdOverride.checked = false
                                    predictionController.inspectSource(String(currentValue || ""))
                                }
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: predictionController.sourceMessage
                            color: predictionController.sourceReady ? Theme.green : Theme.amber
                            font.pixelSize: 11
                            wrapMode: Text.WordWrap
                        }

                        GridLayout {
                            Layout.fillWidth: true
                            columns: 2
                            columnSpacing: 18
                            rowSpacing: 9

                            Text { text: "Model"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: predictionController.sourceDetails.model || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Threshold"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text {
                                Layout.fillWidth: true
                                text: predictionController.sourceDetails.threshold
                                    ? predictionController.sourceDetails.threshold + " (" + predictionController.sourceDetails.thresholdSource + ")"
                                    : "\u2014"
                                color: Theme.cyan
                                font.pixelSize: 11
                            }
                            Text { text: "Postprocessing"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: predictionController.sourceDetails.postprocessing || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Tiling"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: predictionController.sourceDetails.tiling || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                        }

                        RowLayout {
                            Layout.fillWidth: true
                            Text { Layout.fillWidth: true; text: "Configuration snapshot"; color: Theme.textSecondary; font.pixelSize: 11 }
                            StatusBadge { text: predictionController.sourceReadiness.config === true ? "Ready" : "Missing"; tone: predictionController.sourceReadiness.config === true ? "success" : "error" }
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            Text { Layout.fillWidth: true; text: "Model checkpoint"; color: Theme.textSecondary; font.pixelSize: 11 }
                            StatusBadge { text: predictionController.sourceReadiness.checkpoint === true ? "Ready" : "Missing"; tone: predictionController.sourceReadiness.checkpoint === true ? "success" : "error" }
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Input"

                        ConfigRow {
                            label: "Image or folder"
                            alignEditorLeft: true
                            FormTextField {
                                id: inputPath
                                Layout.fillWidth: true
                                placeholderText: "Image file or directory"
                                enabled: !predictionController.running
                                onEditingFinished: predictionController.inspectInput(text, recursive.checked)
                            }
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            Item { Layout.fillWidth: true }
                            Button { text: "Select image"; enabled: !predictionController.running; onClicked: inputFileDialog.open() }
                            Button { text: "Select folder"; enabled: !predictionController.running; onClicked: inputFolderDialog.open() }
                        }
                        RowLayout {
                            Layout.fillWidth: true
                            Text {
                                Layout.fillWidth: true
                                text: predictionController.inputMessage
                                color: predictionController.inputReady ? Theme.green : Theme.amber
                                font.pixelSize: 11
                            }
                            StatusBadge {
                                visible: predictionController.inputReady
                                text: predictionController.inputImageCount + " image(s)"
                                tone: "success"
                            }
                        }
                        CheckBox {
                            id: recursive
                            text: "Recursive folder search"
                            enabled: predictionController.inputKind === "folder"
                                && !predictionController.running
                            onClicked: predictionController.inspectInput(inputPath.text, checked)
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Inference settings"

                        ConfigRow {
                            label: "Device"
                            FormComboBox {
                                id: device
                                Layout.fillWidth: true
                                model: ["Auto", "CPU", "CUDA"]
                                enabled: !predictionController.running
                            }
                        }
                        ConfigRow {
                            label: "Threshold"
                            description: thresholdOverride.checked
                                ? "Temporary override for this prediction only"
                                : "Uses the threshold shown in Source model"
                            alignEditorLeft: true
                            RowLayout {
                                Layout.fillWidth: true
                                CheckBox {
                                    id: thresholdOverride
                                    text: "Override"
                                    enabled: !predictionController.running
                                        && !predictionController.sourceDetails.automaticThreshold
                                }
                                FormTextField {
                                    id: threshold
                                    Layout.fillWidth: true
                                    enabled: thresholdOverride.checked && !predictionController.running
                                    validator: DoubleValidator { bottom: 0.0; top: 1.0 }
                                }
                            }
                        }
                        ConfigRow {
                            label: "Tiled inference"
                            description: "The saved run setting is used unless explicitly disabled"
                            alignEditorLeft: true
                            FormComboBox {
                                id: tilingMode
                                Layout.fillWidth: true
                                model: ["Use saved setting", "Disable tiling"]
                                enabled: !predictionController.running
                            }
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Output"

                        ConfigRow {
                            label: "Output folder"
                            description: "Leave empty to create a timestamped prediction folder"
                            alignEditorLeft: true
                            RowLayout {
                                Layout.fillWidth: true
                                FormTextField {
                                    id: outputPath
                                    Layout.fillWidth: true
                                    placeholderText: "Automatic output folder"
                                    enabled: !predictionController.running
                                }
                                Button {
                                    text: "Select"
                                    enabled: !predictionController.running
                                    onClicked: outputFolderDialog.open()
                                }
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: outputPath.text.length > 0
                                ? outputPath.text
                                : "Automatic under: " + predictionController.defaultOutputLocation
                            color: Theme.textSecondary
                            font.pixelSize: 10
                            elide: Text.ElideMiddle
                        }
                    }
                }
            }
        }

        Rectangle {
            Layout.preferredWidth: 430
            Layout.fillHeight: true
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border
            clip: true

            ScrollView {
                id: executionScroll
                anchors.fill: parent
                anchors.margins: 16
                clip: true
                contentWidth: availableWidth
                ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                ColumnLayout {
                    width: executionScroll.availableWidth
                    spacing: 12

                    RowLayout {
                        Layout.fillWidth: true
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 3
                            Text { text: "Prediction execution"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                            Text { text: "Inference, postprocessing and artifact export"; color: Theme.textSecondary; font.pixelSize: 10 }
                        }
                        StatusBadge {
                            text: predictionController.status
                            tone: predictionController.running
                                ? "active"
                                : (predictionController.status === "Completed"
                                    ? "success"
                                    : (predictionController.errorMessage.length > 0 ? "error" : "neutral"))
                        }
                    }

                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Load model"
                        subtitle: "Load the frozen configuration, checkpoint and postprocessor"
                        executionState: predictionController.loadStageState
                        accentColor: Theme.cyan
                    }
                    Text { Layout.alignment: Qt.AlignHCenter; text: "\u2193"; color: Theme.textSecondary; font.pixelSize: 18 }
                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Predict images"
                        subtitle: "Run full-image or tiled inference on every input image"
                        executionState: predictionController.predictionStageState
                        accentColor: Theme.accentBright
                    }
                    Text { Layout.alignment: Qt.AlignHCenter; text: "\u2193"; color: Theme.textSecondary; font.pixelSize: 18 }
                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Postprocess & export"
                        subtitle: "Extract instances and save masks, overlays and metadata"
                        executionState: predictionController.exportStageState
                        accentColor: Theme.green
                    }

                    Text {
                        visible: predictionController.errorMessage.length > 0
                        Layout.fillWidth: true
                        text: predictionController.errorMessage
                        color: Theme.red
                        font.pixelSize: 11
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        Button {
                            text: "Stop"
                            visible: predictionController.running
                            onClicked: predictionController.stop()
                        }
                        Item { Layout.fillWidth: true }
                        Button {
                            text: predictionController.running ? "Running..." : "Execute prediction"
                            enabled: predictionController.sourceReady
                                && predictionController.inputReady
                                && !predictionController.running && !testController.running
                                && !queueController.running && !compareController.running
                            onClicked: predictionController.startPrediction(
                                String(runSelector.currentValue || ""),
                                inputPath.text,
                                outputPath.text,
                                thresholdOverride.checked ? threshold.text : "",
                                device.currentText,
                                recursive.checked,
                                tilingMode.currentIndex === 1
                            )
                        }
                    }

                    ExecutionProgress {
                        Layout.fillWidth: true
                        controller: predictionController
                        showOverall: false
                    }

                    Rectangle {
                        visible: predictionController.resultPath.length > 0
                        Layout.fillWidth: true
                        Layout.preferredHeight: 70
                        radius: Theme.radius
                        color: Qt.rgba(Theme.green.r, Theme.green.g, Theme.green.b, 0.10)
                        border.color: Qt.rgba(Theme.green.r, Theme.green.g, Theme.green.b, 0.42)
                        RowLayout {
                            anchors.fill: parent
                            anchors.margins: 12
                            ColumnLayout {
                                Layout.fillWidth: true
                                Text { text: "Predictions created"; color: Theme.green; font.pixelSize: 11; font.bold: true }
                                Text { Layout.fillWidth: true; text: predictionController.resultPath; color: Theme.textSecondary; font.pixelSize: 10; elide: Text.ElideMiddle }
                            }
                            Button {
                                text: "Open folder"
                                onClicked: predictionController.openResultFolder()
                            }
                        }
                    }

                    LogPanel {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 240
                        Layout.minimumHeight: 180
                        title: "Execution output"
                        content: predictionController.outputText
                        clearAction: function() { predictionController.clearOutput() }
                    }
                    Item { Layout.preferredHeight: 1 }
                }
            }
        }
    }

    Connections {
        target: predictionController
        function onSourceChanged() {
            if (predictionController.sourceDetails.automaticThreshold)
                thresholdOverride.checked = false
            if (!thresholdOverride.checked)
                threshold.text = predictionController.sourceDetails.threshold || ""
        }
    }
}
