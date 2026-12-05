import QtQuick
import QtQuick.Controls
import ".."

Switch {
    id: control
    text: checked ? "On" : "Off"
    spacing: 8
    hoverEnabled: true

    indicator: Rectangle {
        implicitWidth: 48
        implicitHeight: 26
        x: control.leftPadding
        y: control.topPadding + (control.availableHeight - height) / 2
        radius: 13
        color: control.checked ? "#aaa2c4" : Theme.surfaceRaised
        border.color: control.visualFocus ? Theme.accent : Theme.textSecondary
        border.width: control.visualFocus ? 2 : 1
        opacity: control.enabled ? 1 : 0.45
        Rectangle {
            x: control.checked ? parent.width - width - 3 : 3
            y: 3
            width: 20
            height: 20
            radius: 10
            color: control.checked ? Theme.background : Theme.textSecondary
        }
    }
}
