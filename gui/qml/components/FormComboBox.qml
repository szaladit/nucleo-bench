import QtQuick
import QtQuick.Controls
import ".."

ComboBox {
    id: control
    implicitHeight: 38
    leftPadding: 12
    rightPadding: 38

    contentItem: Text {
        leftPadding: 0
        rightPadding: control.indicator.width + 12
        text: control.displayText
        color: Theme.textPrimary
        font: control.font
        verticalAlignment: Text.AlignVCenter
        horizontalAlignment: Text.AlignLeft
        elide: Text.ElideRight
    }

    indicator: Canvas {
        id: arrow
        x: control.width - width - 13
        y: (control.height - height) / 2
        width: 14
        height: 8
        contextType: "2d"
        onPaint: {
            context.reset()
            context.moveTo(1, 1)
            context.lineTo(width / 2, height - 1)
            context.lineTo(width - 1, 1)
            context.lineWidth = 2
            context.lineCap = "round"
            context.lineJoin = "round"
            context.strokeStyle = "#f5f7ff"
            context.stroke()
        }
    }

    background: Rectangle {
        radius: Theme.radiusSmall
        color: control.down || control.activeFocus ? "#151d32" : "#0c1120"
        border.color: "#f5f7ff"
        border.width: control.activeFocus ? 2 : 1
    }

    delegate: ItemDelegate {
        id: option
        required property int index
        width: control.width - 8
        height: 36
        highlighted: control.highlightedIndex === index
        contentItem: Text {
            text: control.textAt(option.index)
            color: "#f5f7ff"
            font: control.font
            verticalAlignment: Text.AlignVCenter
            leftPadding: 8
        }
        background: Rectangle {
            radius: 6
            color: option.highlighted ? Theme.accent : (option.hovered ? Theme.surfaceRaised : "transparent")
        }
    }

    popup: Popup {
        y: control.height + 4
        width: control.width
        implicitHeight: Math.min(contentItem.implicitHeight + 8, 300)
        padding: 4
        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: control.popup.visible ? control.delegateModel : null
            currentIndex: control.highlightedIndex
            ScrollIndicator.vertical: ScrollIndicator { }
        }
        background: Rectangle {
            radius: Theme.radiusSmall
            color: "#11182a"
            border.color: "#f5f7ff"
            border.width: 1
        }
    }
}
