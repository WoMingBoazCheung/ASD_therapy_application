import random
import sys
import pandas as pd
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import Qt, QTimer
from metric_collection.body_language.utils import KEYPOINT_NAMES

SKELETON = [
    ("Nose", "Neck"),
    ("Neck", "RShoulder"), ("RShoulder", "RElbow"), ("RElbow", "RWrist"),
    ("Neck", "LShoulder"), ("LShoulder", "LElbow"), ("LElbow", "LWrist"),
    ("Neck", "MidHip"),
    ("MidHip", "RHip"), ("RHip", "RKnee"), ("RKnee", "RAnkle"),
    ("MidHip", "LHip"), ("LHip", "LKnee"), ("LKnee", "LAnkle"),
    ("Nose", "REye"), ("REye", "REar"),
    ("Nose", "LEye"), ("LEye", "LEar"),
    ("LAnkle", "LBigToe"), ("LAnkle", "LSmallToe"), ("LAnkle", "LHeel"),
    ("RAnkle", "RBigToe"), ("RAnkle", "RSmallToe"), ("RAnkle", "RHeel")
]

def generate_color_map(person_ids):
    """Assigns a unique color to each person_id."""
    color_map = {}
    random.seed(42)
    for pid in person_ids:
        color = QColor.fromHsv(random.randint(0, 359), 255, 200)
        color_map[pid] = color
    return color_map

class PoseRenderer(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.setWindowTitle("Stickman Viewer - Multiple People")
        self.setGeometry(100, 100, 800, 600)

        self.person_ids = df["person_id"].unique()
        self.color_map = generate_color_map(self.person_ids)

        self.frames = self.prepare_frames(df)
        self.frame_index = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.next_frame)
        self.timer.start(33)  # ~30 FPS

    def prepare_frames(self, df):
        """Group by frame_number, then person_id, and store keypoints."""
        frames = []
        for frame_num, frame_group in df.groupby("frame_number"):
            people = {}
            for person_id, person_group in frame_group.groupby("person_id"):
                row = person_group.iloc[0]
                keypoints = {}
                for name in KEYPOINT_NAMES:
                    if row.get(f"{name}_valid", 0):
                        x = row[f"{name}_x"]
                        y = row[f"{name}_y"]
                        keypoints[name] = (x, y)
                people[person_id] = keypoints
            frames.append(people)
        return frames

    def next_frame(self):
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        pen = QPen(Qt.GlobalColor.green, 3)
        painter.setPen(pen)

        people = self.frames[self.frame_index]
        for person_id, keypoints in people.items():
            color = self.color_map.get(person_id, Qt.GlobalColor.green)
            pen = QPen(color, 3)
            painter.setPen(pen)

            for a, b in SKELETON:
                if a in keypoints and b in keypoints:
                    x1, y1 = keypoints[a]
                    x2, y2 = keypoints[b]
                    painter.drawLine(int(x1), int(y1), int(x2), int(y2))

