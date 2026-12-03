import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../components"

Item {
    id: page
    property string loadErrorMessage: ""
    property string evaluationView: "overview"
    property var galleryItems: evaluationView === "plots"
        ? runEvaluationController.plotImages
        : runEvaluationController.visualImages

    Dialog {
        id: onnxDialog
        objectName: "onnxExportDialog"
        property string sourceRun: ""
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 780
        height: 560
        modal: true
        title: "Export saved model to ONNX"
        footer: DialogButtonBox {
            visible: !onnxExportController.running
            Button {
                text: "Close"
                onClicked: onnxDialog.close()
            }
        }
        closePolicy: onnxExportController.running ? Popup.NoAutoClose : Popup.CloseOnEscape
        contentItem: ColumnLayout {
            spacing: 12
            Text {
                Layout.fillWidth: true
                text: onnxDialog.sourceRun
                color: Theme.textPrimary
                wrapMode: Text.WrapAnywhere
            }
            Text {
                Layout.fillWidth: true
                text: "Exports the saved model and verifies its raw outputs with ONNX Runtime. "
                    + "Instance-mask postprocessing remains outside the ONNX file."
                color: Theme.textSecondary
                wrapMode: Text.WordWrap
            }
            RowLayout {
                Text { text: "Patch size:"; color: Theme.textPrimary }
                Text {
                    objectName: "onnxInputSizeLabel"
                    text: onnxExportController.inputSize > 0
                        ? onnxExportController.inputSize + " × " + onnxExportController.inputSize + " px"
                        : "Unavailable"
                    color: Theme.textPrimary
                    font.bold: true
                }
                Item { Layout.fillWidth: true }
                Button {
                    objectName: "onnxExportStartButton"
                    text: "Export ONNX"
                    enabled: onnxExportController.canExport && !onnxExportController.running && !queueController.running
                        && !testController.running && !predictionController.running
                        && !compareController.running
                    onClicked: onnxExportController.startExport(onnxDialog.sourceRun)
                }
                Button {
                    text: "Stop"
                    enabled: onnxExportController.running
                    onClicked: onnxExportController.stop()
                }
            }
            Text {
                Layout.fillWidth: true
                text: onnxExportController.status
                color: onnxExportController.errorMessage.length ? Theme.red : Theme.textPrimary
            }
            Text {
                Layout.fillWidth: true
                visible: onnxExportController.errorMessage.length > 0
                text: onnxExportController.errorMessage
                color: Theme.red
                wrapMode: Text.WrapAnywhere
                maximumLineCount: 3
                elide: Text.ElideRight
            }
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                TextArea {
                    text: onnxExportController.outputText
                    readOnly: true
                    wrapMode: TextEdit.WrapAnywhere
                    color: Theme.textPrimary
                    onTextChanged: cursorPosition = length
                }
            }
            Text {
                Layout.fillWidth: true
                visible: onnxExportController.resultPath.length > 0
                text: "Saved to: " + onnxExportController.resultPath
                color: Theme.green
                wrapMode: Text.WrapAnywhere
            }
            Button {
                text: "Open export folder"
                enabled: onnxExportController.resultPath.length > 0
                onClicked: Qt.openUrlExternally(onnxExportController.resultUrl)
            }
        }
        background: Rectangle { color: Theme.surface; radius: Theme.radiusLarge; border.color: Theme.border }
    }

    function requestDeletion(action) {
        deleteDialog.action = action
        deleteDialog.open()
    }

    function importSelectedRuns(allowOverwrite) {
        if (configController.importRunConfigs(runModel.selectedPaths, allowOverwrite)) {
            runModel.clearSelection()
            guiController.navigate(0)
        } else {
            loadErrorMessage = configController.message
            loadErrorDialog.open()
        }
    }

    function requestRunImport() {
        if (runModel.selectedCount > configController.maximumCount) {
            loadErrorMessage = "At most " + configController.maximumCount
                + " run configurations can be loaded into Train & Eval at once."
            loadErrorDialog.open()
            return
        }
        var overflow = configController.count + runModel.selectedCount
            - configController.maximumCount
        if (overflow > 0) {
            overwriteDialog.overwriteCount = overflow
            overwriteDialog.open()
        } else {
            importSelectedRuns(false)
        }
    }

    Dialog {
        id: loadErrorDialog
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 460
        modal: true
        title: "Run configurations could not be loaded"
        standardButtons: Dialog.Ok
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape
        contentItem: Text {
            width: parent.width
            text: page.loadErrorMessage
            color: Theme.textPrimary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
        background: Rectangle {
            radius: Theme.radiusLarge
            color: Theme.surfaceRaised
            border.color: Theme.red
        }
    }

    Dialog {
        id: overwriteDialog
        property int overwriteCount: 0
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 500
        modal: true
        title: "Replace Train & Eval configurations?"
        standardButtons: Dialog.Yes | Dialog.No
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape
        contentItem: Text {
            width: parent.width
            text: "Train & Eval can contain at most " + configController.maximumCount
                + " configurations. Loading the selected runs will replace the last "
                + overwriteDialog.overwriteCount + " existing configuration(s). Do you want to continue?"
            color: Theme.textPrimary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
        background: Rectangle {
            radius: Theme.radiusLarge
            color: Theme.surfaceRaised
            border.color: Theme.amber
        }
        onAccepted: page.importSelectedRuns(true)
    }

    Dialog {
        id: compareSelectionDialog
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 460
        modal: true
        title: "Cannot compare selected runs"
        standardButtons: Dialog.Ok
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape
        contentItem: Text {
            width: parent.width
            text: "Exactly two runs must be selected for comparison. Currently selected: "
                + runModel.selectedCount + "."
            color: Theme.textPrimary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
        background: Rectangle {
            radius: Theme.radiusLarge
            color: Theme.surfaceRaised
            border.color: Theme.amber
        }
    }

    Dialog {
        id: deleteDialog
        property string action: "selected"
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 460
        modal: true
        title: action === "all" ? "Delete all runs?" : "Delete selected runs?"
        standardButtons: Dialog.Yes | Dialog.No
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape

        contentItem: Text {
            width: parent.width
            text: deleteDialog.action === "all"
                ? "Are you sure you want to permanently delete all " + runModel.count + " run folders? This action cannot be undone."
                : "Are you sure you want to permanently delete " + runModel.selectedCount + " selected run folder(s)? This action cannot be undone."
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
                runModel.deleteAll()
            else
                runModel.deleteSelected()
            if (runEvaluationController.isOpen
                    && !runModel.containsPath(runEvaluationController.runPath))
                runEvaluationController.closeRun()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 28
        anchors.rightMargin: 28
        anchors.bottomMargin: 24
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            Text { text: "Completed and in-progress runs"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
            Item { Layout.fillWidth: true }
            StatusBadge {
                visible: runModel.selectedCount > 0
                text: runModel.selectedCount + " selected"
                tone: "active"
            }
            StatusBadge { text: runModel.count + " runs"; tone: "neutral" }
            Button {
                text: "Clear selection"
                visible: runModel.selectedCount > 0
                onClicked: runModel.clearSelection()
            }
            Button {
                objectName: "savedRunsOnnxExportButton"
                text: "Export ONNX"
                enabled: runModel.selectedCount === 1 && !queueController.running
                    && !testController.running && !predictionController.running
                    && !compareController.running && !onnxExportController.running
                onClicked: {
                    onnxDialog.sourceRun = runModel.selectedPaths[0]
                    onnxExportController.prepareExport(onnxDialog.sourceRun)
                    onnxDialog.open()
                }
            }
            Button {
                objectName: "savedRunsLoadButton"
                text: "Load runs to Train && Eval"
                enabled: runModel.selectedCount > 0 && !queueController.running
                    && !testController.running && !predictionController.running
                    && !compareController.running && !onnxExportController.running
                onClicked: page.requestRunImport()
            }
            Button {
                text: "Compare selected runs"
                enabled: runModel.selectedCount > 0
                    && !queueController.running
                    && !compareController.running
                    && !testController.running
                    && !predictionController.running
                onClicked: {
                    if (runModel.selectedCount !== 2) {
                        compareSelectionDialog.open()
                    } else if (compareController.startComparison(runModel.selectedPaths)) {
                        guiController.navigate(3)
                    }
                }
            }
            Button {
                text: "Delete selected"
                enabled: runModel.selectedCount > 0 && !queueController.running
                    && !testController.running && !predictionController.running
                    && !compareController.running && !onnxExportController.running
                onClicked: page.requestDeletion("selected")
            }
            Button {
                text: "Delete all"
                enabled: runModel.count > 0 && !queueController.running
                    && !testController.running && !predictionController.running
                    && !compareController.running && !onnxExportController.running
                onClicked: page.requestDeletion("all")
            }
            Button { text: "Refresh"; onClicked: runModel.refresh() }
        }

        Text {
            visible: runModel.operationMessage.length > 0
            Layout.fillWidth: true
            text: runModel.operationMessage
            color: Theme.textSecondary
            font.pixelSize: 10
            wrapMode: Text.WrapAnywhere
            textFormat: Text.PlainText
        }

        Text {
            visible: runEvaluationController.errorMessage.length > 0
            Layout.fillWidth: true
            text: runEvaluationController.errorMessage
            color: Theme.red
            font.pixelSize: 10
            wrapMode: Text.WordWrap
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: !runEvaluationController.isOpen
            Layout.preferredHeight: runEvaluationController.isOpen ? 250 : 0
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ListView {
                id: runList
                anchors.fill: parent
                anchors.margins: 14
                spacing: 8
                clip: true
                model: runModel

                delegate: Rectangle {
                    required property int index
                    required property string name
                    required property string runPath
                    required property string modelName
                    required property string dice
                    required property string modified
                    required property bool selected
                    readonly property bool evaluationOpen: runEvaluationController.runPath === runPath
                    width: runList.width
                    height: 66
                    radius: Theme.radiusSmall
                    color: selected || evaluationOpen ? Qt.rgba(Theme.accent.r, Theme.accent.g, Theme.accent.b, 0.12) : Theme.surfaceRaised
                    border.color: evaluationOpen ? Theme.cyan : (selected ? Theme.accentBright : Theme.border)
                    border.width: selected || evaluationOpen ? 2 : 1

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        CheckBox {
                            Layout.preferredWidth: 32
                            Layout.minimumWidth: 32
                            Layout.maximumWidth: 32
                            checked: selected
                            enabled: !queueController.running
                            onClicked: runModel.toggleSelected(index)
                        }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            Layout.fillHeight: true
                            Column {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                spacing: 2
                                Text {
                                    width: parent.width
                                    text: name
                                    color: Theme.textPrimary
                                    font.pixelSize: 13
                                    font.bold: true
                                    elide: Text.ElideRight
                                }
                                Text {
                                    width: parent.width
                                    text: modified
                                    color: Theme.textSecondary
                                    font.pixelSize: 10
                                    elide: Text.ElideRight
                                }
                            }
                        }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            Layout.fillHeight: true
                            Text {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.verticalCenter: parent.verticalCenter
                                text: modelName
                                color: Theme.textSecondary
                                font.pixelSize: 12
                                elide: Text.ElideRight
                            }
                        }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            Layout.fillHeight: true
                            Column {
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                Text { text: "Eval Dice"; color: Theme.textSecondary; font.pixelSize: 9 }
                                Text { text: dice; color: Theme.green; font.pixelSize: 14; font.bold: true }
                            }
                        }
                        Item {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            Layout.fillHeight: true
                            Button {
                                anchors.centerIn: parent
                                width: Math.min(120, parent.width)
                                text: evaluationOpen ? "Close" : "Open eval"
                                enabled: !queueController.running && !testController.running
                                    && !predictionController.running && !compareController.running
                                onClicked: {
                                    if (evaluationOpen) {
                                        runEvaluationController.closeRun()
                                    } else if (runEvaluationController.openRun(runPath)) {
                                        page.evaluationView = "overview"
                                    }
                                }
                            }
                        }
                    }
                }

                Text {
                    anchors.centerIn: parent
                    visible: runModel.count === 0
                    text: "No run folders found."
                    color: Theme.textSecondary
                }
            }
        }

        Rectangle {
            visible: runEvaluationController.isOpen
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 14
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true
                    ColumnLayout {
                        Layout.fillWidth: true
                        Text {
                            Layout.fillWidth: true
                            text: runEvaluationController.title
                            color: Theme.textPrimary
                            font.pixelSize: 15
                            font.bold: true
                            elide: Text.ElideMiddle
                        }
                        Text {
                            Layout.fillWidth: true
                            text: runEvaluationController.runPath
                            color: Theme.textSecondary
                            font.pixelSize: 9
                            elide: Text.ElideMiddle
                        }
                    }
                    Button {
                        id: overviewTabButton
                        text: "Overview"
                        onClicked: page.evaluationView = "overview"
                        background: Rectangle {
                            radius: Theme.radiusSmall
                            color: overviewTabButton.hovered ? Theme.surfaceRaised : "transparent"
                            border.width: page.evaluationView === "overview" ? 2 : 0
                            border.color: Theme.accentBright
                        }
                    }
                    Button {
                        id: plotsTabButton
                        text: "Plots (" + runEvaluationController.plotImages.length + ")"
                        enabled: runEvaluationController.plotImages.length > 0
                        onClicked: {
                            page.evaluationView = "plots"
                            imageSelector.currentIndex = 0
                        }
                        background: Rectangle {
                            radius: Theme.radiusSmall
                            color: plotsTabButton.hovered ? Theme.surfaceRaised : "transparent"
                            border.width: page.evaluationView === "plots" ? 2 : 0
                            border.color: Theme.accentBright
                        }
                    }
                    Button {
                        id: visualsTabButton
                        text: "Eval visuals (" + runEvaluationController.visualImages.length + ")"
                        enabled: runEvaluationController.visualImages.length > 0
                        onClicked: {
                            page.evaluationView = "visuals"
                            imageSelector.currentIndex = 0
                        }
                        background: Rectangle {
                            radius: Theme.radiusSmall
                            color: visualsTabButton.hovered ? Theme.surfaceRaised : "transparent"
                            border.width: page.evaluationView === "visuals" ? 2 : 0
                            border.color: Theme.accentBright
                        }
                    }
                    Button { text: "Close"; onClicked: runEvaluationController.closeRun() }
                }

                StackLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    currentIndex: page.evaluationView === "overview" ? 0 : 1

                    ScrollView {
                        contentWidth: availableWidth
                        clip: true
                        ColumnLayout {
                            width: parent.width
                            spacing: 12

                            GridLayout {
                                Layout.fillWidth: true
                                columns: 4
                                columnSpacing: 22
                                rowSpacing: 7
                                Repeater {
                                    model: [
                                        "Model", "Training dataset", "Evaluation dataset",
                                        "Split strategy", "Epochs", "Prediction threshold",
                                        "Mean training loss"
                                    ]
                                    delegate: ColumnLayout {
                                        required property string modelData
                                        Layout.fillWidth: true
                                        Text { text: modelData; color: Theme.textSecondary; font.pixelSize: 9 }
                                        Text {
                                            Layout.fillWidth: true
                                            text: String(runEvaluationController.overview[modelData] || "â€”")
                                            color: Theme.textPrimary
                                            font.pixelSize: 12
                                            font.bold: true
                                            elide: Text.ElideRight
                                        }
                                    }
                                }
                            }

                            Text { text: "Semantic metrics"; color: Theme.textPrimary; font.pixelSize: 13; font.bold: true }
                            Flow {
                                Layout.fillWidth: true
                                spacing: 10
                                Repeater {
                                    model: runEvaluationController.semanticMetrics
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: 150; height: 58; radius: Theme.radiusSmall
                                        color: Theme.surfaceRaised; border.color: Theme.border
                                        Column {
                                            anchors.centerIn: parent
                                            spacing: 3
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.label; color: Theme.textSecondary; font.pixelSize: 9 }
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.value; color: Theme.green; font.pixelSize: 16; font.bold: true }
                                        }
                                    }
                                }
                            }

                            Text { text: "Instance quality"; color: Theme.textPrimary; font.pixelSize: 13; font.bold: true }
                            Flow {
                                Layout.fillWidth: true
                                spacing: 10
                                Repeater {
                                    model: runEvaluationController.instanceMetrics
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: 150; height: 58; radius: Theme.radiusSmall
                                        color: Theme.surfaceRaised; border.color: Theme.border
                                        Column {
                                            anchors.centerIn: parent; spacing: 3
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.label; color: Theme.textSecondary; font.pixelSize: 9 }
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.value; color: Theme.cyan; font.pixelSize: 16; font.bold: true }
                                        }
                                    }
                                }
                            }

                            Text { text: "Instance detection counts"; color: Theme.textPrimary; font.pixelSize: 13; font.bold: true }
                            Flow {
                                Layout.fillWidth: true
                                spacing: 10
                                Repeater {
                                    model: runEvaluationController.detectionMetrics
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: 180; height: 58; radius: Theme.radiusSmall
                                        color: Theme.surfaceRaised; border.color: Theme.border
                                        Column {
                                            anchors.centerIn: parent; spacing: 3
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.label; color: Theme.textSecondary; font.pixelSize: 9 }
                                            Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.value; color: modelData.label === "True Positive" ? Theme.green : (modelData.label === "False Positive" ? Theme.red : Theme.cyan); font.pixelSize: 16; font.bold: true }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    ColumnLayout {
                        spacing: 8
                        RowLayout {
                            Layout.fillWidth: true
                            FormComboBox {
                                id: imageSelector
                                Layout.fillWidth: true
                                model: page.galleryItems
                                textRole: "name"
                                valueRole: "url"
                            }
                            Button {
                                text: "Open image"
                                enabled: imageSelector.currentValue !== undefined
                                onClicked: Qt.openUrlExternally(String(imageSelector.currentValue))
                            }
                        }
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            radius: Theme.radiusSmall
                            color: "#0c1120"
                            border.color: Theme.border
                            Image {
                                anchors.fill: parent
                                anchors.margins: 8
                                source: imageSelector.currentValue || ""
                                fillMode: Image.PreserveAspectFit
                                asynchronous: true
                                cache: false
                            }
                            Text {
                                anchors.centerIn: parent
                                visible: page.galleryItems.length === 0
                                text: "No images found for this run."
                                color: Theme.textSecondary
                            }
                        }
                    }
                }
            }
        }
    }
}
