import QtQuick
import QtQuick.Controls
import ".."

TextField {
    id: control
    implicitHeight: 38
    leftPadding: 12
    rightPadding: 12
    color: Theme.textPrimary
    placeholderTextColor: Theme.textSecondary
    selectionColor: Theme.accent
    selectedTextColor: "white"
    background: Rectangle {
        radius: Theme.radiusSmall
        color: control.activeFocus ? "#151d32" : "#0c1120"
        border.color: control.enabled ? "#f5f7ff" : Theme.border
        border.width: control.activeFocus ? 2 : 1
    }
}
