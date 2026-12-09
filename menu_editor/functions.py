"""Read local menu definitions and install them in Maya."""

import ast
import json
import os
from collections import OrderedDict
from pathlib import Path
from tempfile import NamedTemporaryFile

from maya import cmds, mel

MENU_NAME = 'personalMenuEditorTools'
SOURCE_PATH = Path(os.environ.get('MENU_EDITOR_CONFIG') or
                   (Path(cmds.internalVar(userPrefDir=True)) / 'menu_editor' / 'menu_source.json'))


def _normalise_tool(tool):
    tool = dict(tool)
    if tool.get('command') is None:
        tool.pop('command', None)
        return tool
    if 'language' not in tool:
        command = tool['command']
        tool['language'] = 'python'
        prefix = 'import maya.mel as mm\nmm.eval('
        if command.strip().startswith(prefix) and command.strip().endswith(')'):
            try:
                source = ast.literal_eval(command.strip()[len(prefix):-1])
            except (ValueError, SyntaxError):
                pass
            else:
                if isinstance(source, str):
                    tool.update(command=source.strip('\n'), language='mel')
    if tool['language'] not in {'python', 'mel'} or not isinstance(tool['command'], str):
        raise ValueError('Each tool needs a Python or MEL command.')
    return tool


def json_helper(json_path, tools_dict=None, mode='w'):
    path = Path(json_path).expanduser()
    if mode == 'r':
        if not path.is_file():
            return OrderedDict()
        content = path.read_text(encoding='utf-8-sig').strip()
        if not content:
            return OrderedDict()
        data = json.loads(content)
        rows = data.items() if isinstance(data, dict) else data
        return OrderedDict((name, _normalise_tool(tool)) for name, tool in rows)
    if mode != 'w':
        raise ValueError('Expected read or write mode.')
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(list(tools_dict.items()), stream, ensure_ascii=False, indent=2)
            stream.write('\n')
        os.replace(temporary, path)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()


def current_tool_list():
    return json_helper(SOURCE_PATH, mode='r')


def _open_editor(*_):
    from . import ui
    ui.run()


def create_menu_from_json(json_file_path=None):
    tools = json_helper(json_file_path if json_file_path is not None else SOURCE_PATH, mode='r')
    parent = mel.eval('$menuEditorMainWindow = $gMainWindow')
    if not parent:
        raise RuntimeError('The Maya main window is unavailable.')
    if cmds.menu(MENU_NAME, exists=True):
        cmds.deleteUI(MENU_NAME, menu=True)
    menu = cmds.menu(MENU_NAME, label='My Tool Lists', parent=parent, tearOff=True)
    for name, tool in tools.items():
        options = {'label': name, 'parent': menu}
        if tool.get('icon'):
            options['image'] = tool['icon']
        if 'command' in tool:
            cmds.menuItem(command=tool['command'], sourceType=tool['language'], **options)
        else:
            cmds.menuItem(enable=False, **options)
    cmds.menuItem(divider=True, parent=menu)
    cmds.menuItem(label='Tool Manager', command=_open_editor, parent=menu)
    return menu
