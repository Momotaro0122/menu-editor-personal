"""Menu Editor user guide by MingHan(Martin) Lee."""

from .qt_compat import QtGui, QtWidgets

FONT = QtGui.QFont()
FONT.setPointSize(8)
FONT.setBold(True)


class GuideWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.instructions_label = QtWidgets.QLabel(
            "====User Guide====\n"
            "Create:\n"
            "1. Click 'Add Tool' to add a new tool. Fill in the name, command, and optionally select an icon.\n"
            "2. Click 'Add Section Line' to add a new section line in the tool list. Fill in the section line name, and optionally select an icon.\n"
            "3. Click 'Save and Refresh' to save the changes and refresh the menu.\n\n"

            "Edit:\n"
            "1. Double-click on a tool or a section line in the list to edit it.\n"
            "2. Click 'Save and Refresh' to save the changes and refresh the menu.\n\n"

            "Reorder:\n"
            "1. Drag and Drop a tool or a section line in the list to reorder them.\n"
            "2. After reordering, click 'Save and Refresh' to save the changes and refresh the menu.\n\n"

            "Delete:\n"
            "1. Right-click on a tool or a section line in the list to delete it.\n"
            "2. Click 'Save and Refresh' to save the changes and refresh the menu.\n\n"

            "Tool items type:\n"
            "Yellow - section line\n"
            "Dark gray - tools\n"
        )
        self.instructions_label.setFont(FONT)
        self.show_hide_button = QtWidgets.QPushButton("Hide Guide (._.)")
        self.show_hide_button.setStyleSheet('color:#4B0082; background-color:#FFFFE0;')
        self.show_hide_button.clicked.connect(self.toggle_guide)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.instructions_label)
        layout.addWidget(self.show_hide_button)

    def toggle_guide(self):
        if self.instructions_label.isVisible():
            self.instructions_label.hide()
            self.show_hide_button.setText("Show Guide (/._.)/")
        else:
            self.instructions_label.show()
            self.show_hide_button.setText("Hide Guide (._.)")
