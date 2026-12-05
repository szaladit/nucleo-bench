import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Rectangle {
    id: root
    property string title: "Stage"
    property string subtitle: ""
    property string modeKey: ""
    property color accentColor: Theme.accent
    property bool toggleable: true
    property bool componentEnabled: true
    property string componentValue: ""
    property string executionState: modeKey === "preprocess"
        ? queueController.preprocessStageState
        : (modeKey === "train"
            ? queueController.trainingStageState
            : (modeKey === "eval" ? queueController.evaluationStageState : "pending"))
    property var configuredModes: configController.currentConfig.mode || []
    property bool stageEnabled: toggleable
        ? configuredModes.indexOf("all") >= 0 || configuredModes.indexOf(modeKey) >= 0
        : componentEnabled
    implicitHeight: 82
    radius: Theme.radius
    color: stageEnabled ? Qt.rgba(accentColor.r, accentColor.g, accentColor.b, 0.12) : Theme.surfaceRaised
    border.color: stageEnabled ? accentColor : Theme.border
    opacity: configController.currentEnabled ? 1.0 : 0.45

    RowLayout {
        anchors.fill: parent
        anchors.margins: 14
        Rectangle { width: 10; height: 46; radius: 5; color: root.stageEnabled ? root.accentColor : Theme.border }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            Text { text: root.title; color: Theme.textPrimary; font.pixelSize: 14; font.bold: true }
            Text { text: root.subtitle; color: Theme.textSecondary; font.pixelSize: 10; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        }
        StageStatusIcon {
            visible: root.toggleable
            state: root.executionState
            activeColor: root.accentColor
        }
        FormSwitch {
            visible: root.toggleable
            checked: root.stageEnabled
            enabled: configController.currentEnabled && !queueController.running
            onClicked: configController.setModeEnabled(root.modeKey, checked)
        }
        StatusBadge {
            visible: !root.toggleable
            text: root.componentValue
            tone: root.stageEnabled ? "active" : "neutral"
        }
    }
}
