import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../components"

Item {
    id: page

    function requestDeletion(action) {
        deleteDialog.action = action
        deleteDialog.open()
    }

    function closeReportIfDeleted() {
        if (compareController.reportPath.length > 0
                && !comparisonModel.containsPath(compareController.reportPath))
            compareController.closeReport()
    }

    Dialog {
        id: deleteDialog
        property string action: "selected"
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 460
        modal: true
        title: action === "all"
            ? "Delete all comparison reports?"
            : "Delete selected comparison reports?"
        standardButtons: Dialog.Yes | Dialog.No
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape

        contentItem: Text {
            width: parent.width
            text: deleteDialog.action === "all"
                ? "Are you sure you want to permanently delete all "
                    + comparisonModel.count + " comparison reports? This action cannot be undone."
                : "Are you sure you want to permanently delete "
                    + comparisonModel.selectedCount + " selected comparison report(s)? This action cannot be undone."
            color: Theme.textPrimary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
        background: Rectangle {
            radius: Theme.radiusLarge
            color: Theme.surfaceRaised
            border.color: Theme.red
        }
        onAccepted: {
            if (action === "all")
                comparisonModel.deleteAll()
            else
                comparisonModel.deleteSelected()
            page.closeReportIfDeleted()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.bottomMargin: 24
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Text {
                text: "Saved comparison reports"
                color: Theme.textPrimary
                font.pixelSize: 17
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            BusyIndicator {
                visible: compareController.running
                running: visible
                implicitWidth: 28
                implicitHeight: 28
            }
            StatusBadge {
                visible: compareController.running || compareController.errorMessage.length > 0
                text: compareController.status
                tone: compareController.running ? "active" : "error"
            }
            StatusBadge {
                visible: comparisonModel.selectedCount > 0
                text: comparisonModel.selectedCount + " selected"
                tone: "active"
            }
            StatusBadge { text: comparisonModel.count + " reports"; tone: "neutral" }
            Button {
                text: "Clear selection"
                visible: comparisonModel.selectedCount > 0
                enabled: !compareController.running
                onClicked: comparisonModel.clearSelection()
            }
            Button {
                text: "Delete selected"
                enabled: comparisonModel.selectedCount > 0 && !compareController.running
                onClicked: page.requestDeletion("selected")
            }
            Button {
                text: "Delete all"
                enabled: comparisonModel.count > 0 && !compareController.running
                onClicked: page.requestDeletion("all")
            }
            Button {
                text: "Refresh"
                enabled: !compareController.running
                onClicked: comparisonModel.refresh()
            }
        }

        Text {
            visible: compareController.errorMessage.length > 0
            Layout.fillWidth: true
            text: compareController.errorMessage
            color: Theme.red
            font.pixelSize: 11
            wrapMode: Text.WordWrap
        }

        Text {
            visible: comparisonModel.operationMessage.length > 0
            Layout.fillWidth: true
            text: comparisonModel.operationMessage
            color: Theme.textSecondary
            font.pixelSize: 10
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: compareController.reportPath.length === 0
            Layout.preferredHeight: compareController.reportPath.length > 0 ? 240 : 0
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ListView {
                id: comparisonList
                anchors.fill: parent
                anchors.margins: 14
                spacing: 8
                clip: true
                model: comparisonModel

                delegate: Rectangle {
                    required property int index
                    required property string name
                    required property string reportPath
                    required property string modified
                    required property string fileSize
                    required property bool selected
                    readonly property bool opened: compareController.reportPath === reportPath
                    width: comparisonList.width
                    height: 66
                    radius: Theme.radiusSmall
                    color: selected || opened
                        ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.12)
                        : Theme.surfaceRaised
                    border.color: opened
                        ? Theme.cyan
                        : (selected ? Theme.accentBright : Theme.border)
                    border.width: opened || selected ? 2 : 1

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        CheckBox {
                            checked: selected
                            enabled: !compareController.running
                            onClicked: comparisonModel.toggleSelected(index)
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 3
                            Text {
                                Layout.fillWidth: true
                                text: name
                                color: Theme.textPrimary
                                font.pixelSize: 13
                                font.bold: true
                                elide: Text.ElideMiddle
                            }
                            Text {
                                text: modified + "  |  " + fileSize
                                color: Theme.textSecondary
                                font.pixelSize: 10
                            }
                        }
                        Button {
                            text: opened ? "Close" : "Open"
                            enabled: !compareController.running
                            onClicked: {
                                if (opened)
                                    compareController.closeReport()
                                else
                                    compareController.openReport(reportPath)
                            }
                        }
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: comparisonModel.count === 0
                    text: "No comparison reports found."
                    color: Theme.textSecondary
                    font.pixelSize: 12
                }
            }
        }

        Rectangle {
            visible: compareController.reportPath.length > 0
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
                    Text {
                        Layout.fillWidth: true
                        text: compareController.comparisonTitle
                        color: Theme.textPrimary
                        font.pixelSize: 14
                        font.bold: true
                        elide: Text.ElideMiddle
                    }
                    Button {
                        text: "Close"
                        enabled: !compareController.running
                        onClicked: compareController.closeReport()
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: compareController.reportPath
                    color: Theme.textSecondary
                    font.pixelSize: 10
                    elide: Text.ElideMiddle
                }
                ScrollView {
                    id: reportScroll
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    contentWidth: availableWidth
                    TextArea {
                        objectName: "comparisonReportBody"
                        width: reportScroll.availableWidth
                        text: compareController.reportHtml
                        textFormat: Text.RichText
                        persistentSelection: true
                        readOnly: true
                        selectByMouse: true
                        wrapMode: TextEdit.Wrap
                        color: Theme.textPrimary
                        selectionColor: Theme.accent
                        selectedTextColor: "white"
                        font.pixelSize: 13
                        padding: 12
                        background: Rectangle { color: "transparent" }
                    }
                }
            }
        }
    }
}
