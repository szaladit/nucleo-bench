import QtQuick
import QtQuick.Controls
import ".."

Rectangle {
    id: root
    property string text: "Idle"
    property string tone: "neutral"
    property bool busy: false
    property color toneColor: tone === "success" ? Theme.green : tone === "active" ? Theme.cyan : tone === "warning" ? Theme.amber : tone === "error" ? Theme.red : Theme.textSecondary
    implicitWidth: label.implicitWidth + 30 + (busy ? 22 : 0)
    implicitHeight: 28
    radius: 14
    color: Qt.rgba(toneColor.r, toneColor.g, toneColor.b, 0.14)
    border.color: Qt.rgba(toneColor.r, toneColor.g, toneColor.b, 0.38)
    Text {
        id: label
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: 15
        text: root.text
        color: root.toneColor
        font.pixelSize: 11
        font.bold: true
    }
    BusyIndicator {
        anchors.right: parent.right
        anchors.rightMargin: 7
        anchors.verticalCenter: parent.verticalCenter
        width: 18
        height: 18
        padding: 0
        visible: root.busy
        running: root.busy
        palette.dark: root.toneColor
    }
}
