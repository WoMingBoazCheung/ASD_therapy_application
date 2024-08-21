"""
Main entry point for the application.
"""

from PyQt6.QtWidgets import QApplication
from gui.main_window import MainWindow

APP_VERSION = '0.1.0'


def main():
    """
    Application entry point, does not take parameters now (subject to change).
    """
    # This creates the application (NOT the window), contains the event loop.
    # Note that [] means that the application does not take command line
    # arguments, put sys.argv instead if command line arguments are needed.
    app = QApplication([])

    # A top-level widget as a window (all top level widges are windows),
    # but we need to run the show() method to display the window, since windows
    # without parent widgets (such as this one) are invisible by default.
    # Note: The app will exit by default when the last window is closed.
    window = MainWindow(APP_VERSION)
    window.show()

    # Starts the event loop of the application:
    app.exec()


if __name__ == '__main__':
    main()
