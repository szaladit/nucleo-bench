import QtQuick
import QtQuick.Controls
import ".."

Item {
    id: root
    property string state: "pending"
    property color activeColor: Theme.accentBright
    readonly property string stateLabel: state === "running"
        ? "Running"
        : (state === "complete"
            ? "Completed"
            : (state === "failed"
                ? "Failed"
                : (state === "stopped" ? "Stopped by user" : "Not started")))
    implicitWidth: 28
    implicitHeight: 28

    Rectangle {
        anchors.centerIn: parent
        width: 24
        height: 24
        radius: 12
        color: root.state === "complete"
            ? Theme.green
            : ((root.state === "failed" || root.state === "stopped")
                ? Theme.red
                : "transparent")
        border.width: root.state === "running" ? 0 : 1
        border.color: root.state === "complete"
            ? Theme.green
            : ((root.state === "failed" || root.state === "stopped")
                ? Theme.red
                : Theme.border)

        Text {
            anchors.centerIn: parent
            visible: root.state !== "running"
            text: root.state === "complete"
                ? "\u2713"
                : (root.state === "failed"
                    ? "!"
                    : (root.state === "stopped" ? "\u00d7" : "\u2014"))
            color: root.state === "pending" ? Theme.textSecondary : "white"
            font.pixelSize: root.state === "complete" ? 15 : 14
            font.bold: true
        }
    }

    Item {
        id: spinner
        anchors.centerIn: parent
        width: 24
        height: 24
        visible: root.state === "running"

        Canvas {
            anchors.fill: parent
            onPaint: {
                var context = getContext("2d")
                context.reset()
                context.beginPath()
                context.arc(width / 2, height / 2, 9, -Math.PI / 2, Math.PI * 0.9)
                context.lineWidth = 3
                context.lineCap = "round"
                context.strokeStyle = root.activeColor
                context.stroke()
            }
        }

        RotationAnimator on rotation {
            from: 0
            to: 360
            duration: 850
            loops: Animation.Infinite
            running: spinner.visible
        }
    }

    MouseArea {
        id: statusMouse
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
    }

    ToolTip.visible: statusMouse.containsMouse
    ToolTip.text: root.stateLabel
}
