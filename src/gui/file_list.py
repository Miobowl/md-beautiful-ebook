"""Draggable file list widget."""
from PyQt6.QtWidgets import (
    QListWidget, QListWidgetItem, QAbstractItemView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from pathlib import Path


class FileListWidget(QListWidget):
    """List widget with drag-and-drop reordering."""

    files_changed = pyqtSignal(list)

    def __init__(self):
        """Initialize file list."""
        super().__init__()
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)

        self.setStyleSheet("""
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:selected {
                background: #e8f0fe;
                color: #1a73e8;
            }
        """)

        self.model().rowsMoved.connect(self._on_rows_moved)

    def add_files(self, paths: list[Path]):
        """Add files to the list.

        Args:
            paths: List of file paths to add.
        """
        for path in paths:
            if not self._has_file(path):
                item = FileListItem(path)
                self.addItem(item)

        self._emit_files_changed()

    def remove_selected(self):
        """Remove selected items."""
        for item in self.selectedItems():
            self.takeItem(self.row(item))
        self._emit_files_changed()

    def get_files(self) -> list[Path]:
        """Get ordered list of files.

        Returns:
            List of file paths in current order.
        """
        return [
            self.item(i).path
            for i in range(self.count())
        ]

    def clear_files(self):
        """Clear all files."""
        self.clear()
        self._emit_files_changed()

    def _has_file(self, path: Path) -> bool:
        """Check if file is already in list."""
        for i in range(self.count()):
            if self.item(i).path == path:
                return True
        return False

    def _on_rows_moved(self):
        """Handle row reordering."""
        self._emit_files_changed()

    def _emit_files_changed(self):
        """Emit signal with current file list."""
        self.files_changed.emit(self.get_files())


class FileListItem(QListWidgetItem):
    """List item representing a file."""

    def __init__(self, path: Path):
        """Initialize file item.

        Args:
            path: Path to the file.
        """
        super().__init__()
        self.path = path
        self.setText(f"≡  {path.name}")
        self.setToolTip(str(path))
