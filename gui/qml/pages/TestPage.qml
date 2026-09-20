import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../components"

Item {
    id: page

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
                            Text {
                                text: "Final test setup"
                                color: Theme.textPrimary
                                font.pixelSize: 17
                                font.bold: true
                            }
                            Text {
                                text: "Select the evaluated run whose configuration will be frozen for testing"
                                color: Theme.textSecondary
                                font.pixelSize: 10
                            }
                        }
                        Button {
                            text: "Refresh runs"
                            enabled: !testController.running
                            onClicked: {
                                runModel.refresh()
                                testController.inspectSource(String(runSelector.currentValue || ""))
                            }
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Source run"

                        ConfigRow {
                            label: "Evaluated run"
                            description: "Must contain a config, checkpoint and eval-selected threshold"
                            alignEditorLeft: true
                            FormComboBox {
                                id: runSelector
                                Layout.fillWidth: true
                                model: runModel
                                textRole: "name"
                                valueRole: "runPath"
                                enabled: runModel.count > 0 && !testController.running
                                onCurrentValueChanged: testController.inspectSource(
                                    String(currentValue || "")
                                )
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: testController.sourceMessage
                            color: testController.sourceReady ? Theme.green : Theme.amber
                            font.pixelSize: 11
                            wrapMode: Text.WordWrap
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Frozen test configuration"

                        GridLayout {
                            Layout.fillWidth: true
                            columns: 2
                            columnSpacing: 18
                            rowSpacing: 10

                            Text { text: "Model"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.model || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Test dataset"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.dataset || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Prediction threshold"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.threshold || "\u2014"; color: Theme.cyan; font.pixelSize: 11; font.bold: true }
                            Text { text: "Postprocessing"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.postprocessing || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Tiling"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.tiling || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                            Text { text: "Split strategy"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Text { Layout.fillWidth: true; text: testController.sourceDetails.splitStrategy || "\u2014"; color: Theme.textPrimary; font.pixelSize: 11 }
                        }
                    }

                    ConfigSection {
                        Layout.fillWidth: true
                        title: "Readiness"

                        Repeater {
                            model: [
                                { "label": "Configuration snapshot", "ready": testController.sourceReadiness.config === true },
                                { "label": "Model checkpoint", "ready": testController.sourceReadiness.checkpoint === true },
                                { "label": "Evaluation-selected threshold", "ready": testController.sourceReadiness.threshold === true },
                                { "label": "Raw test dataset", "ready": testController.sourceReadiness.dataset === true }
                            ]
                            delegate: RowLayout {
                                required property var modelData
                                Layout.fillWidth: true
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.label
                                    color: Theme.textSecondary
                                    font.pixelSize: 11
                                }
                                StatusBadge {
                                    text: modelData.ready ? "Ready" : "Missing"
                                    tone: modelData.ready ? "success" : "error"
                                }
                            }
                        }
                    }

                    Rectangle {
                        visible: testController.priorTestCount > 0
                        Layout.fillWidth: true
                        Layout.preferredHeight: priorWarning.implicitHeight + 24
                        radius: Theme.radius
                        color: Qt.rgba(Theme.amber.r, Theme.amber.g, Theme.amber.b, 0.10)
                        border.color: Qt.rgba(Theme.amber.r, Theme.amber.g, Theme.amber.b, 0.45)
                        Text {
                            id: priorWarning
                            anchors.fill: parent
                            anchors.margins: 12
                            text: "This source run has already been tested "
                                + testController.priorTestCount
                                + " time(s). Repeated use of the held-out test set should be avoided when making model decisions."
                            color: Theme.amber
                            font.pixelSize: 11
                            wrapMode: Text.WordWrap
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: methodologyText.implicitHeight + 28
                        radius: Theme.radius
                        color: Theme.surfaceRaised
                        border.color: Theme.border
                        Text {
                            id: methodologyText
                            anchors.fill: parent
                            anchors.margins: 14
                            text: "The final test reuses the selected run's checkpoint, preprocessing, decoder, postprocessing and evaluation-selected threshold. These values cannot be changed here. A new run is created; the source run is never modified."
                            color: Theme.textSecondary
                            font.pixelSize: 11
                            wrapMode: Text.WordWrap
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
                            Text { text: "Final test execution"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                            Text { text: "Frozen evaluation settings on the held-out test split"; color: Theme.textSecondary; font.pixelSize: 10 }
                        }
                        StatusBadge {
                            text: testController.status
                            tone: testController.running
                                ? "active"
                                : (testController.status === "Completed"
                                    ? "success"
                                    : (testController.errorMessage.length > 0 ? "error" : "neutral"))
                        }
                    }

                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Test data preparation"
                        subtitle: "Create the frozen test split and prepare model inputs"
                        executionState: testController.preparationStageState
                        accentColor: Theme.cyan
                    }
                    Text { Layout.alignment: Qt.AlignHCenter; text: "\u2193"; color: Theme.textSecondary; font.pixelSize: 18 }
                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Test inference"
                        subtitle: "Load the checkpoint and evaluate with the fixed threshold"
                        executionState: testController.inferenceStageState
                        accentColor: Theme.accentBright
                    }
                    Text { Layout.alignment: Qt.AlignHCenter; text: "\u2193"; color: Theme.textSecondary; font.pixelSize: 18 }
                    ExecutionStage {
                        Layout.fillWidth: true
                        title: "Metrics & output"
                        subtitle: "Save metrics, visualizations, summary and plots"
                        executionState: testController.outputStageState
                        accentColor: Theme.green
                    }

                    Text {
                        visible: testController.errorMessage.length > 0
                        Layout.fillWidth: true
                        text: testController.errorMessage
                        color: Theme.red
                        font.pixelSize: 11
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        Button {
                            text: "Stop"
                            visible: testController.running
                            onClicked: testController.stop()
                        }
                        Item { Layout.fillWidth: true }
                        Button {
                            text: testController.running ? "Running..." : "Execute final test"
                            enabled: testController.sourceReady && !testController.running
                                && !predictionController.running && !queueController.running
                                && !compareController.running
                            onClicked: testController.startTest(
                                String(runSelector.currentValue || "")
                            )
                        }
                    }

                    ExecutionProgress {
                        Layout.fillWidth: true
                        controller: testController
                        showOverall: false
                    }

                    Rectangle {
                        visible: testController.resultPath.length > 0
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
                                Text { text: "Test run created"; color: Theme.green; font.pixelSize: 11; font.bold: true }
                                Text { Layout.fillWidth: true; text: testController.resultPath; color: Theme.textSecondary; font.pixelSize: 10; elide: Text.ElideMiddle }
                            }
                            Button {
                                text: "Open in Runs"
                                onClicked: {
                                    runModel.refresh()
                                    guiController.navigate(2)
                                }
                            }
                        }
                    }

                    LogPanel {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 240
                        Layout.minimumHeight: 180
                        title: "Execution output"
                        content: testController.outputText
                        clearAction: function() { testController.clearOutput() }
                    }
                    Item { Layout.preferredHeight: 1 }
                }
            }
        }
    }

    Connections {
        target: testController
        function onExecutionCompleted(succeeded) {
            if (succeeded)
                runModel.refresh()
        }
    }
}
