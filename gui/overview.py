"""
File containing the class for the overview of a patient, if one is selected
from the patient list.
Displays placeholder message if no patient is selected.
"""

from PyQt6.QtWidgets import (
    QWidget, QGroupBox, QVBoxLayout, QLabel, QStackedLayout,
    QGridLayout
)
from PyQt6.QtCore import Qt

from PyQt6.QtGui import QPalette, QColor


class Color(QWidget):

    def __init__(self, color):
        super(Color, self).__init__()
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(color))
        self.setPalette(palette)


class NoPatientLabel(QWidget):
    """Label in the middle when no patient is selected initially."""

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        layout.addWidget(
            QLabel('Select a patient to begin.'),
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.setLayout(layout)


class PatientOverview(QGridLayout):

    def __init__(self):
        super().__init__()

        pass


class Overview(QGroupBox):
    """
    Widget for the right-hand side of the main interface, displays details
    of a patient along with other functionalities.
    """

    def __init__(self, parent):
        super().__init__('Overview', parent=parent)

        # For this section of the interface, initillay (upon app startup)
        # no patient is selected, thus we display a placeholder label in the
        # center. Upon selection of a patient, this widget should update to
        # display the details of that patient, plus other functionalities.

        self.master_layout = QStackedLayout()
        self.widgets = [
            NoPatientLabel(),
            Color('blue'),
        ]
        for widget in self.widgets:
            self.master_layout.addWidget(widget)  # default index is 0

        self.setLayout(self.master_layout)

    def change_displayed_widget(self):
        """
        Callback function to change the widget displayed at the front of the
        stacked layout.
        """
        current_index = self.master_layout.currentIndex()
        next_index = (current_index + 1) % len(self.widgets)
        self.master_layout.setCurrentIndex(next_index)
