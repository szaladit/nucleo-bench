import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick.Window
import ".."
import "../components"

Item {
    id: page
    property var cfg: configController.currentConfig
    property var datasetOptions: ["all_dataset", "consep", "monuseg", "monusac", "cpm17", "pannuke", "lizard", "nuinsseg"]
    property var modelOptions: configController.availableModels
    property var postprocessingOptions: configController.availablePostprocessors
    property var configuredModes: page.cfg.mode || []
    property string decoderName: configController.currentDecoderName
    property bool classicalPostprocessing: page.cfg.postprocessing === "connected_components"
        || page.cfg.postprocessing === "watershed"
    property var morphologyKernelOptions: ["0", "1", "3", "5", "7", "9", "11", "13", "15", "17", "19", "21", "23", "25", "27", "29", "31"]

    ImagePreprocessingWindow {
        id: imagePreprocessingWindow
        controller: configController.imagePreprocessingEditor
        transientParent: page.Window.window
    }

    FileDialog {
        id: presetFileDialog
        objectName: "nativeFileDialog"
        title: "Select benchmark preset"
        currentFolder: configController.benchmarkPresetFolderUrl
        fileMode: FileDialog.OpenFiles
        nameFilters: ["Benchmark presets (*.json)"]
        onAccepted: configController.loadPresetFiles(selectedFiles)
    }

    FileDialog {
        id: savePresetDialog
        objectName: "trainEvalSavePresetDialog"
        title: "Save Train & Eval preset"
        currentFolder: configController.savedPresetFolderUrl
        selectedFile: configController.presetSaveFileUrl
        fileMode: FileDialog.SaveFile
        defaultSuffix: "json"
        nameFilters: ["Train & Eval presets (*.json)"]
        onAccepted: configController.saveCurrentPreset(selectedFile.toString())
    }

    FileDialog {
        id: loadPresetDialog
        objectName: "trainEvalLoadPresetDialog"
        title: "Load Train & Eval presets"
        currentFolder: configController.savedPresetFolderUrl
        fileMode: FileDialog.OpenFiles
        nameFilters: ["Train & Eval presets (*.json)"]
        onAccepted: configController.loadSavedPresetFiles(selectedFiles)
    }

    Dialog {
        id: clearConfigsDialog
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: 460
        modal: true
        title: "Close all configurations?"
        standardButtons: Dialog.Yes | Dialog.No
        footer: EnglishDialogButtonBox { }
        closePolicy: Popup.CloseOnEscape
        contentItem: Text {
            width: parent.width
            text: "Close all " + configController.count
                + " configuration tabs? Unsaved changes will be lost."
            color: Theme.textPrimary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }
        background: Rectangle {
            radius: Theme.radiusLarge
            color: Theme.surfaceRaised
            border.color: Theme.amber
        }
        onAccepted: configController.clearTabs()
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

            ColumnLayout {
                anchors.fill: parent
                spacing: 0

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    color: Theme.sidebar
                    radius: Theme.radiusLarge
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8
                        spacing: 4
                        ListView {
                            id: tabBar
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            orientation: ListView.Horizontal
                            spacing: 4
                            clip: true
                            model: configController.tabs
                            delegate: Rectangle {
                                required property var modelData
                                required property int index
                                width: Math.max(112, Math.min(170, tabName.implicitWidth + 54))
                                height: 40
                                radius: 9
                                color: configController.currentIndex === index ? Theme.surfaceRaised : "transparent"
                                border.color: configController.currentIndex === index ? Theme.accent : "transparent"
                                opacity: modelData.enabled ? 1.0 : 0.48
                                MouseArea { anchors.fill: parent; onClicked: configController.selectTab(index) }
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 6
                                    spacing: 6
                                    Rectangle { width: 7; height: 7; radius: 4; color: modelData.enabled ? Theme.green : Theme.textSecondary }
                                    Text {
                                        id: tabName
                                        Layout.fillWidth: true
                                        text: modelData.name
                                        color: Theme.textPrimary
                                        font.pixelSize: 11
                                        elide: Text.ElideRight
                                    }
                                    ToolButton {
                                        text: "×"
                                        enabled: !queueController.running
                                        onClicked: configController.closeTab(index)
                                        contentItem: Text { text: parent.text; color: Theme.textSecondary; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                                        background: Rectangle { color: parent.hovered ? Theme.border : "transparent"; radius: 6 }
                                    }
                                }
                            }
                        }
                        ToolButton {
                            text: "<"
                            enabled: configController.currentIndex > 0 && !queueController.running
                            onClicked: configController.moveTab(
                                configController.currentIndex,
                                configController.currentIndex - 1
                            )
                            contentItem: Text {
                                text: parent.text
                                color: parent.enabled ? Theme.textPrimary : Theme.textSecondary
                                font.pixelSize: 17
                                font.bold: true
                                horizontalAlignment: Text.AlignHCenter
                                verticalAlignment: Text.AlignVCenter
                            }
                            background: Rectangle {
                                color: parent.hovered ? Theme.surfaceRaised : "transparent"
                                radius: 8
                                border.color: Theme.border
                            }
                            ToolTip.visible: hovered
                            ToolTip.text: "Move selected config left"
                        }
                        ToolButton {
                            text: ">"
                            enabled: configController.currentIndex >= 0
                                && configController.currentIndex < configController.count - 1
                                && !queueController.running
                            onClicked: configController.moveTab(
                                configController.currentIndex,
                                configController.currentIndex + 1
                            )
                            contentItem: Text {
                                text: parent.text
                                color: parent.enabled ? Theme.textPrimary : Theme.textSecondary
                                font.pixelSize: 17
                                font.bold: true
                                horizontalAlignment: Text.AlignHCenter
                                verticalAlignment: Text.AlignVCenter
                            }
                            background: Rectangle {
                                color: parent.hovered ? Theme.surfaceRaised : "transparent"
                                radius: 8
                                border.color: Theme.border
                            }
                            ToolTip.visible: hovered
                            ToolTip.text: "Move selected config right"
                        }
                        ToolButton {
                            text: "+"
                            enabled: configController.count < configController.maximumCount && !queueController.running
                            onClicked: configController.addTab()
                            contentItem: Text { text: parent.text; color: Theme.textPrimary; font.pixelSize: 20; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                            background: Rectangle { color: parent.hovered ? Theme.surfaceRaised : "transparent"; radius: 8; border.color: Theme.border }
                        }
                    }
                }

                RowLayout {
                    objectName: "trainEvalConfigToolbar"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 62
                    Layout.leftMargin: 16
                    Layout.rightMargin: 16
                    spacing: 8
                    FormTextField {
                        Layout.preferredWidth: 230
                        text: configController.currentName
                        enabled: configController.currentIndex >= 0 && !queueController.running
                        onEditingFinished: configController.setCurrentName(text)
                    }
                    FormSwitch {
                        objectName: "trainEvalConfigEnabledSwitch"
                        text: checked ? "Enabled" : "Disabled"
                        checked: configController.currentEnabled
                        enabled: configController.currentIndex >= 0 && !queueController.running
                        onClicked: configController.setCurrentEnabled(checked)
                    }
                    ActionIconButton {
                        objectName: "trainEvalLoadBenchmarkPresetButton"
                        text: "Load benchmark preset"
                        icon.source: "../../assets/icons/actions/benchmark.svg"
                        enabled: !queueController.running
                        onClicked: presetFileDialog.open()
                    }
                    ActionIconButton {
                        objectName: "trainEvalLoadPresetButton"
                        text: "Load preset"
                        icon.source: "../../assets/icons/actions/load-preset.svg"
                        enabled: !queueController.running
                        onClicked: { if (configController.prepareSavedPresetFolder()) loadPresetDialog.open() }
                    }
                    ActionIconButton {
                        objectName: "trainEvalSavePresetButton"
                        text: "Save as preset"
                        icon.source: "../../assets/icons/actions/save-preset.svg"
                        enabled: configController.currentIndex >= 0 && !queueController.running
                        onClicked: { if (configController.prepareSavedPresetFolder()) savePresetDialog.open() }
                    }
                    ActionIconButton {
                        objectName: "trainEvalDefaultConfigButton"
                        text: "Set default config"
                        icon.source: "../../assets/icons/actions/default-config.svg"
                        enabled: configController.currentEnabled && !queueController.running
                        onClicked: configController.resetCurrentFromUserConfig()
                    }
                    ActionIconButton {
                        objectName: "trainEvalCloseAllConfigsButton"
                        text: "Close all configs"
                        icon.source: "../../assets/icons/actions/close-configs.svg"
                        enabled: configController.count > 0 && !queueController.running
                        onClicked: clearConfigsDialog.open()
                    }
                    Item { Layout.fillWidth: true }
                }

                Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }

                ScrollView {
                    objectName: "trainEvalConfigScroll"
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    contentWidth: availableWidth

                    ColumnLayout {
                        objectName: "trainEvalConfigContent"
                        width: parent.width
                        spacing: 12
                        anchors.margins: 14
                        enabled: configController.currentEnabled && !queueController.running
                        opacity: enabled ? 1.0 : 0.42

                        ConfigSection {
                            Layout.fillWidth: true
                            title: "Preprocessing"
                            ConfigSubsection { title: "Image Preprocessing" }
                            ConfigRow {
                                label: "Enable"
                                alignEditorLeft: true
                                FormSwitch {
                                    objectName: "imagePreprocessingEnable"
                                    checked: configController.imagePreprocessingEnabled
                                    onClicked: configController.setImagePreprocessingEnabled(checked)
                                }
                            }
                            ConfigRow {
                                label: "Filter settings"
                                alignEditorLeft: true
                                Button {
                                    id: openPreprocessingButton
                                    objectName: "imagePreprocessingSettingsButton"
                                    text: "Open"
                                    background: Rectangle {
                                        implicitWidth: 80
                                        implicitHeight: 32
                                        radius: 4
                                        color: openPreprocessingButton.down ? Theme.border : Theme.surfaceRaised
                                        border.color: openPreprocessingButton.activeFocus ? Theme.accent : Theme.border
                                    }
                                    onClicked: {
                                        if (configController.editImagePreprocessing()) {
                                            imagePreprocessingWindow.visible = true
                                            imagePreprocessingWindow.requestActivate()
                                        }
                                    }
                                }
                            }
                            ConfigSubsection { title: "Dataset split" }
                            ConfigRow {
                                label: "Split strategy"
                                description: "Official folds or generated 70/15/15 split"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: ["official", "generated"]
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.split_strategy))
                                    onActivated: configController.setStringValue("split_strategy", currentText)
                                }
                            }
                            ConfigSubsection { title: "Tiling" }
                            ConfigRow {
                                label: "Use tiling"
                                FormSwitch { checked: Boolean(page.cfg.use_tiling); onClicked: configController.setBoolValue("use_tiling", checked) }
                            }
                            ConfigRow {
                                label: "Tiling strategy"
                                description: "Blend full outputs or stitch only each tile's valid center"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: configController.availableTilingStrategies
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.tiling_strategy))
                                    onActivated: configController.setStringValue("tiling_strategy", currentText)
                                }
                            }
                            ConfigRow {
                                label: "Tile size"
                                FormSpinBox { Layout.fillWidth: true; from: 32; to: 2048; stepSize: 32; value: Number(page.cfg.tile_size || 256); onValueModified: configController.setIntValue("tile_size", value) }
                            }
                            ConfigRow {
                                label: "Tile stride"
                                FormSpinBox { Layout.fillWidth: true; from: 16; to: 2048; stepSize: 16; value: Number(page.cfg.tile_stride || 192); onValueModified: configController.setIntValue("tile_stride", value) }
                            }
                            ConfigRow {
                                label: "Tile output size"
                                description: "Valid decoded region; normally equal to tile size"
                                alignEditorLeft: true
                                FormSpinBox { Layout.fillWidth: true; from: 1; to: 2048; stepSize: 1; value: Number(page.cfg.tile_output_size || page.cfg.tile_size || 256); onValueModified: configController.setIntValue("tile_output_size", value) }
                            }
                            ConfigRow {
                                label: "Border padding"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: ["constant", "reflect", "edge", "symmetric"]
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.tile_padding_mode))
                                    onActivated: configController.setStringValue("tile_padding_mode", currentText)
                                }
                            }
                            ConfigSubsection { title: "Augmentation" }
                            ConfigRow {
                                label: "Offline augmentation"
                                FormSwitch { checked: Boolean(page.cfg.use_augmentation); onClicked: configController.setBoolValue("use_augmentation", checked) }
                            }
                            ConfigRow {
                                label: "Variants"
                                description: "Comma-separated variant names"
                                alignEditorLeft: true
                                FormTextField {
                                    Layout.fillWidth: true
                                    horizontalAlignment: Text.AlignLeft
                                    text: (page.cfg.offline_augmentation_variants || []).join(", ")
                                    onEditingFinished: configController.setStringListValue("offline_augmentation_variants", text)
                                }
                            }
                        }

                        ConfigSection {
                            Layout.fillWidth: true
                            title: "Training"
                            ConfigSubsection { title: "Model settings" }
                            ConfigRow {
                                label: "Architecture"
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: page.modelOptions
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.model))
                                    onActivated: configController.setStringValue("model", currentText)
                                }
                            }
                            Repeater {
                                model: configController.currentModelFields
                                delegate: DynamicConfigField {
                                    required property var modelData
                                    field: modelData
                                    config: page.cfg
                                    Layout.fillWidth: true
                                }
                            }
                            ConfigSubsection { title: "Training settings" }
                            ConfigRow {
                                label: "Training dataset"
                                FormComboBox { Layout.fillWidth: true; model: page.datasetOptions; currentIndex: Math.max(0, model.indexOf(page.cfg.train_dataset)); onActivated: configController.setStringValue("train_dataset", currentText) }
                            }
                            ConfigRow { label: "Epochs"; FormSpinBox { Layout.fillWidth: true; from: 1; to: 10000; value: Number(page.cfg.epochs || 1); onValueModified: configController.setIntValue("epochs", value) } }
                            ConfigRow { label: "Batch size"; FormSpinBox { Layout.fillWidth: true; from: 1; to: 1024; value: Number(page.cfg.train_batch_size || 1); onValueModified: configController.setIntValue("train_batch_size", value) } }
                            ConfigRow { label: "Batches per epoch (0 = all)"; FormSpinBox { Layout.fillWidth: true; from: 0; to: 1000000; value: Number(page.cfg.train_steps_per_epoch ?? 0); onValueModified: configController.setIntValue("train_steps_per_epoch", value) } }
                            ConfigRow { label: "Training seed"; FormSpinBox { Layout.fillWidth: true; from: 0; to: 2147483647; value: Number(page.cfg.training_seed ?? 42); onValueModified: configController.setIntValue("training_seed", value) } }
                            ConfigRow {
                                label: "Learning rate"
                                FormTextField {
                                    Layout.fillWidth: true
                                    text: String(page.cfg.learning_rate ?? 0.0001)
                                    validator: DoubleValidator { bottom: 0.0; notation: DoubleValidator.ScientificNotation }
                                    onEditingFinished: configController.setFloatValue("learning_rate", Number(text))
                                }
                            }
                        }

                        ConfigSection {
                            Layout.fillWidth: true
                            title: "Evaluation"
                            ConfigSubsection { title: "Dataset and inference" }
                            ConfigRow {
                                label: "Evaluation dataset"
                                FormComboBox { Layout.fillWidth: true; model: page.datasetOptions; currentIndex: Math.max(0, model.indexOf(page.cfg.eval_dataset)); onActivated: configController.setStringValue("eval_dataset", currentText) }
                            }
                            ConfigRow { label: "Evaluation batch size"; FormSpinBox { Layout.fillWidth: true; from: 1; to: 1024; value: Number(page.cfg.eval_batch_size || 1); onValueModified: configController.setIntValue("eval_batch_size", value) } }

                            ConfigSubsection { title: "Parameter tuning" }
                            ConfigRow {
                                label: "Strategy"
                                description: "Runs during eval; test and prediction reuse the selected value"
                                alignEditorLeft: true
                                Text {
                                    Layout.fillWidth: true
                                    text: page.classicalPostprocessing && page.cfg.threshold_method === "otsu"
                                        ? "Otsu per image (no threshold search)" : "Adaptive threshold search"
                                    color: Theme.textSecondary
                                    font.pixelSize: 11
                                    horizontalAlignment: Text.AlignLeft
                                }
                            }
                            ConfigRow {
                                label: "Selection metric"
                                alignEditorLeft: true
                                Text {
                                    Layout.fillWidth: true
                                    text: page.classicalPostprocessing && page.cfg.threshold_method === "otsu"
                                        ? "Automatic histogram threshold" : "Dice"
                                    color: Theme.textSecondary
                                    font.pixelSize: 11
                                    horizontalAlignment: Text.AlignLeft
                                }
                            }

                            ConfigSubsection { title: "Output processing" }
                            ConfigRow {
                                label: "Decoder"
                                description: "Automatically selected for the model architecture"
                                alignEditorLeft: true
                                Text {
                                    Layout.fillWidth: true
                                    text: page.decoderName
                                    color: Theme.cyan
                                    font.pixelSize: 11
                                    horizontalAlignment: Text.AlignLeft
                                }
                            }
                            ConfigRow {
                                label: "Instance extraction"
                                description: "Shared by eval, test and prediction"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: page.postprocessingOptions
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.postprocessing))
                                    onActivated: configController.setStringValue("postprocessing", currentText)
                                }
                            }
                            ConfigRow {
                                label: "Minimum instance size"
                                alignEditorLeft: true
                                FormSpinBox {
                                    Layout.fillWidth: true
                                    from: 0
                                    to: 100000
                                    value: Number(page.cfg.instance_min_size ?? 8)
                                    onValueModified: configController.setIntValue("instance_min_size", value)
                                }
                            }
                            ConfigSubsection { title: "Prediction map processing" }
                            ConfigRow {
                                label: "Map filter"
                                description: "Processes decoded predictions before thresholding or instance reconstruction"
                                alignEditorLeft: true
                                FormComboBox {
                                    objectName: "postprocessingFilterSelector"
                                    Layout.fillWidth: true
                                    model: configController.availablePostprocessingFilters
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.postprocessing_filter ?? "none"))
                                    onActivated: configController.setStringValue("postprocessing_filter", currentText)
                                }
                            }
                            Repeater {
                                model: configController.currentPostprocessingFields
                                delegate: DynamicConfigField {
                                    required property var modelData
                                    field: modelData
                                    config: page.cfg
                                    Layout.fillWidth: true
                                }
                            }
                            ConfigSubsection { visible: page.classicalPostprocessing; title: "Classical mask cleanup" }
                            ConfigRow {
                                visible: page.classicalPostprocessing
                                label: "Threshold method"
                                description: "Fixed uses the eval-selected value; Otsu computes a threshold per image"
                                alignEditorLeft: true
                                FormComboBox {
                                    objectName: "classicalThresholdSelector"
                                    Layout.fillWidth: true
                                    model: ["fixed", "otsu"]
                                    currentIndex: Math.max(0, model.indexOf(page.cfg.threshold_method ?? "fixed"))
                                    onActivated: configController.setStringValue("threshold_method", currentText)
                                }
                            }
                            ConfigRow {
                                visible: page.classicalPostprocessing
                                label: "Opening kernel size"
                                description: "0 disables; otherwise an odd width in pixels"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: page.morphologyKernelOptions
                                    currentIndex: Math.max(0, model.indexOf(String(page.cfg.morphology_opening_size ?? 0)))
                                    onActivated: configController.setIntValue("morphology_opening_size", Number(currentText))
                                }
                            }
                            ConfigRow {
                                visible: page.classicalPostprocessing
                                label: "Closing kernel size"
                                description: "Applied after opening; 0 disables, otherwise odd"
                                alignEditorLeft: true
                                FormComboBox {
                                    Layout.fillWidth: true
                                    model: page.morphologyKernelOptions
                                    currentIndex: Math.max(0, model.indexOf(String(page.cfg.morphology_closing_size ?? 0)))
                                    onActivated: configController.setIntValue("morphology_closing_size", Number(currentText))
                                }
                            }
                            ConfigRow {
                                visible: page.classicalPostprocessing
                                label: "Fill enclosed holes"
                                description: "Applied after opening and closing"
                                alignEditorLeft: true
                                FormSwitch {
                                    checked: Boolean(page.cfg.fill_holes)
                                    onClicked: configController.setBoolValue("fill_holes", checked)
                                }
                            }
                            ConfigRow {
                                visible: page.cfg.postprocessing === "watershed"
                                    && page.cfg.model === "distancemap_unet"
                                label: "Marker threshold"
                                description: "Watershed markers from the learned distance map"
                                alignEditorLeft: true
                                FormTextField {
                                    Layout.fillWidth: true
                                    text: String(page.cfg.instance_marker_threshold ?? 0.35)
                                    validator: DoubleValidator { bottom: 0.0; top: 1.0 }
                                    onEditingFinished: configController.setFloatValue("instance_marker_threshold", Number(text))
                                }
                            }
                            ConfigRow {
                                visible: page.cfg.postprocessing === "watershed"
                                    && page.cfg.model !== "distancemap_unet"
                                label: "Distance ratio"
                                description: "Watershed markers without a learned distance map"
                                alignEditorLeft: true
                                FormTextField {
                                    Layout.fillWidth: true
                                    text: String(page.cfg.watershed_distance_threshold_ratio ?? 0.4)
                                    validator: DoubleValidator { bottom: 0.000001; top: 1.0 }
                                    onEditingFinished: configController.setFloatValue("watershed_distance_threshold_ratio", Number(text))
                                }
                            }

                            ConfigSubsection { title: "Metrics and visualizations" }
                            ConfigRow {
                                label: "Metrics"
                                alignEditorLeft: true
                                Text {
                                    Layout.fillWidth: true
                                    text: "Dice, IoU, AJI, PQ, SQ, DQ, TP, FP, FN"
                                    color: Theme.textSecondary
                                    font.pixelSize: 11
                                    horizontalAlignment: Text.AlignLeft
                                    wrapMode: Text.WordWrap
                                }
                            }
                            ConfigRow { label: "Save visualizations"; FormSwitch { checked: Boolean(page.cfg.save_eval_visuals); onClicked: configController.setBoolValue("save_eval_visuals", checked) } }
                            ConfigRow { label: "Visualization limit"; FormSpinBox { Layout.fillWidth: true; from: 0; to: 1000; value: Number(page.cfg.eval_visuals_limit || 0); onValueModified: configController.setIntValue("eval_visuals_limit", value) } }
                        }

                        ConfigSection {
                            Layout.fillWidth: true
                            title: "Monitoring and outputs"
                            ConfigSubsection { title: "Resource monitoring" }
                            ConfigRow { label: "Resource sample interval"; FormSpinBox { Layout.fillWidth: true; from: 1; to: 10000; value: Number(page.cfg.resource_sample_interval || 1); onValueModified: configController.setIntValue("resource_sample_interval", value) } }
                            ConfigSubsection { title: "Plots" }
                            ConfigRow {
                                label: "Selected epochs"
                                FormTextField { Layout.fillWidth: true; text: (page.cfg.plot_selected_epochs || []).join(", "); onEditingFinished: configController.setIntListValue("plot_selected_epochs", text) }
                            }
                            ConfigRow { label: "Max epochs per image"; FormSpinBox { Layout.fillWidth: true; from: 1; to: 100; value: Number(page.cfg.plot_max_epochs_per_image || 1); onValueModified: configController.setIntValue("plot_max_epochs_per_image", value) } }
                        }
                        Item { Layout.preferredHeight: 8 }
                    }
                }
            }
        }

        Rectangle {
            objectName: "trainEvalControlPanel"
            Layout.preferredWidth: 430
            Layout.fillHeight: true
            clip: true
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ScrollView {
                id: trainEvalControlScroll
                objectName: "trainEvalControlScroll"
                anchors.fill: parent
                anchors.margins: 16
                clip: true
                contentWidth: availableWidth
                ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                ColumnLayout {
                    width: trainEvalControlScroll.availableWidth
                    spacing: 12
                RowLayout {
                    Layout.fillWidth: true
                    ColumnLayout {
                        Layout.fillWidth: true
                        Text { text: "Pipeline control"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                        Text { text: "Stages for the selected configuration"; color: Theme.textSecondary; font.pixelSize: 10 }
                    }
                }

                        PipelineBlock { Layout.fillWidth: true; title: "Preprocessing"; subtitle: "Dataset splitting, tiling and augmentation"; modeKey: "preprocess"; accentColor: Theme.cyan }
                        Text { Layout.alignment: Qt.AlignHCenter; text: "↓"; color: Theme.textSecondary; font.pixelSize: 18 }
                        PipelineBlock { Layout.fillWidth: true; title: "Training"; subtitle: "Model optimization and checkpoint creation"; modeKey: "train"; accentColor: Theme.accentBright }
                        Text { Layout.alignment: Qt.AlignHCenter; text: "↓"; color: Theme.textSecondary; font.pixelSize: 18 }
                        PipelineBlock {
                            Layout.fillWidth: true
                            title: "Evaluation"
                            subtitle: "Inference, decoding, parameter tuning, output processing and metrics"
                            modeKey: "eval"
                            accentColor: Theme.green
                        }

                        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }
                        RowLayout {
                            Layout.fillWidth: true
                            Text { text: "Enabled configurations"; color: Theme.textSecondary; font.pixelSize: 11 }
                            Item { Layout.fillWidth: true }
                            Text { text: configController.enabledCount + " / " + configController.count; color: Theme.textPrimary; font.bold: true }
                        }
                        Flow {
                            Layout.fillWidth: true
                            spacing: 6
                            Repeater {
                                model: configController.tabs
                                delegate: StatusBadge {
                                    required property var modelData
                                    readonly property string executionState: queueController.configurationStates[modelData.id] || "pending"
                                    objectName: "trainEvalConfigurationBadge_" + modelData.id
                                    text: modelData.name
                                    busy: executionState === "running"
                                    tone: executionState === "completed" ? "success"
                                        : executionState === "failed" ? "error"
                                        : executionState === "running" ? "active"
                                        : executionState === "stopped" ? "warning" : "neutral"
                                    ToolTip.visible: badgeMouse.containsMouse
                                    ToolTip.text: !modelData.enabled ? "Disabled"
                                        : executionState === "completed" ? "Completed"
                                        : executionState === "failed" ? "Failed"
                                        : executionState === "running" ? "Running"
                                        : executionState === "stopped" ? "Stopped" : "Waiting"
                                    MouseArea {
                                        id: badgeMouse
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        acceptedButtons: Qt.NoButton
                                    }
                                }
                            }
                        }

                        Text {
                            visible: configController.message.length > 0
                            Layout.fillWidth: true
                            text: configController.message
                            color: Theme.amber
                            font.pixelSize: 10
                            wrapMode: Text.WordWrap
                        }
                RowLayout {
                    objectName: "trainEvalExecutionActions"
                    Layout.fillWidth: true
                    Button {
                        text: "Stop"
                        visible: queueController.running
                        onClicked: queueController.stopQueue()
                    }
                    Item { Layout.fillWidth: true }
                    Button {
                        objectName: "trainEvalExecuteButton"
                        text: queueController.running ? "Running..." : "Execute"
                        enabled: !queueController.running && !testController.running
                            && !predictionController.running && !compareController.running
                            && configController.enabledCount > 0
                        onClicked: queueController.startQueue()
                    }
                }
                ExecutionProgress { Layout.fillWidth: true }
                LogPanel {
                    objectName: "trainEvalLogPanel"
                    Layout.fillWidth: true
                    Layout.preferredHeight: 200
                    Layout.minimumHeight: 150
                    Layout.maximumHeight: 240
                    title: "Execution output"
                }
                Item { Layout.preferredHeight: 1 }
                }
            }
        }
    }
}
