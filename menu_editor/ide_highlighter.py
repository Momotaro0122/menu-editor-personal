"""Small Qt syntax highlighter for commands."""

import keyword
import re

from .qt_compat import QtGui


class PythonHighlighter(QtGui.QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.python_mode = True
        self.pattern = re.compile(r'\b(?:' + '|'.join(keyword.kwlist) + r')\b')
        self.keyword_format = QtGui.QTextCharFormat()
        self.keyword_format.setForeground(QtGui.QColor('#55A4EA'))

    def set_python_mode(self, enabled):
        self.python_mode = enabled
        self.rehighlight()

    def highlightBlock(self, text):
        if self.python_mode:
            for match in self.pattern.finditer(text):
                self.setFormat(match.start(), len(match.group()), self.keyword_format)
