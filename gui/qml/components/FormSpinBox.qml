import QtQuick
import QtQuick.Controls
import ".."

SpinBox {
    id: control
    implicitHeight: 38
    editable: true

    contentItem: TextInput {
        z: 2
        text: control.textFromValue(control.value, control.locale)
        color: Theme.textPrimary
        selectionColor: Theme.accent
        selectedTextColor: "white"
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        readOnly: !control.editable
        validator: control.validator
        inputMethodHints: Qt.ImhFormattedNumbersOnly
        selectByMouse: true
        leftPadding: 38
        rightPadding: 38
    }

    up.indicator: Rectangle {
        x: control.width - width
        width: 36
        height: control.height
        radius: Theme.radiusSmall
        color: control.up.pressed ? Theme.accent : (control.up.hovered ? Theme.surfaceRaised : "transparent")
        Text {
            anchors.centerIn: parent
            text: "+"
            color: "#f5f7ff"
            font.pixelSize: 21
        }
    }

    down.indicator: Rectangle {
        x: 0
        width: 36
        height: control.height
        radius: Theme.radiusSmall
        color: control.down.pressed ? Theme.accent : (control.down.hovered ? Theme.surfaceRaised : "transparent")
        Text {
            anchors.centerIn: parent
            text: "−"
            color: "#f5f7ff"
            font.pixelSize: 21
        }
    }

    background: Rectangle {
        radius: Theme.radiusSmall
        color: control.activeFocus ? "#151d32" : "#0c1120"
        border.color: "#f5f7ff"
        border.width: control.activeFocus ? 2 : 1
    }
}
