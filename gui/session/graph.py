"""
File containing classes for the matplotlib graph widgets for displaying data
for one session.
"""

from matplotlib.backends.backend_qt5agg import FigureCanvas
from matplotlib.figure import Figure

from metric_collection.behavior.preprocessing import preprocess_video
from metric_collection.language.preprocessing import PResults


class AudioTimelineFigure(FigureCanvas):
    """
    Figure for displaying the audio timeline of patient verbal utterances
    in a session.
    This works by plotting the verbal segments of the patient transcribed
    into a timeline graph.
    !!! Also, currently only supports one therapist and one patient.
    """

    def __init__(self, data: PResults,
                 width: int = 7, height: int = 5, parent=None):
        
        if not data or 'patients' not in data or 'segments' not in data:
            # Create figure with empty data message
            self.fig = Figure(figsize=(width, height), dpi=100)
            self.axes = self.fig.subplots()
            self.axes.text(0.5, 0.5, 'No audio data available\nfor this session', 
                          ha='center', va='center', transform=self.axes.transAxes, 
                          fontsize=12, color='gray')
            self.axes.set_xlim(0, 1)
            self.axes.set_ylim(0, 1)
            self.axes.set_title('Verbal Timeline Graph of Therapy Session')
            super().__init__(self.fig)
            return

        p_patients = data['patients']
        p_segments = data['segments']

        # List of (start time, duration) tuples of segments (in secs):
        patient_segments = [
            (e[0] / 1000, (e[1] - e[0]) / 1000)  # conversion ms to sec
            for e in p_segments if e[3] in p_patients
        ]
        therapist_segments = [
            (e[0] / 1000, (e[1] - e[0]) / 1000)  # conversion ms to sec
            for e in p_segments if e[3] not in p_patients
        ]

        self.fig = Figure(figsize=(width, height), dpi=100)
        self.axes = self.fig.subplots()
        self.axes.grid(True)

        self.axes.set_title('Verbal Timeline Graph of Therapy Session')

        self.axes.broken_barh(
            patient_segments, (11, 9), facecolors='tab:blue'
        )
        self.axes.broken_barh(
            therapist_segments, (21, 9), facecolors='tab:green'
        )

        # self.axes.set_xlim(0, data['session_time'] + 10)  # (sec)
        self.axes.set_ylim(5, 35)

        self.axes.set_xlabel('Time of Therapy Session (sec)')
        self.axes.set_yticks([15, 25], labels=['Patient', 'Therapist'])

        super().__init__(self.fig)
