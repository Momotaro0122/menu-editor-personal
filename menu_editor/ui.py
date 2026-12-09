"""Tool Manager interface by MingHan(Martin) Lee."""

from collections import OrderedDict

from . import functions as mf, guide_ui as gu, ide_highlighter as ih, main_window_maya
from .qt_compat import QtCore, QtGui, QtWidgets


FONT = QtGui.QFont()
FONT.setPointSize(10)
FONT.setBold(True)

class ToolDialog(QtWidgets.QDialog):
    def __init__(self, tool=None, name=None, parent=None, mode="add"):
        super(ToolDialog, self).__init__(parent)
        self.resize(600, 350)
        self.mode = mode
        self.setWindowTitle("Add New Tool" if tool is None else "Edit Tool")

        self.name_label = QtWidgets.QLabel("Tool Name:")
        self.name_edit = QtWidgets.QLineEdit()

        layout_container = QtWidgets.QWidget()
        layout_container.resize(50, 10)
        self.radio_btn_layout = QtWidgets.QHBoxLayout()
        layout_container.setLayout(self.radio_btn_layout)
        self.server_local_group = QtWidgets.QButtonGroup(self)
        # Local radio button
        self.local_rad_btn = QtWidgets.QRadioButton("Python")
        self.radio_btn_layout.addWidget(self.local_rad_btn)
        # Server radio button
        self.server_rad_btn = QtWidgets.QRadioButton("Mel")
        self.radio_btn_layout.addWidget(self.server_rad_btn)
        self.server_local_group.addButton(self.local_rad_btn)
        self.server_local_group.addButton(self.server_rad_btn)
        self.local_rad_btn.setChecked(True)

        self.command_label = QtWidgets.QLabel("Command:")
        self.command_edit = QtWidgets.QPlainTextEdit()
        self.command_edit.setLineWrapMode(QtWidgets.QPlainTextEdit.NoWrap)
        self.command_edit.setFont(QtGui.QFontDatabase.systemFont(QtGui.QFontDatabase.FixedFont))
        self.highlighter = ih.PythonHighlighter(self.command_edit.document())
        self.local_rad_btn.toggled.connect(self.highlighter.set_python_mode)
        self.icon_label = QtWidgets.QLabel("Icon:")
        self.icon_edit = QtWidgets.QLineEdit()
        self.icon_button = QtWidgets.QPushButton("Select Icon")
        self.icon_button.clicked.connect(self.select_icon)
        self.icon_button.setToolTip("Click to select an icon for the tool")
        self.add_button = QtWidgets.QPushButton("Add Tool" if mode == "add" else "Edit Tool")
        self.add_button.setToolTip("Click to add the tool to the list"
                                   if mode == "add" else "Click to edit the tool")
        self.add_button.clicked.connect(self.accept)

        layout = QtWidgets.QFormLayout(self)
        layout.addRow(self.name_label, self.name_edit)
        layout.addRow(layout_container)
        layout.addRow(self.command_label, self.command_edit)
        layout.addRow(self.icon_label, self.icon_edit)
        layout.addRow(self.icon_button)
        layout.addRow(self.add_button)

        if tool is not None:
            self.name_edit.setText(name)  # Use the tool name directly
            if 'command' in tool:
                self.command_edit.setPlainText(tool['command'])
                self.server_rad_btn.setChecked(tool.get('language') == 'mel')
            self.icon_edit.setText(tool.get('icon') or '')

    def select_icon(self):
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Icon")
        if filename:
            self.icon_edit.setText(filename)
        else:
            return None

    def get_values(self):
        return {
            'name': self.name_edit.text().strip(),
            'command': self.command_edit.toPlainText(),
            'language': 'mel' if self.server_rad_btn.isChecked() else 'python',
            'icon': self.icon_edit.text().strip(),
        }

    def accept(self):
        values = self.get_values()
        if not values['name'] or not values['command'].strip():
            QtWidgets.QMessageBox.warning(self, 'Tool Manager', 'Enter a tool name and command.')
            return
        super().accept()


class ToolListWidget(QtWidgets.QListWidget):
    def __init__(self, mainWindow, parent=None):
        super(ToolListWidget, self).__init__(parent)
        self.setAcceptDrops(True)
        self.setDragEnabled(True)
        self.setDragDropMode(QtWidgets.QAbstractItemView.InternalMove)
        self.mainWindow = mainWindow



    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat('application/x-qabstractitemmodeldatalist'):
            event.setDropAction(QtCore.Qt.MoveAction)
            event.accept()
        else:
            event.ignore()

    def update_tool_data(self):
        tools = OrderedDict()
        for row in range(self.count()):
            item = self.item(row)
            if item.text() in tools:
                raise ValueError('Duplicate name: {}'.format(item.text()))
            tools[item.text()] = item.data(QtCore.Qt.UserRole)
        return tools

    def dropEvent(self, event):
        if event.mimeData().hasFormat('application/x-qabstractitemmodeldatalist'):
            super(ToolListWidget, self).dropEvent(event)
            self.update()
        else:
            event.ignore()

    def mouseDoubleClickEvent(self, event):
        item = self.currentItem()
        #if 'command' in tool:
        if item:
            self.mainWindow.edit_tool(item)

    def contextMenuEvent(self, event):
        context_menu = QtWidgets.QMenu(self)
        delete_action = context_menu.addAction("Delete Tool")
        item = self.itemAt(event.pos())
        if item is None:
            return
        action = context_menu.exec_(event.globalPos())

        if action == delete_action:
            self.takeItem(self.row(item))


class SectionLineDialog(QtWidgets.QDialog):
    def __init__(self, info=None, name=None, parent=None, mode="add"):
        super(SectionLineDialog, self).__init__(parent)
        self.mode = mode
        self.setWindowTitle("Add New Section Line" if name is None else "Edit Section Line")

        self.name_label = QtWidgets.QLabel("Section Line Name:")
        self.name_edit = QtWidgets.QLineEdit()
        self.icon_label = QtWidgets.QLabel("Icon:")
        self.icon_edit = QtWidgets.QLineEdit()
        self.icon_button = QtWidgets.QPushButton("Select Icon")
        self.icon_button.clicked.connect(self.select_icon)
        self.icon_button.setToolTip("Click to select an icon for the section line")
        self.add_button = QtWidgets.QPushButton("Add Section Line" if mode == "add" else "Edit Section Line")
        self.add_button.setToolTip("Click to add the section line to the list"
                                   if mode == "add" else "Click to edit the section line")
        self.add_button.clicked.connect(self.accept)

        layout = QtWidgets.QFormLayout(self)
        layout.addRow(self.name_label, self.name_edit)
        layout.addRow(self.icon_label, self.icon_edit)
        layout.addRow(self.icon_button)
        layout.addRow(self.add_button)

        if info is not None:
            if name is not None:
                self.name_edit.setText(name)
            if 'icon' in info:
                self.icon_edit.setText(info['icon'] or '')

    def select_icon(self):
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Select Icon")
        if filename:
            self.icon_edit.setText(filename)
        else:
            return None

    def get_values(self):
        return {
            'name': self.name_edit.text().strip(),
            'icon': self.icon_edit.text().strip(),
        }


    def accept(self):
        if not self.name_edit.text().strip():
            QtWidgets.QMessageBox.warning(self, 'Tool Manager', 'Enter a section name.')
            return
        super().accept()


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, parent=None):
        super(MainWindow, self).__init__(parent)
        # widgets.
        self.setWindowTitle("Tool Manager")


        self.guide_widget = gu.GuideWidget()

        self.tool_list = ToolListWidget(self, self)

        self.add_tool_button = QtWidgets.QPushButton("Add Tool")
        self.add_tool_button.clicked.connect(self.add_tool)
        self.add_tool_button.setToolTip("Click to open a dialog for adding a new tool")

        self.add_section_line_button = QtWidgets.QPushButton("Add Section Line")
        self.add_section_line_button.clicked.connect(self.add_section_line)
        self.add_section_line_button.setToolTip("Click to open a dialog for adding a new section line")

        self.save_button = QtWidgets.QPushButton("Save and Refresh")
        self.save_button.clicked.connect(self.save_and_refresh)
        self.save_button.setToolTip("Click to save the current tool list and refresh the menu")

        self.vcs = QtWidgets.QLabel("Tool Manager v1.6.0")
        self.vcs.setAlignment(QtCore.Qt.AlignHCenter|QtCore.Qt.AlignBottom)
        self.vcs.setStyleSheet('font-size:10px')

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.guide_widget)
        layout.addWidget(self.tool_list)
        layout.addWidget(self.add_tool_button)
        layout.addWidget(self.add_section_line_button)
        layout.addWidget(self.save_button)
        layout.addWidget(self.vcs)

        widget = QtWidgets.QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)
        self.create_from_current_json()

    def create_from_current_json(self):
        try:
            tools = mf.current_tool_list()
        except (OSError, ValueError, TypeError) as error:
            self.save_button.setEnabled(False)
            QtWidgets.QMessageBox.warning(self, 'Tool Manager', str(error))
            return
        if tools:
            for name, tool in tools.items():
                item = QtWidgets.QListWidgetItem(name)
                item.setData(QtCore.Qt.UserRole, tool)
                item.setFont(FONT)  # Set tool lists font.
                item.setTextAlignment(QtCore.Qt.AlignCenter)
                if 'command' not in tool:
                    item.setBackground(QtGui.QColor('#FFA500'))
                    item.setForeground(QtGui.QBrush(QtGui.QColor("black")))
                item.setSizeHint(QtCore.QSize(50, 30))
                self.tool_list.addItem(item)

    def add_tool(self):
        self.tool_dialog = ToolDialog(parent=self, mode="add")
        if self.tool_dialog.exec_() == QtWidgets.QDialog.Accepted:
            tool = self.tool_dialog.get_values()
            item = QtWidgets.QListWidgetItem(tool['name'])
            item.setData(QtCore.Qt.UserRole, tool)
            item.setSizeHint(QtCore.QSize(50, 30))
            item.setFont(FONT)  # Set tool lists font.
            item.setTextAlignment(QtCore.Qt.AlignCenter)
            self.tool_list.addItem(item)

    def edit_tool(self, item):
        tool = item.data(QtCore.Qt.UserRole)
        name = item.text()
        if 'command' in tool:
            self.tool_dialog = ToolDialog(tool, name, self, mode="edit")
            if self.tool_dialog.exec_() == QtWidgets.QDialog.Accepted:
                edited_tool = self.tool_dialog.get_values()
                item.setData(QtCore.Qt.UserRole, edited_tool)
                item.setText(edited_tool['name'])
        else:
            self.tool_dialog = SectionLineDialog(tool, name, self, mode="edit")
            if self.tool_dialog.exec_() == QtWidgets.QDialog.Accepted:
                edited_tool = self.tool_dialog.get_values()
                item.setData(QtCore.Qt.UserRole, edited_tool)
                item.setText(edited_tool['name'])

    def add_section_line(self, dialog=SectionLineDialog, mode="add"):
        self.tool_dialog = dialog(parent=self, mode=mode)
        if self.tool_dialog.exec_() == QtWidgets.QDialog.Accepted:
            tool = self.tool_dialog.get_values()
            item = QtWidgets.QListWidgetItem(tool['name'])
            item.setData(QtCore.Qt.UserRole, tool)
            item.setSizeHint(QtCore.QSize(50, 30))
            item.setFont(FONT)  # Set tool lists font.
            item.setTextAlignment(QtCore.Qt.AlignCenter)
            item.setBackground(QtGui.QColor('#FFA500'))
            item.setForeground(QtGui.QBrush(QtGui.QColor("black")))
            self.tool_list.addItem(item)

    def save_and_refresh(self):
        try:
            tools = self.tool_list.update_tool_data()
            mf.json_helper(mf.SOURCE_PATH, tools_dict=tools, mode='w')
            mf.create_menu_from_json()
        except (OSError, ValueError, RuntimeError) as error:
            QtWidgets.QMessageBox.warning(self, 'Tool Manager', str(error))


window = None


def run():
    global window
    if window is None:
        window = MainWindow(main_window_maya.get_main_window())
        window.setWindowFlags(QtCore.Qt.Window)
        window.setObjectName('personalMenuEditor')
    window.show()
    window.raise_()
    return window
