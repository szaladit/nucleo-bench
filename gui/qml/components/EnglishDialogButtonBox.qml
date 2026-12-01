import QtQuick
import QtQuick.Controls

DialogButtonBox {
    id: root
    objectName: "englishDialogButtonBox"

    // Platform themes can supply localized labels even without a translator.
    function applyEnglishLabels() {
        const labels = [
            [DialogButtonBox.Ok, "OK"],
            [DialogButtonBox.Open, "Open"],
            [DialogButtonBox.Save, "Save"],
            [DialogButtonBox.Cancel, "Cancel"],
            [DialogButtonBox.Close, "Close"],
            [DialogButtonBox.Discard, "Discard"],
            [DialogButtonBox.Apply, "Apply"],
            [DialogButtonBox.Reset, "Reset"],
            [DialogButtonBox.RestoreDefaults, "Restore Defaults"],
            [DialogButtonBox.Help, "Help"],
            [DialogButtonBox.SaveAll, "Save All"],
            [DialogButtonBox.Yes, "Yes"],
            [DialogButtonBox.YesToAll, "Yes to All"],
            [DialogButtonBox.No, "No"],
            [DialogButtonBox.NoToAll, "No to All"],
            [DialogButtonBox.Abort, "Abort"],
            [DialogButtonBox.Retry, "Retry"],
            [DialogButtonBox.Ignore, "Ignore"]
        ]
        for (const entry of labels) {
            const button = standardButton(entry[0])
            if (button) {
                button.text = entry[1]
                button.objectName = "englishDialogButton_" + entry[1].replace(/ /g, "")
            }
        }
    }

    Component.onCompleted: applyEnglishLabels()
    onStandardButtonsChanged: Qt.callLater(applyEnglishLabels)
}
