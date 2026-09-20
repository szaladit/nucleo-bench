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
                { label: "Train & Eval", code: "TE" },
                { label: "Datasets", code: "DS" },
                { label: "Saved runs", code: "SR" },
                { label: "Compared runs", code: "CR" },
                { label: "Test", code: "TS" },
                { label: "Prediction", code: "PR" },
                { label: "About", code: "AB" }
            ]
            delegate: NavButton {
                required property var modelData
                required property int index
                Layout.fillWidth: true
                text: modelData.label
                shortLabel: modelData.code
                selected: root.currentIndex === index
                onClicked: root.pageSelected(index)
            }
        }

        Item { Layout.fillHeight: true }

        NavButton {
            Layout.fillWidth: true
            text: "Settings"
            shortLabel: "ST"
            selected: root.currentIndex === 7
            onClicked: root.pageSelected(7)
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
                    Text { anchors.centerIn: parent; text: "ML"; color: "white"; font.pixelSize: 10; font.bold: true }
                }
                Column {
                    Text { text: "Local workspace"; color: Theme.textPrimary; font.pixelSize: 12; font.bold: true }
                    Text { text: "CUDA environment"; color: Theme.green; font.pixelSize: 10 }
                }
            }
        }
    }
}
