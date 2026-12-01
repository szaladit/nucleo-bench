import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property int currentIndex: 0
    signal pageSelected(int index)
    color: Theme.sidebar
    border.color: Theme.border

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 8

        RowLayout {
            Layout.fillWidth: true
            Layout.preferredHeight: 58
            spacing: 12
            Rectangle {
                Layout.preferredWidth: 38
                Layout.preferredHeight: 38
                radius: 11
                clip: true
                gradient: Gradient {
                    GradientStop { position: 0; color: Theme.accentBright }
                    GradientStop { position: 1; color: Theme.cyan }
                }
                Image {
                    anchors.centerIn: parent
                    width: 74
                    height: 74
                    source: "../../assets/logo.png"
                    fillMode: Image.PreserveAspectCrop
                    mipmap: true
                    smooth: true
                }
            }
            Text { text: "NucleoBench"; color: Theme.textPrimary; font.pixelSize: 17; font.bold: true }
        }

        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: Theme.border }

        Repeater {
            model: [
                { label: "Train & Eval", code: "TE", icon: "../../assets/icons/train.png", lightIconBackground: true },
                { label: "Datasets", code: "DS", icon: "../../assets/icons/dataset.png" },
                { label: "Saved runs", code: "SR", icon: "../../assets/icons/savedruns.png" },
                { label: "Compared runs", code: "CR", icon: "../../assets/icons/comparedruns.png" },
                { label: "Exported runs", code: "ER", icon: "../../assets/icons/exportedruns.png" },
                { label: "Test", code: "TS", icon: "../../assets/icons/test.png" },
                { label: "Prediction", code: "PR", icon: "../../assets/icons/prediction.png" },
                { label: "About", code: "AB", icon: "../../assets/icons/about.png" }
            ]
            delegate: NavButton {
                required property var modelData
                required property int index
                Layout.fillWidth: true
                text: modelData.label
                shortLabel: modelData.code
                iconSource: modelData.icon
                useLightIconBackground: Boolean(modelData.lightIconBackground)
                selected: root.currentIndex === index
                onClicked: root.pageSelected(index)
            }
        }

        Item { Layout.fillHeight: true }

        NavButton {
            Layout.fillWidth: true
            text: "Settings"
            iconSource: "../../assets/icons/settings.png"
            selected: root.currentIndex === 8
            onClicked: root.pageSelected(8)
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 58
            radius: Theme.radius
            color: Theme.surface
            RowLayout {
                anchors.fill: parent
                anchors.margins: 10
                Rectangle {
                    Layout.preferredWidth: 34
                    Layout.preferredHeight: 34
                    radius: 17
                    color: Theme.accent
                    clip: true
                    Image {
                        anchors.fill: parent
                        source: "../../assets/icons/me.png"
                        fillMode: Image.PreserveAspectCrop
                        mipmap: true
                        smooth: true
                    }
                }
                Column {
                    Text { text: "Local workspace"; color: Theme.textPrimary; font.pixelSize: 12; font.bold: true }
                    Text { text: "CUDA environment"; color: Theme.green; font.pixelSize: 10 }
                }
            }
        }
    }
}
