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

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 190
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border
            GridLayout {
                anchors.fill: parent
                anchors.margins: 20
                columns: 4
                columnSpacing: 34
                rowSpacing: 10
                Text { text: "Application"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text {
                    text: guiController.applicationName + " " + guiController.applicationVersion
                    color: Theme.textPrimary
                    font.bold: true
                }
                Text { text: "Queue limit"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text {
                    text: configController.maximumCount + " sequential runs"
                    color: Theme.textPrimary
                }
                Text { text: "User defaults"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: "config/usr_config.py"; color: Theme.textPrimary }
                Text { text: "Queue configurations"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: configController.queueConfigFolder; color: Theme.textPrimary }
                Text { text: "Benchmark presets"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: configController.benchmarkPresetFolder; color: Theme.textPrimary }
                Text { text: "Registered models"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: configController.availableModels.join(", "); color: Theme.textPrimary }
                Text { text: "Execution mode"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: "Isolated QProcess"; color: Theme.green }
                Text { text: "Training framework"; color: Theme.textSecondary; font.pixelSize: 10 }
                Text { text: "PyTorch"; color: Theme.textPrimary }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Text { text: "System diagnostics"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
            Item { Layout.fillWidth: true }
            StatusBadge {
                text: diagnosticsController.running
                    ? diagnosticsController.status
                    : diagnosticsController.overallStatus
                tone: diagnosticsController.running
                    ? "active"
                    : (diagnosticsController.overallStatus === "Healthy" ? "success"
                    : (diagnosticsController.overallStatus === "Warnings" ? "warning"
                    : (diagnosticsController.overallStatus === "Issues found" ? "error" : "neutral")))
            }
            Button {
                text: "Run diagnostics"
                enabled: !diagnosticsController.running
                onClicked: diagnosticsController.startDiagnostics()
            }
            Button {
                text: "Stop"
                enabled: diagnosticsController.running
                onClicked: diagnosticsController.stop()
            }
        }

        Text {
            Layout.fillWidth: true
            text: "Reports the host machine specification, then checks Python, pip, required packages, PyTorch, CUDA, hardware capacity, disk space, and project paths using tools/system_check.py."
            color: Theme.textSecondary
            font.pixelSize: 11
            wrapMode: Text.WordWrap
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
                spacing: 10

                Text {
                    text: "Machine specification"
                    color: Theme.textPrimary
                    font.pixelSize: 13
                    font.bold: true
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 190
                    radius: Theme.radiusSmall
                    color: "#0c1120"
                    border.color: Theme.border

                    ListView {
                        id: systemInfoList
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 3
                        clip: true
                        model: diagnosticsController.systemInfo
                        delegate: Rectangle {
                            required property int index
                            required property var modelData
                            width: systemInfoList.width
                            height: 34
                            radius: 5
                            color: index % 2 === 0 ? Theme.surface : "transparent"
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 10
                                anchors.rightMargin: 10
                                Text {
                                    Layout.preferredWidth: 175
                                    text: modelData.label
                                    color: Theme.textSecondary
                                    font.pixelSize: 10
                                    font.bold: true
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.value
                                    color: Theme.textPrimary
                                    font.pixelSize: 11
                                    elide: Text.ElideRight
                                }
                            }
                        }
                        Text {
                            anchors.centerIn: parent
                            visible: diagnosticsController.systemInfo.length === 0
                            text: diagnosticsController.running
                                ? "Collecting machine information..."
                                : "Run diagnostics to display the host machine specification."
                            color: Theme.textSecondary
                        }
                    }
                }

                Text {
                    text: "Environment checks"
                    color: Theme.textPrimary
                    font.pixelSize: 13
                    font.bold: true
                }

                ListView {
                    id: diagnosticsList
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 6
                    clip: true
                    model: diagnosticsController.items
                    delegate: Rectangle {
                        required property var modelData
                        width: diagnosticsList.width
                        height: 46
                        radius: Theme.radiusSmall
                        color: Theme.surfaceRaised
                        border.color: modelData.status === "OK"
                            ? Qt.rgba(Theme.green.r, Theme.green.g, Theme.green.b, 0.5)
                            : (modelData.status === "WARNING" ? Theme.amber : Theme.red)
                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            Text { Layout.preferredWidth: 190; text: modelData.label; color: Theme.textPrimary; font.bold: true; font.pixelSize: 11 }
                            StatusBadge {
                                text: modelData.status
                                tone: modelData.status === "OK" ? "success" : (modelData.status === "WARNING" ? "warning" : "error")
                            }
                            Text { Layout.fillWidth: true; text: modelData.detail || ""; color: Theme.textSecondary; font.pixelSize: 10; elide: Text.ElideMiddle }
                        }
                    }
                    Text {
                        anchors.centerIn: parent
                        visible: diagnosticsController.items.length === 0 && !diagnosticsController.running
                        text: "Run diagnostics to inspect the current environment."
                        color: Theme.textSecondary
                    }
                    BusyIndicator {
                        anchors.centerIn: parent
                        visible: diagnosticsController.running && diagnosticsController.items.length === 0
                        running: visible
                    }
                }

                Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }

                RowLayout {
                    Layout.fillWidth: true
                    Text { text: "Diagnostic output"; color: Theme.textPrimary; font.pixelSize: 13; font.bold: true }
                    Item { Layout.fillWidth: true }
                    Button { text: "Clear"; onClicked: diagnosticsController.clearOutput() }
                }
                ScrollView {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 150
                    TextArea {
                        text: diagnosticsController.outputText
                        readOnly: true
                        wrapMode: TextEdit.WrapAnywhere
                        color: "#c8d1e8"
                        font.family: "Cascadia Mono"
                        font.pixelSize: 10
                        background: Rectangle { color: "#0c1120"; radius: Theme.radiusSmall; border.color: Theme.border }
                        onTextChanged: cursorPosition = length
                    }
                }
            }
        }
    }
}
