from maya import OpenMayaUI

from .qt_compat import QtWidgets, wrapInstance


def get_main_window():
    pointer = OpenMayaUI.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QtWidgets.QWidget) if pointer else None
