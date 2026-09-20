import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Button {
    id: control
    property string shortLabel: ""
    property url iconSource: ""
    property bool useLightIconBackground: false
    property bool selected: false
    implicitHeight: 48
    hoverEnabled: true

    background: Rectangle {
        radius: Theme.radiusSmall
        color: control.selected ? Qt.rgba(0.55, 0.36, 0.96, 0.20) : (control.hovered ? Theme.surfaceRaised : "transparent")
        border.color: control.selected ? Qt.rgba(0.65, 0.55, 0.98, 0.45) : "transparent"
    }

    contentItem: RowLayout {
        spacing: 12
        Rectangle {
            Layout.preferredWidth: 28
            Layout.preferredHeight: 28
            radius: 8
            color: control.useLightIconBackground
                ? "#d1d5db"
                : (control.selected ? Theme.accent : Theme.surfaceRaised)
            Image {
                anchors.centerIn: parent
                width: 22
                height: 22
                visible: control.iconSource.toString().length > 0
                source: control.iconSource
                fillMode: Image.PreserveAspectFit
                mipmap: true
                smooth: true
            }
            Text {
                anchors.centerIn: parent
                visible: control.iconSource.toString().length === 0
                text: control.shortLabel
                color: Theme.textPrimary
                font.pixelSize: 9
                font.bold: true
            }
        }
        Text {
            Layout.fillWidth: true
            text: control.text
            color: control.selected ? Theme.textPrimary : Theme.textSecondary
            font.pixelSize: 14
            font.bold: control.selected
        }
    }
}
