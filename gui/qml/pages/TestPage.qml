import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../components"

Item {
    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.bottomMargin: 24
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            Text {
                text: "Final test execution"
                color: Theme.textPrimary
                font.pixelSize: 17
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            StatusBadge {
                text: testController.status
                tone: testController.running
                    ? "active"
                    : (testController.status === "Completed" ? "success"
                    : (testController.errorMessage.length > 0 ? "error" : "neutral"))
            }
            Button { text: "Refresh runs"; enabled: !testController.running; onClicked: runModel.refresh() }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 138
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            GridLayout {
                anchors.fill: parent
                anchors.margins: 18
                columns: 3
                columnSpacing: 14
                rowSpacing: 10

                Text { text: "Evaluated run"; color: Theme.textSecondary; font.pixelSize: 11 }
                FormComboBox {
                    id: runSelector
                    Layout.fillWidth: true
                    Layout.columnSpan: 2
                    model: runModel
                    textRole: "name"
                    valueRole: "runPath"
                    enabled: runModel.count > 0 && !testController.running
                }
                Text {
                    Layout.columnSpan: 2
                    Layout.fillWidth: true
                    text: "The selected run must contain a checkpoint, config, and evaluation-selected threshold. The test tool creates a new run and never modifies the source."
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                RowLayout {
                    Button {
                        text: "Execute final test"
                        enabled: runModel.count > 0 && !testController.running
                            && !predictionController.running && !queueController.running
                            && !compareController.running
                        onClicked: testController.startTest(String(runSelector.currentValue || ""))
                    }
                    Button {
                        text: "Stop"
                        enabled: testController.running
                        onClicked: testController.stop()
                    }
                }
            }
        }

        Text {
            visible: testController.errorMessage.length > 0
            Layout.fillWidth: true
            text: testController.errorMessage
            color: Theme.red
            font.pixelSize: 11
            wrapMode: Text.WordWrap
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 5
            RowLayout {
                Layout.fillWidth: true
                Text { Layout.preferredWidth: 210; text: testController.progressLabel; color: Theme.textSecondary; font.pixelSize: 11 }
                Text { Layout.fillWidth: true; text: testController.progressDetail; color: Theme.textPrimary; font.pixelSize: 11 }
            }
            ProgressBar {
                Layout.fillWidth: true
                from: 0
                to: 1
                value: testController.progressValue
            }
        }

        Text {
            visible: testController.resultPath.length > 0
            Layout.fillWidth: true
            text: "Created run: " + testController.resultPath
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
                    Button { text: "Clear"; onClicked: testController.clearOutput() }
                }
                ScrollView {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    TextArea {
                        text: testController.outputText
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
