import QtQuick
import QtQuick.Controls
import ".."

ToolButton {
    id: control
    implicitWidth: 36
    implicitHeight: 36
    padding: 8
    display: AbstractButton.IconOnly
    hoverEnabled: true
    focusPolicy: Qt.StrongFocus
    opacity: enabled ? 1.0 : 0.42
    icon.width: 20
    icon.height: 20
    icon.color: Theme.textPrimary
    Accessible.name: control.text

    ToolTip {
        objectName: "configActionToolTip"
        text: control.text
        visible: control.hovered || control.activeFocus
        delay: control.activeFocus ? 0 : 400
        timeout: 5000
        palette.toolTipBase: Theme.surfaceRaised
        palette.toolTipText: Theme.textPrimary
    }

    background: Rectangle {
        radius: 8
        color: control.down ? Theme.border : (control.hovered ? Theme.surfaceRaised : "transparent")
        border.color: control.visualFocus ? Theme.accent : Theme.border
        border.width: control.visualFocus ? 2 : 1
    }
}
