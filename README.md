# Menu Editor (Personal Version)

**CFX Workflow & Pipeline Tools**

Python · Autodesk Maya · PySide2 / PySide6 · MEL

## Overview

Menu Editor gives Maya artists and technical directors a single place to organize frequently used scripts, snippets, and shelf alternatives. The original design grew out of a practical limitation of Maya shelves. A growing collection of icons can become difficult to scan and take up valuable shelf space. A text-labelled menu with section headings keeps common commands easy to find in Maya's menu bar. Build and reorder that menu from the editor without maintaining a separate menu-building script.

## Key Features

- Add and edit Python or MEL commands with a built-in editor and optional icons.
- Organize commands with section headings, drag-and-drop ordering, and right-click deletion.
- Publish changes immediately to **My Tool Lists** through **Save and Refresh**.
- Store menu definitions locally and read the previous ordered JSON format, including MEL commands that used a Python wrapper.

## Technical Design

The UI uses Maya's bundled Qt bindings. `qt_compat.py` selects PySide2 or PySide6, and Shiboken wraps the native Maya window so the editor is parented correctly. `ui.py` handles editing and ordering, while `functions.py` serializes the menu and rebuilds it with `maya.cmds.menu` and `menuItem`. Commands retain their language and run through Maya's native Python or MEL menu item handling.

Menu entries are stored as ordered JSON pairs. Saving writes a temporary file and replaces the existing configuration only after serialization succeeds. The legacy loader recognizes the old MEL wrapper by parsing its string argument, without running the stored command while loading the file.

## Demo

The original Tool Manager guide demonstrates reordering entries by dragging them and publishing the result with **Save and Refresh**. The clip below is cropped to the editor.

![Dragging entries to reorder tools in the original Tool Manager](docs/reorder-demo.gif)

[Original Tool Manager screenshot](docs/original-tool-manager.png)

The screenshots below show the current personal version using a small example menu.

![Tool Manager showing ordered Python and MEL commands](docs/tool-manager.png)

![Editing a Python menu command](docs/command-editor.png)

## Installation & Usage

Maya 2023 for Windows uses Python 3.9 and PySide2. Maya 2026 for Windows uses Python 3.11 and PySide6. Both versions were checked with their bundled Qt runtime and simulated Maya menu commands. No separate Python packages are needed.

Clone or download this repository. In Maya's **Script Editor**, switch to **Python** and run the following, replacing the example with the repository path that contains the `menu_editor` folder.

```python
import sys

repository = r"C:\path\to\menu-editor-personal"
if repository not in sys.path:
    sys.path.insert(0, repository)

from menu_editor import ui

menu_editor_window = ui.run()
```

1. Click **Add Tool** and choose Python or MEL. Give the command a name and optionally pick an icon.
2. Add section headings as needed. Drag entries to reorder them, and double-click an entry to edit it.
3. Click **Save and Refresh**. Use **My Tool Lists** in Maya to launch your saved commands or reopen **Tool Manager**.

To rebuild an existing menu from saved settings at Maya startup, call `menu_editor.functions.create_menu_from_json()` after the Maya main window is available.

The default settings file is `menu_editor/menu_source.json` inside Maya's user preferences directory. Set `MENU_EDITOR_CONFIG` before loading the tool to use another file. For a starting point, copy the included `menu_editor/source/menu_source.json` to your configuration location.

## Limitations

- The tool requires Maya's desktop interface. It builds a flat menu with section headings.
- Local icon paths and any packages used by your own commands must be available on the machine running the menu.
- Menu items run the scripts you save with your Maya session's permissions. Use configuration files from sources you trust.
- Live clicks in Maya's main menu and platforms other than Windows have not been verified.

## Maintainer

MingHan(Martin) Lee
