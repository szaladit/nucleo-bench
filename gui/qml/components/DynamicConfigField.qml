import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

ConfigRow {
    id: root
    required property var field
    required property var config

    label: String(field.label || field.key)
    description: String(field.description || "")
    alignEditorLeft: Boolean(field.align_editor_left) || field.value_type === "boolean"

    Loader {
        Layout.fillWidth: true
        sourceComponent: root.field.value_type === "integer" ? integerEditor
            : (root.field.value_type === "float" ? floatEditor
            : (root.field.value_type === "boolean" ? booleanEditor
            : (root.field.value_type === "choice" ? choiceEditor : textEditor)))
    }

    Component {
        id: integerEditor
        FormSpinBox {
            Layout.fillWidth: true
            from: Number(root.field.minimum ?? -2147483647)
            to: Number(root.field.maximum ?? 2147483647)
            stepSize: Number(root.field.step ?? 1)
            value: Number(root.config[root.field.key] ?? root.field.default)
            onValueModified: configController.setIntValue(root.field.key, value)
        }
    }

    Component {
        id: floatEditor
        FormTextField {
            Layout.fillWidth: true
            text: String(root.config[root.field.key] ?? root.field.default)
            validator: DoubleValidator {
                bottom: Number(root.field.minimum ?? -Infinity)
                top: Number(root.field.maximum ?? Infinity)
                notation: DoubleValidator.ScientificNotation
            }
            onEditingFinished: configController.setFloatValue(root.field.key, Number(text))
        }
    }

    Component {
        id: booleanEditor
        FormSwitch {
            checked: Boolean(root.config[root.field.key] ?? root.field.default)
            onClicked: configController.setBoolValue(root.field.key, checked)
        }
    }

    Component {
        id: choiceEditor
        FormComboBox {
            Layout.fillWidth: true
            model: root.field.options || []
            currentIndex: Math.max(0, model.indexOf(root.config[root.field.key]))
            onActivated: configController.setStringValue(root.field.key, currentText)
        }
    }

    Component {
        id: textEditor
        FormTextField {
            Layout.fillWidth: true
            text: String(root.config[root.field.key] ?? root.field.default ?? "")
            onEditingFinished: configController.setStringValue(root.field.key, text)
        }
    }
}
