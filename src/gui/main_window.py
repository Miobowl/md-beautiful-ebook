"""Main window for Markdown to eBook."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QCheckBox, QLineEdit,
    QGroupBox, QFormLayout, QComboBox, QFileDialog,
    QMessageBox, QProgressDialog,
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from pathlib import Path

from src.gui.file_list import FileListWidget


class GenerateWorker(QThread):
    """Background worker for ebook generation."""

    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, files, output_dir, title, author, pdf, epub):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.title = title
        self.author = author
        self.pdf = pdf
        self.epub = epub

    def run(self):
        try:
            from src.processor import DocumentProcessor
            processor = DocumentProcessor()
            output_path = Path(self.output_dir)

            if self.pdf:
                self.progress.emit("正在生成 PDF...")
                pdf_path = output_path / f"{self.title}.pdf"
                processor.export_pdf(self.files, pdf_path, self.title, self.author)

            if self.epub:
                self.progress.emit("正在生成 EPUB...")
                epub_path = output_path / f"{self.title}.epub"
                processor.export_epub(self.files, epub_path, self.title, self.author)

            self.finished.emit(self.output_dir)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle("Markdown to eBook")
        self.setMinimumSize(800, 600)

        self.files: list[Path] = []
        self.worker = None
        self.progress_dialog = None

        self._setup_ui()

    def _setup_ui(self):
        """Set up the user interface."""
        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)

        # Left panel - drop zone and file list
        left_panel = QVBoxLayout()

        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self._on_files_dropped)
        left_panel.addWidget(self.drop_zone)

        # File list with drag-and-drop reordering
        self.file_list = FileListWidget()
        self.file_list.files_changed.connect(self._on_files_changed)
        left_panel.addWidget(self.file_list, stretch=1)

        # Remove selected button
        remove_btn = QPushButton("移除选中")
        remove_btn.clicked.connect(self.file_list.remove_selected)
        left_panel.addWidget(remove_btn)

        layout.addLayout(left_panel, stretch=2)

        # Right panel - settings
        right_panel = QVBoxLayout()

        settings_group = QGroupBox("设置")
        settings_layout = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("书名")
        settings_layout.addRow("书名:", self.title_input)

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("作者")
        settings_layout.addRow("作者:", self.author_input)

        self.font_combo = QComboBox()
        self.font_combo.addItems(["喜鹊宋体简繁", "思源宋体", "系统默认"])
        settings_layout.addRow("字体:", self.font_combo)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Flexoki", "Catppuccin", "Nord"])
        settings_layout.addRow("主题:", self.theme_combo)

        settings_group.setLayout(settings_layout)
        right_panel.addWidget(settings_group)

        # Output format
        format_group = QGroupBox("输出格式")
        format_layout = QHBoxLayout()
        self.pdf_check = QCheckBox("PDF")
        self.pdf_check.setChecked(True)
        self.epub_check = QCheckBox("EPUB")
        self.epub_check.setChecked(True)
        format_layout.addWidget(self.pdf_check)
        format_layout.addWidget(self.epub_check)
        format_group.setLayout(format_layout)
        right_panel.addWidget(format_group)

        right_panel.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        self.preview_btn = QPushButton("预览")
        self.preview_btn.clicked.connect(self._on_preview)
        self.generate_btn = QPushButton("生成")
        self.generate_btn.clicked.connect(self._on_generate)
        btn_layout.addWidget(self.preview_btn)
        btn_layout.addWidget(self.generate_btn)
        right_panel.addLayout(btn_layout)

        layout.addLayout(right_panel, stretch=1)

    def _on_files_dropped(self, paths: list[Path]):
        """Handle dropped files."""
        self.file_list.add_files(paths)

    def _on_files_changed(self, files: list[Path]):
        """Handle file list changes."""
        self.files = files

    def _on_preview(self):
        """Handle preview button click."""
        if not self.files:
            QMessageBox.warning(self, "警告", "请先添加文件")
            return
        # TODO: Implement preview
        QMessageBox.information(self, "预览", "预览功能开发中...")

    def _on_generate(self):
        """Handle generate button click."""
        files = self.file_list.get_files()
        if not files:
            QMessageBox.warning(self, "警告", "请先添加文件")
            return

        if not self.pdf_check.isChecked() and not self.epub_check.isChecked():
            QMessageBox.warning(self, "警告", "请至少选择一种输出格式")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if not output_dir:
            return

        title = self.title_input.text() or "Untitled"
        author = self.author_input.text()

        # Create progress dialog
        self.progress_dialog = QProgressDialog("正在生成...", "取消", 0, 0, self)
        self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dialog.setMinimumDuration(0)
        self.progress_dialog.show()

        # Start worker thread
        self.worker = GenerateWorker(
            files=files,
            output_dir=output_dir,
            title=title,
            author=author,
            pdf=self.pdf_check.isChecked(),
            epub=self.epub_check.isChecked(),
        )
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_generate_finished)
        self.worker.error.connect(self._on_generate_error)
        self.worker.start()

    def _on_progress(self, message: str):
        """Handle progress update."""
        if self.progress_dialog:
            self.progress_dialog.setLabelText(message)

    def _on_generate_finished(self, output_dir: str):
        """Handle generation completion."""
        self._close_progress_dialog()
        QMessageBox.information(self, "完成", f"电子书已生成到:\n{output_dir}")

    def _on_generate_error(self, error_msg: str):
        """Handle generation error."""
        self._close_progress_dialog()
        QMessageBox.critical(self, "错误", f"生成失败:\n{error_msg}")

    def _close_progress_dialog(self):
        """Close progress dialog if it exists."""
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None


class DropZone(QLabel):
    """Drag and drop zone for files."""

    files_dropped = pyqtSignal(list)

    def __init__(self):
        """Initialize drop zone."""
        super().__init__()
        self.setText("将文件或文件夹\n拖放到此处\n\n或点击选择文件")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #ccc;
                border-radius: 10px;
                padding: 40px;
                background: #f9f9f9;
                min-height: 150px;
            }
            QLabel:hover {
                border-color: #999;
                background: #f0f0f0;
            }
        """)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet(self.styleSheet().replace("#ccc", "#205EA6"))

    def dragLeaveEvent(self, event):
        """Handle drag leave."""
        self.setStyleSheet(self.styleSheet().replace("#205EA6", "#ccc"))

    def dropEvent(self, event: QDropEvent):
        """Handle file drop."""
        self.setStyleSheet(self.styleSheet().replace("#205EA6", "#ccc"))

        paths = []
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if path.is_file() and path.suffix == ".md":
                paths.append(path)
            elif path.is_dir():
                paths.extend(path.rglob("*.md"))

        if paths:
            self.files_dropped.emit(sorted(paths))

    def mousePressEvent(self, event):
        """Handle click to select files."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择 Markdown 文件",
            "",
            "Markdown Files (*.md);;All Files (*)"
        )
        if files:
            self.files_dropped.emit([Path(f) for f in files])
