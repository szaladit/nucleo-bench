import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "pages"

ApplicationWindow {
    id: window
    width: 1560
    height: 900
    minimumWidth: 1560
    minimumHeight: 700
    visible: true
    color: Theme.background
    title: guiController.applicationName
    palette.window: Theme.background
    palette.windowText: Theme.textPrimary
    palette.base: Theme.background
    palette.text: Theme.textPrimary
    palette.button: Theme.surfaceRaised
    palette.buttonText: Theme.textPrimary
    palette.highlight: Theme.accent
    palette.highlightedText: "white"
    palette.placeholderText: Theme.textSecondary
    palette.link: "#22D3EE"
    palette.linkVisited: "#22D3EE"

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Sidebar {
            Layout.fillHeight: true
            Layout.preferredWidth: 238
            currentIndex: guiController.currentPage
            onPageSelected: function(index) { guiController.navigate(index) }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
                color: Theme.background

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 28
                    anchors.rightMargin: 28

                    Column {
                        spacing: 3
                        Text {
                            text: ["Train & Eval", "Datasets", "Saved runs", "Compared runs", "Exported runs", "Test", "Prediction", "About", "Settings"][guiController.currentPage]
                            color: Theme.textPrimary
                            font.pixelSize: 22
                            font.bold: true
                        }
                        Text {
                            text: "Nuclei segmentation experiment workspace"
                            color: Theme.textSecondary
                            font.pixelSize: 12
                        }
                    }
                    Item { Layout.fillWidth: true }
                    StatusBadge {
                        text: queueController.status
                        tone: queueController.running ? "active" : (queueController.status === "Completed" ? "success" : "neutral")
                    }
                }
            }

            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: guiController.currentPage

                WorkspacePage {}
                DatasetsPage {}
                RunsPage {}
                ComparePage {}
                ExportedRunsPage {}
                TestPage {}
                PredictionPage {}
                AboutPage {}
                SettingsPage {}
            }
        }
    }
}
