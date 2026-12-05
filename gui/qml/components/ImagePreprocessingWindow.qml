import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Window
import ".."

ApplicationWindow {
    id: editorWindow
    objectName: "imagePreprocessingWindow"
    required property var controller
    width: Math.min(1440, Screen.width - 80)
    height: Math.min(920, Screen.height - 80)
    minimumWidth: 1100
    minimumHeight: 700
    visible: false
    modality: Qt.ApplicationModal
    title: "Image Preprocessing Settings"
    color: Theme.background
    property real previewZoom: 1.0
    readonly property int filterSliderWidth: 320
    palette.window: Theme.background
    palette.windowText: Theme.textPrimary
    palette.base: Theme.background
    palette.text: Theme.textPrimary
    palette.button: Theme.surfaceRaised
    palette.buttonText: Theme.textPrimary
    palette.highlight: Theme.accent
    palette.highlightedText: "white"
    onClosing: controller.discard()

    Shortcut { sequence: "Escape"; enabled: editorWindow.visible; onActivated: editorWindow.close() }

    FileDialog {
        id: sampleDialog
        objectName: "imagePreprocessingFileDialog"
        title: "Select up to four sample images"
        fileMode: FileDialog.OpenFiles
        nameFilters: ["Images (*.png *.tif *.tiff *.jpg *.jpeg *.bmp)"]
        onAccepted: editorWindow.controller.setImages(selectedFiles)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            Button { text: "Select sample images…"; onClicked: sampleDialog.open() }
            CheckBox { id: originalView; text: "Show original" }
            Text { text: "Zoom"; color: Theme.textSecondary }
            Slider {
                Layout.preferredWidth: 140
                from: 1; to: 4; value: 1; stepSize: 0.1
                onMoved: editorWindow.previewZoom = value
            }
            Item { Layout.fillWidth: true }
            Text { text: editorWindow.controller.busy ? "Updating preview…" : ""; color: Theme.cyan }
        }
        Text {
            Layout.fillWidth: true
            text: "These are preview samples only. The same saved filter chain is applied to every image in the selected dataset."
            color: Theme.textSecondary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }

        RowLayout {
            objectName: "imagePreprocessingPreviewRow"
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: editorWindow.height * 0.55
            Layout.minimumHeight: 240
            spacing: 10
            Repeater {
                model: editorWindow.controller.previews
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.minimumWidth: 0
                    Layout.minimumHeight: 0
                    color: Theme.surface
                    border.color: Theme.border
                    radius: 8
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 8
                        spacing: 6
                        Text {
                            Layout.fillWidth: true
                            text: modelData.name
                            color: Theme.textPrimary
                            elide: Text.ElideMiddle
                            font.pixelSize: 11
                        }
                        Flickable {
                            id: previewArea
                            objectName: "imagePreprocessingPreviewArea_" + index
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            clip: true
                            contentWidth: width * editorWindow.previewZoom
                            contentHeight: height * editorWindow.previewZoom
                            Image {
                                objectName: "imagePreprocessingPreview_" + index
                                width: previewArea.contentWidth
                                height: previewArea.contentHeight
                                source: originalView.checked ? modelData.original : modelData.processed
                                fillMode: Image.PreserveAspectFit
                                cache: false
                                asynchronous: true
                            }
                            Text {
                                anchors.centerIn: parent
                                visible: modelData.original === ""
                                text: "Select a sample image"
                                color: Theme.textSecondary
                                font.pixelSize: 11
                            }
                        }
                    }
                }
            }
        }

        Text {
            Layout.fillWidth: true
            visible: text.length > 0
            text: editorWindow.controller.errorMessage
            color: Theme.red
            wrapMode: Text.WordWrap
        }
        Text {
            text: "Filter chain · top to bottom · 0% disables a step · Parameters use their original units"
            color: Theme.textSecondary
            font.pixelSize: 12
        }

        ListView {
            id: filterList
            objectName: "imagePreprocessingFilterList"
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: editorWindow.height * 0.35
            Layout.minimumHeight: 180
            clip: true
            spacing: 8
            model: editorWindow.controller.filters
            ScrollBar.vertical: ScrollBar {}
            delegate: Rectangle {
                id: filterRow
                required property string algorithm
                required property string title
                required property real amount
                required property var parameters
                width: filterList.width - 14
                implicitHeight: filterContent.implicitHeight + 20
                color: Theme.surface
                radius: 8
                border.color: amount > 0 ? Theme.accent : Theme.border
                ColumnLayout {
                    id: filterContent
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    anchors.margins: 10
                    spacing: 8
                    RowLayout {
                        Layout.fillWidth: true
                        Text {
                            Layout.preferredWidth: 200
                            text: filterRow.title
                            color: Theme.textPrimary
                            font.pixelSize: 12
                        }
                        Slider {
                            id: amountSlider
                            objectName: "imagePreprocessingAmount_" + filterRow.algorithm
                            Layout.minimumWidth: editorWindow.filterSliderWidth
                            Layout.preferredWidth: editorWindow.filterSliderWidth
                            Layout.maximumWidth: editorWindow.filterSliderWidth
                            from: 0; to: 100; stepSize: 1
                            value: filterRow.amount
                            onMoved: editorWindow.controller.setAmount(filterRow.algorithm, value)
                        }
                        Text {
                            Layout.preferredWidth: 48
                            text: Math.round(amountSlider.value) + "%"
                            color: Theme.textPrimary
                        }
                        CheckBox {
                            id: parameterToggle
                            objectName: "imagePreprocessingParameters_" + filterRow.algorithm
                            text: "Parameters"
                            visible: filterRow.parameters.rowCount() > 0
                        }
                        Item { Layout.fillWidth: true }
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        visible: parameterToggle.checked
                        spacing: 6
                        Repeater {
                            model: filterRow.parameters
                            delegate: RowLayout {
                                required property string key
                                required property string label
                                required property real parameterValue
                                required property real minimum
                                required property real maximum
                                required property real step
                                Layout.fillWidth: true
                                Text { Layout.preferredWidth: 200; text: label; color: Theme.textSecondary; font.pixelSize: 11 }
                                Slider {
                                    id: parameterSlider
                                    objectName: "imagePreprocessingParameter_" + filterRow.algorithm + "_" + key
                                    Layout.minimumWidth: editorWindow.filterSliderWidth
                                    Layout.preferredWidth: editorWindow.filterSliderWidth
                                    Layout.maximumWidth: editorWindow.filterSliderWidth
                                    from: minimum; to: maximum; stepSize: step
                                    value: parameterValue
                                    onMoved: editorWindow.controller.setParameter(filterRow.algorithm, key, value)
                                }
                                Text {
                                    Layout.preferredWidth: 96
                                    text: parameterSlider.value.toFixed(step >= 1 ? 0 : 2)
                                    color: Theme.textPrimary
                                }
                                Item { Layout.fillWidth: true }
                            }
                        }
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Button { objectName: "imagePreprocessingReset"; text: "Reset all"; onClicked: editorWindow.controller.resetAll() }
            Item { Layout.fillWidth: true }
            Button { objectName: "imagePreprocessingDiscard"; text: "Discard"; onClicked: editorWindow.close() }
            Button {
                objectName: "imagePreprocessingApply"
                text: "Apply"
                enabled: editorWindow.controller.errorMessage.length === 0
                onClicked: { if (editorWindow.controller.apply()) editorWindow.close() }
            }
        }
    }
}
