"""Markdown to eBook - Main entry point."""
import sys
import multiprocessing
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Markdown to eBook")

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    # Required for multiprocessing to work in PyInstaller bundle
    multiprocessing.freeze_support()
    sys.exit(main())
