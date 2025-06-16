import sys
import pandas as pd
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPainter, QPen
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


class PoseRenderer(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.setWindowTitle("OpenPose Stickman Player")
        self.setGeometry(100, 100, 800, 600)

        self.frames = self.prepare_frames(df)
        self.frame_index = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.next_frame)
        self.timer.start(33)  # ~30 FPS

    def prepare_frames(self, df):
        grouped = df.groupby("frame_number")
        frames = []

        for _, group in grouped:
            keypoints = {}
            for name in KEYPOINT_NAMES:
                if f"{name}_valid" in group.columns:
                    row = group.iloc[0]
                    valid = row[f"{name}_valid"]
                    if valid:
                        keypoints[name] = (row[f"{name}_x"], row[f"{name}_y"])
            frames.append(keypoints)

        return frames

    def next_frame(self):
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        pen = QPen(Qt.GlobalColor.green, 3)
        painter.setPen(pen)

        keypoints = self.frames[self.frame_index]
        for a, b in SKELETON:
            if a in keypoints and b in keypoints:
                x1, y1 = keypoints[a]
                x2, y2 = keypoints[b]
                painter.drawLine(int(x1), int(y1), int(x2), int(y2))

