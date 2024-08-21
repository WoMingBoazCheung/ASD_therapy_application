"""
File containing classes for the window that allows for displaying the progress
of a single patient.
"""

from matplotlib.backends.backend_qt5agg import FigureCanvas
from matplotlib.figure import Figure

from PyQt6.QtWidgets import QWidget, QVBoxLayout


class ProgressFigure(FigureCanvas):
    """
    Figure for displaying progress for any type of patient data.
    """

    def __init__(self, data: list, data_title: str,
                 width: int = 7, height: int = 5, parent=None):

        self.fig = Figure(figsize=(width, height), dpi=100)
        self.axes = self.fig.subplots()

        self.axes.set_title(data_title)
        self.axes.grid(True)

        self.axes.plot(data)

        super().__init__(self.fig)


class ProgressViewWindow(QWidget):
    """
    Free floating window for viewing the progress of a patient across
    multiple sessions.
    Currently one window is created to display one graph that is specified.
    """

    def __init__(self, data: list, data_title: str):
        super().__init__()

        figure = ProgressFigure(data, data_title)

        layout = QVBoxLayout()
        layout.addWidget(figure)

        self.setLayout(layout)
