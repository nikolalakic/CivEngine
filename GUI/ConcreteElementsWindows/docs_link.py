"""Link ka stranici dokumentacije proračuna na GitHub-u."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel

DOKUMENTACIJA_URL = 'https://github.com/nikolalakic/CivEngine/blob/master/docs/'


class DocsLink(QLabel):
    """Link koji u pregledaču otvara stranicu iz foldera docs/ (npr. 'smicanje.md')."""

    def __init__(self, stranica, parent=None):
        self.url = DOKUMENTACIJA_URL + stranica
        super().__init__(f'<a href="{self.url}">Dokumentacija proračuna (GitHub)</a>', parent)
        self.setToolTip(self.url)
        self.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.LinksAccessibleByMouse
                                     | Qt.TextInteractionFlag.LinksAccessibleByKeyboard)
        self.setOpenExternalLinks(True)
