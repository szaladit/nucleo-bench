import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../components"

Item {
    id: page
    objectName: "exportedRunsPage"
    onVisibleChanged: if (visible) exportedRunModel.refresh()

    Dialog {
        id: detailsDialog
        objectName: "exportedRunDetailsDialog"
        property string details: ""
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 760
        height: 560
        modal: true
        title: "Export details"
        footer: DialogButtonBox { Button { text: "Close"; onClicked: detailsDialog.close() } }
        contentItem: ScrollView {
            TextArea {
                text: detailsDialog.details
                readOnly: true
                wrapMode: TextEdit.WrapAnywhere
                color: Theme.textPrimary
            }
        }
        background: Rectangle { color: Theme.surface; radius: Theme.radiusLarge; border.color: Theme.border }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.bottomMargin: 24
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Text { text: "Saved ONNX exports"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
            Item { Layout.fillWidth: true }
            StatusBadge { text: exportedRunModel.count + " exports"; tone: "neutral" }
            Button {
                text: "Open exports folder"
                enabled: exportedRunModel.count > 0
                onClicked: Qt.openUrlExternally(exportedRunModel.rootUrl)
            }
            Button { text: "Refresh"; onClicked: exportedRunModel.refresh() }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ListView {
                id: exportList
                objectName: "exportedRunsList"
                anchors.fill: parent
                anchors.margins: 14
                spacing: 8
                clip: true
                model: exportedRunModel
                ScrollBar.vertical: ScrollBar {}

                delegate: Rectangle {
                    required property string exportName
                    required property string modelName
                    required property string sourceRun
                    required property string inputShape
                    required property string verification
                    required property string modified
                    required property string fileSize
                    required property string folderUrl
                    required property string detailsText
                    width: exportList.width
                    height: 110
                    radius: Theme.radiusSmall
                    color: Theme.surfaceRaised
                    border.color: Theme.border

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 5
                            Text {
                                Layout.fillWidth: true
                                text: exportName + "  |  " + modelName
                                color: Theme.textPrimary
                                font.pixelSize: 13
                                font.bold: true
                                elide: Text.ElideMiddle
                            }
                            Text {
                                Layout.fillWidth: true
                                text: "Source: " + sourceRun
                                color: Theme.textSecondary
                                font.pixelSize: 11
                                elide: Text.ElideMiddle
                            }
                            Text {
                                text: modified + "  |  " + fileSize + "  |  Input: " + inputShape
                                color: Theme.textSecondary
                                font.pixelSize: 11
                            }
                        }
                        StatusBadge {
                            text: "Raw-output check: " + verification
                            tone: verification === "passed" ? "success" : "warning"
                        }
                        Button {
                            objectName: "exportedRunDetailsButton"
                            text: "Details"
                            onClicked: { detailsDialog.details = detailsText; detailsDialog.open() }
                        }
                        Button { text: "Open folder"; onClicked: Qt.openUrlExternally(folderUrl) }
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: exportedRunModel.count === 0
                    text: "No exported runs found. Export a model from Saved runs."
                    color: Theme.textSecondary
                    font.pixelSize: 12
                }
            }
        }
    }
}
