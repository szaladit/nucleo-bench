import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

ScrollView {
    id: root
    contentWidth: availableWidth
    clip: true
    property int selectedIndex: -1
    property var selectedDataset: selectedIndex >= 0 ? datasets[selectedIndex] : null
    property int selectedModuleIndex: -1
    property var selectedModule: selectedModuleIndex >= 0
        ? externalModules[selectedModuleIndex] : null
    property var datasets: [
        {
            name: "CoNSeP",
            type: "Instance segmentation",
            color: Theme.cyan,
            description: "CoNSeP is a histopathology dataset created for analysing and segmenting nuclei in complex tissue scenes. It provides image-level material together with nucleus-level annotations stored in MAT files. The NucleoBench parser reads the native Train and Test directories and uses the inst_map field as the integer instance target. A binary semantic mask is derived from the same map, so one source annotation supports both semantic and instance-segmentation experiments. Stable sample identifiers are retained for manifests, caching, and reproducible split assignment.",
            sourceLayout: "datasets/raw_datasets/ConSep/Train and ConSep/Test",
            splitPolicy: "With the official strategy, the native Test directory remains test-only while the native training data is divided deterministically into train and evaluation roles.",
            links: [{ label: "Download CoNSeP from Kaggle", url: "https://www.kaggle.com/datasets/karthikperupogu/consep" }]
        },
        {
            name: "MoNuSeg",
            type: "Instance segmentation",
            color: Theme.green,
            description: "MoNuSeg provides H&E-stained tissue images with individual nuclei outlined as XML polygons. During loading, each polygon is rasterized with a unique positive integer, producing an instance mask that preserves separate touching nuclei. The semantic foreground mask is derived by treating every positive instance identifier as nucleus tissue. Images and annotations are paired by filename, and their stable sample identifiers are used by the dataset manifests. This representation makes MoNuSeg suitable for evaluating both pixel overlap and instance-detection quality.",
            sourceLayout: "datasets/raw_datasets/MoNuSeg/",
            splitPolicy: "This project does not use native role directories for MoNuSeg, so both split strategies create deterministic, group-aware 70/15/15 train, evaluation, and test roles.",
            links: [{ label: "Download MoNuSeg 2018 from Kaggle", url: "https://www.kaggle.com/datasets/tuanledinh/monuseg2018" }]
        },
        {
            name: "MoNuSAC",
            type: "Instance segmentation",
            color: Theme.accentBright,
            description: "MoNuSAC contains multi-organ H&E images with nucleus boundaries represented by XML regions. The parser searches its directory tree recursively and pairs TIFF images with annotations that share the same filename stem. Polygon regions are converted into integer instance masks, and binary semantic masks are generated from their foreground pixels. Case-directory identifiers are retained as group IDs so related images from the same case cannot leak between roles. This grouping is especially important when the dataset is repartitioned for controlled comparisons.",
            sourceLayout: "datasets/raw_datasets/MoNuSAC/",
            splitPolicy: "The generated group-aware split keeps every case within exactly one of the train, evaluation, or test roles.",
            links: [
                { label: "Download MoNuSAC training data", url: "https://drive.google.com/file/d/1lxMZaAPSpEHLSxGA9KKMt_r-4S8dwLhq/view" },
                { label: "Download MoNuSAC test data", url: "https://drive.google.com/file/d/1G54vsOdxWY1hG7dzmkeK3r0xz9s-heyQ/view" }
            ]
        },
        {
            name: "CPM17",
            type: "Instance segmentation",
            color: Theme.amber,
            description: "CPM17 is a nucleus-segmentation dataset organised into native train and test directories. Its MAT annotations contain an inst_map field in which every positive identifier represents one nucleus. NucleoBench preserves this map for instance-level training and derives a binary foreground mask for semantic segmentation. Image and annotation stems are matched deterministically, while source-file metadata is retained in the dataset manifest. The native test set can therefore remain isolated from threshold selection and model development.",
            sourceLayout: "datasets/raw_datasets/cpm17/train and cpm17/test",
            splitPolicy: "With the official strategy, the native test directory remains untouched and only the native training samples are divided into train and evaluation roles.",
            links: [{ label: "Download CPM17 source package from Kaggle", url: "https://www.kaggle.com/datasets/ayush02102001/tnbc-seg" }]
        },
        {
            name: "PanNuke",
            type: "Instance segmentation + classes",
            color: Theme.red,
            description: "PanNuke is distributed as three official folds containing image, mask, and tissue-type NPY arrays. Every image is 256 by 256 pixels, and the first five mask channels store class-specific nucleus instances while the sixth channel is background. The parser merges the class channels into one globally unique instance-ID map without losing the corresponding nucleus-type information. It also derives a semantic nucleus mask and uses the tissue label as stratification metadata. Consequently, PanNuke supports semantic segmentation, instance separation, and class-aware extensions from one annotation source.",
            sourceLayout: "PanNuke/Training/fold1, Validation/fold2, and Testing/fold3",
            splitPolicy: "The official strategy maps fold1, fold2, and fold3 to train, evaluation, and test. Generated mode combines the folds before creating a deterministic 70/15/15 split.",
            links: [
                { label: "Download PanNuke fold 1", url: "https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_1.zip" },
                { label: "Download PanNuke fold 2", url: "https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_2.zip" },
                { label: "Download PanNuke fold 3", url: "https://warwick.ac.uk/fac/cross_fac/tia/data/pannuke/fold_3.zip" }
            ]
        },
        {
            name: "Lizard",
            type: "Instance segmentation",
            color: Theme.cyan,
            description: "Lizard contains histology image patches and MAT annotation files for large-scale nucleus analysis. The current parser searches lizard_images1 and lizard_images2, then pairs PNG files with matching labels under lizard_labels/Labels. Its inst_map field is loaded as the integer instance target, and a semantic foreground mask is derived from positive identifiers. Natural filename ordering keeps numbered image patches in a stable sequence. Although the source dataset contains richer annotation information, the current NucleoBench integration uses its instance map for semantic and instance-segmentation tasks.",
            sourceLayout: "datasets/raw_datasets/Lizard/",
            splitPolicy: "Samples are assigned deterministically to train, evaluation, and test roles while preserving the grouping information exposed by the parser.",
            links: [{ label: "Download Lizard from Kaggle", url: "https://www.kaggle.com/datasets/aadimator/lizard-dataset" }]
        },
        {
            name: "NuInsSeg",
            type: "Instance segmentation",
            color: Theme.green,
            description: "NuInsSeg is arranged into tissue-specific directories containing tissue images and integer label masks. Files are paired by their filename stem, and each positive mask value identifies one individual nucleus. This directly supplies an instance target while also allowing a semantic foreground mask to be generated. Tissue directory names are preserved as metadata and can guide stratified split generation. The design helps maintain a more representative tissue distribution across experimental roles.",
            sourceLayout: "datasets/raw_datasets/NuInsSeg/",
            splitPolicy: "Tissue names are used as strata during generated splitting to improve the tissue-distribution balance across train, evaluation, and test roles.",
            links: [{ label: "Download NuInsSeg from Kaggle", url: "https://www.kaggle.com/datasets/ipateam/nuinsseg" }]
        },
        {
            name: "All datasets",
            type: "Dynamically combined dataset",
            color: Theme.accentBright,
            description: "All datasets is a combined runtime view rather than a separately downloadable dataset. It is assembled dynamically from the matching role of every supported source dataset through their shared interface. Each underlying parser still provides its own image, semantic mask, instance mask, identifiers, and metadata. The combined wrapper resolves global indices back to the correct source dataset and local sample. This avoids maintaining a duplicated materialised dataset and ensures that changes in split policy are reflected consistently.",
            sourceLayout: "No dedicated raw directory is read; legacy AllDatasets folders are ignored.",
            splitPolicy: "Each source dataset is split according to the selected strategy before its matching train, evaluation, or test role is added to the combined view.",
            links: []
        }
    ]
    property var externalModules: [
        {
            name: "U-Net",
            type: "Official U-Net segmentation source",
            framework: "Fiji plugin with Caffe U-Net backend",
            color: Theme.cyan,
            description: "The Freiburg U-Net Segmentation repository provides the Fiji plugin associated with the original U-Net tooling and connects to the Caffe-based segmentation backend. It is used as an upstream architectural and historical reference; the NucleoBench U-Net remains a controlled PyTorch adaptation rather than a native execution of this software stack.",
            thesisRole: "Reference the original architecture and documented processing choices while explicitly recording framework adaptations.",
            sourceLayout: "external/model_repositories/Unet-Segmentation",
            links: [{ label: "Open official U-Net repository", url: "https://github.com/lmb-freiburg/Unet-Segmentation" }]
        },
        {
            name: "StarDist",
            type: "Star-convex instance segmentation",
            framework: "TensorFlow / Keras upstream implementation",
            color: Theme.amber,
            description: "StarDist predicts object probability together with radial distances to nucleus boundaries, reconstructs star-convex polygon candidates, and resolves overlaps with non-maximum suppression. The repository is the primary source for its target representation, losses, decoder, official configurations, and pretrained-model conventions.",
            thesisRole: "Guide the native PyTorch implementation while preserving radial targets, probability output, polygon decoding, and NMS as model-native dependencies.",
            sourceLayout: "external/model_repositories/stardist",
            links: [{ label: "Open official StarDist repository", url: "https://github.com/stardist/stardist" }]
        },
        {
            name: "HoVer-Net",
            type: "Instance segmentation and classification",
            framework: "PyTorch upstream implementation",
            color: Theme.green,
            description: "HoVer-Net uses separate branches for nuclear foreground, horizontal and vertical distance maps, and nucleus type prediction. Its official PyTorch repository includes training, tile and whole-slide inference, postprocessing, metrics, configurations, and checkpoints for several histopathology datasets.",
            thesisRole: "Provide the reference architecture, HV targets, branch-specific losses, instance reconstruction, and optional classification behavior.",
            sourceLayout: "external/model_repositories/hover_net",
            links: [{ label: "Open official HoVer-Net repository", url: "https://github.com/vqdang/hover_net" }]
        },
        {
            name: "Cellpose",
            type: "Generalist cell and nucleus segmentation",
            framework: "PyTorch upstream implementation",
            color: Theme.red,
            description: "Cellpose is an actively evolving generalist segmentation project with model-specific flow representations and instance reconstruction. The current upstream repository also contains newer Cellpose-SAM-era functionality, so the thesis integration must pin and document the exact release that represents the selected Cellpose baseline.",
            thesisRole: "Extract the selected release's flow targets, loss, reconstruction algorithm, normalization, and inference configuration without silently mixing model generations.",
            sourceLayout: "external/model_repositories/cellpose",
            links: [{ label: "Open official Cellpose repository", url: "https://github.com/MouseLand/cellpose" }]
        },
        {
            name: "CellViT",
            type: "Transformer-based nuclei segmentation",
            framework: "PyTorch upstream implementation",
            color: Theme.accentBright,
            description: "CellViT combines a ViT or SAM-style encoder with branch-specific decoders for binary nuclei segmentation, horizontal/vertical maps, nucleus types, and tissue information. The checkout is used as the reference for the original CellViT integration even though the upstream project now points users toward newer successor implementations.",
            thesisRole: "Guide the native NucleoBench model, multi-branch targets and losses, instance postprocessing, reference-aligned preset, and resource-aware configuration.",
            sourceLayout: "external/model_repositories/CellViT",
            links: [{ label: "Open official CellViT repository", url: "https://github.com/TIO-IKIM/CellViT" }]
        }
    ]

    ColumnLayout {
        width: Math.max(0, parent.width - 56)
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 16

        Item { Layout.preferredHeight: 10 }
        Text {
            text: "Dataset catalog"
            color: Theme.textPrimary
            font.pixelSize: 18
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            text: "Configured raw datasets and their segmentation capabilities. Select a dataset to inspect its parser and split behaviour."
            color: Theme.textSecondary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }

        GridLayout {
            Layout.fillWidth: true
            columns: width >= 900 ? 3 : (width >= 580 ? 2 : 1)
            columnSpacing: 14
            rowSpacing: 14

            Repeater {
                model: root.datasets
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    property bool selected: root.selectedIndex === index
                    Layout.fillWidth: true
                    Layout.preferredHeight: 130
                    radius: Theme.radiusLarge
                    color: selected ? Theme.surfaceRaised : Theme.surface
                    border.color: selected ? modelData.color : Theme.border
                    border.width: selected ? 2 : 1

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 18
                        Rectangle { width: 12; height: 12; radius: 6; color: modelData.color }
                        Text { text: modelData.name; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                        Text { text: modelData.type; color: Theme.textSecondary; font.pixelSize: 11 }
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.selectedIndex = root.selectedIndex === index ? -1 : index
                            root.selectedModuleIndex = -1
                        }
                    }
                }
            }
        }

        Rectangle {
            visible: root.selectedDataset !== null
            Layout.fillWidth: true
            Layout.preferredHeight: detailLayout.implicitHeight + 36
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: root.selectedDataset ? root.selectedDataset.color : Theme.border

            ColumnLayout {
                id: detailLayout
                anchors.fill: parent
                anchors.margins: 18
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true
                    Rectangle {
                        width: 12
                        height: 12
                        radius: 6
                        color: root.selectedDataset ? root.selectedDataset.color : Theme.textSecondary
                    }
                    Text {
                        text: root.selectedDataset ? root.selectedDataset.name : ""
                        color: Theme.textPrimary
                        font.pixelSize: 18
                        font.bold: true
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: root.selectedDataset ? root.selectedDataset.type : ""
                        color: Theme.textSecondary
                        font.pixelSize: 11
                    }
                }

                Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedDataset ? root.selectedDataset.description : ""
                    color: Theme.textPrimary
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                }
                Text { text: "Source layout"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedDataset ? root.selectedDataset.sourceLayout : ""
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text { text: "Split behaviour"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedDataset ? root.selectedDataset.splitPolicy : ""
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text { text: "Dataset access"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Flow {
                    Layout.fillWidth: true
                    spacing: 14
                    visible: root.selectedDataset && root.selectedDataset.links.length > 0
                    Repeater {
                        model: root.selectedDataset ? root.selectedDataset.links : []
                        delegate: Text {
                            required property var modelData
                            text: "<a style=\"color:#22D3EE; text-decoration:underline;\" href=\""
                                + modelData.url + "\">" + modelData.label + "</a>"
                            textFormat: Text.RichText
                            color: "#22D3EE"
                            linkColor: "#22D3EE"
                            font.pixelSize: 11
                            onLinkActivated: function(link) { Qt.openUrlExternally(link) }
                        }
                    }
                }
                Text {
                    visible: root.selectedDataset && root.selectedDataset.links.length === 0
                    text: "This combined view has no separate download. Use the access links on the individual source-dataset cards."
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
            }
        }

        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }

        Text {
            text: "External model sources"
            color: Theme.textPrimary
            font.pixelSize: 18
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            text: "Locally cloned upstream repositories used to study model architecture, official configuration, targets, losses and decoding. Select a module to inspect its role and source."
            color: Theme.textSecondary
            font.pixelSize: 12
            wrapMode: Text.WordWrap
        }

        GridLayout {
            Layout.fillWidth: true
            columns: width >= 900 ? 3 : (width >= 580 ? 2 : 1)
            columnSpacing: 14
            rowSpacing: 14

            Repeater {
                model: root.externalModules
                delegate: Rectangle {
                    required property var modelData
                    required property int index
                    property bool selected: root.selectedModuleIndex === index
                    Layout.fillWidth: true
                    Layout.preferredHeight: 140
                    radius: Theme.radiusLarge
                    color: selected ? Theme.surfaceRaised : Theme.surface
                    border.color: selected ? modelData.color : Theme.border
                    border.width: selected ? 2 : 1

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 18
                        Rectangle { width: 12; height: 12; radius: 6; color: modelData.color }
                        Text { text: modelData.name; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
                        Text { text: modelData.type; color: Theme.textSecondary; font.pixelSize: 11 }
                        Text { text: modelData.framework; color: modelData.color; font.pixelSize: 10 }
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.selectedModuleIndex = root.selectedModuleIndex === index ? -1 : index
                            root.selectedIndex = -1
                        }
                    }
                }
            }
        }

        Rectangle {
            visible: root.selectedModule !== null
            Layout.fillWidth: true
            Layout.preferredHeight: moduleDetailLayout.implicitHeight + 36
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: root.selectedModule ? root.selectedModule.color : Theme.border

            ColumnLayout {
                id: moduleDetailLayout
                anchors.fill: parent
                anchors.margins: 18
                spacing: 10

                RowLayout {
                    Layout.fillWidth: true
                    Rectangle {
                        width: 12
                        height: 12
                        radius: 6
                        color: root.selectedModule ? root.selectedModule.color : Theme.textSecondary
                    }
                    Text {
                        text: root.selectedModule ? root.selectedModule.name : ""
                        color: Theme.textPrimary
                        font.pixelSize: 18
                        font.bold: true
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: root.selectedModule ? root.selectedModule.framework : ""
                        color: Theme.textSecondary
                        font.pixelSize: 11
                    }
                }

                Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedModule ? root.selectedModule.description : ""
                    color: Theme.textPrimary
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                }
                Text { text: "Role in NucleoBench"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedModule ? root.selectedModule.thesisRole : ""
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text { text: "Local reference checkout"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Text {
                    Layout.fillWidth: true
                    text: root.selectedModule ? root.selectedModule.sourceLayout : ""
                    color: Theme.textSecondary
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text { text: "Upstream source"; color: Theme.accentBright; font.pixelSize: 11; font.bold: true }
                Flow {
                    Layout.fillWidth: true
                    spacing: 14
                    Repeater {
                        model: root.selectedModule ? root.selectedModule.links : []
                        delegate: Text {
                            required property var modelData
                            text: "<a style=\"color:#22D3EE; text-decoration:underline;\" href=\""
                                + modelData.url + "\">" + modelData.label + "</a>"
                            textFormat: Text.RichText
                            color: "#22D3EE"
                            linkColor: "#22D3EE"
                            font.pixelSize: 11
                            onLinkActivated: function(link) { Qt.openUrlExternally(link) }
                        }
                    }
                }
            }
        }

        Item { Layout.preferredHeight: 24 }
    }
}
