import QtQuick
import ".."

Rectangle {
    id: root
    property string text: "Idle"
    property string tone: "neutral"
    property color toneColor: tone === "success" ? Theme.green : tone === "active" ? Theme.cyan : tone === "warning" ? Theme.amber : tone === "error" ? Theme.red : Theme.textSecondary
    implicitWidth: label.implicitWidth + 30
    implicitHeight: 28
    radius: 14
    color: Qt.rgba(toneColor.r, toneColor.g, toneColor.b, 0.14)
    border.color: Qt.rgba(toneColor.r, toneColor.g, toneColor.b, 0.38)
    Text {
        id: label
        anchors.centerIn: parent
        text: root.text
        color: root.toneColor
        font.pixelSize: 11
        font.bold: true
    }
}
