import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

ScrollView {
    contentWidth: availableWidth
    clip: true

    ColumnLayout {
        width: Math.min(parent.width - 80, 900)
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 18

        Item { Layout.preferredHeight: 10 }

        Image {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: Math.min(320, parent.width * 0.45)
            Layout.preferredHeight: Math.min(320, parent.width * 0.45)
            source: "../../assets/logo.png"
            fillMode: Image.PreserveAspectFit
            mipmap: true
            smooth: true
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: guiController.applicationName
            color: Theme.textPrimary
            font.pixelSize: 28
            font.bold: true
        }

        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignJustify
            wrapMode: Text.WordWrap
            text: "NucleoBench is a modular experiment management and benchmarking application for histopathological nuclei segmentation models. "
                + "It was created to support the systematic engineering analysis of deep-learning-based image processing workflows. "
                + "The application provides one consistent environment for preprocessing, training, evaluation, testing, and result inspection. "
                + "Its modular architecture separates datasets, models, postprocessing algorithms, metrics, orchestration, and presentation. "
                + "This separation makes individual pipeline components easier to replace, extend, and validate. "
                + "Public nuclei segmentation datasets are accessed through a shared dataset interface. "
                + "Dataset preparation supports official partitions and deterministic generated train, evaluation, and test splits. "
                + "Large source images can be divided into overlapping tiles for efficient processing. "
                + "Offline augmentation can generate configurable geometric variants for the training split. "
                + "Training configurations define the selected dataset, model architecture, epoch count, batch size, and optimizer learning rate. "
                + "Models can expose semantic predictions as well as auxiliary outputs required for instance-aware segmentation. "
                + "Every training run records loss values and sampled CPU, RAM, and GPU resource usage. "
                + "Evaluation performs inference, postprocessing, metric calculation, and optional visual sample generation. "
                + "Semantic quality is measured with overlap-based metrics such as Dice and intersection over union. "
                + "Instance-level performance can be analysed with AJI, PQ, SQ, DQ, and detection counts. "
                + "Prediction thresholds are selected automatically on the evaluation split instead of the final test data. "
                + "The untouched test split can then provide an unbiased final measurement with the selected threshold. "
                + "Visual samples help reveal false positives, false negatives, and segmentation boundary errors. "
                + "Generated plots summarize training behaviour, segmentation quality, detection counts, and hardware utilisation. "
                + "Each run saves its configuration, checkpoint, metrics, plots, visualisations, manifests, and summary in a dedicated directory. "
                + "Completed runs can be compared through structured reports that highlight metric and configuration differences. "
                + "Up to " + configController.maximumCount
                + " configurations can be prepared and executed sequentially through the experiment queue. "
                + "The desktop interface and command-line tools use the same underlying pipeline services for consistent behaviour. "
                + "The Python environment combines PyTorch with scientific computing, image processing, plotting, and Qt interface libraries. "
                + "GPU acceleration uses a CUDA-enabled PyTorch build and a compatible NVIDIA driver, while CPU execution remains available."
            color: Theme.textSecondary
            font.pixelSize: 13
            lineHeight: 1.25
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 132
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            GridLayout {
                anchors.fill: parent
                anchors.margins: 20
                columns: 2
                columnSpacing: 40
                rowSpacing: 12
                Text { text: "Author"; color: Theme.textSecondary }
                Text { text: guiController.applicationAuthor; color: Theme.textPrimary; font.bold: true }
                Text { text: "Version"; color: Theme.textSecondary }
                Text { text: guiController.applicationVersion; color: Theme.accentBright; font.bold: true }
                Text { text: "Build date"; color: Theme.textSecondary }
                Text { text: guiController.applicationBuildDate; color: Theme.textPrimary }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: dependencyLayout.implicitHeight + 40
            radius: Theme.radiusLarge
            color: Theme.surface
            border.color: Theme.border

            ColumnLayout {
                id: dependencyLayout
                anchors.fill: parent
                anchors.margins: 20
                spacing: 10
                Text { text: "Runtime dependencies"; color: Theme.textPrimary; font.pixelSize: 15; font.bold: true }
                Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }
                Text { text: "Python"; color: Theme.textSecondary }
                Text { text: "Python 3.10 or newer"; color: Theme.textPrimary }
                Text { text: "Python packages"; color: Theme.textSecondary }
                Text {
                    Layout.fillWidth: true
                    text: "PyTorch, NumPy, Pillow, OpenCV, SciPy, Matplotlib, and PySide6"
                    color: Theme.textPrimary
                    wrapMode: Text.WordWrap
                }
                Text { text: "CUDA acceleration"; color: Theme.textSecondary }
                Text {
                    Layout.fillWidth: true
                    text: "Optional; requires a CUDA-enabled PyTorch build and a compatible NVIDIA driver"
                    color: Theme.textPrimary
                    wrapMode: Text.WordWrap
                }
            }
        }

        Item { Layout.preferredHeight: 24 }
    }
}
