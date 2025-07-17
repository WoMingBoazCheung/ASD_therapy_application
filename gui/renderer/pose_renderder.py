import random
import pandas as pd
from PyQt6.QtWidgets import QWidget, QPushButton, QVBoxLayout
from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import Qt, QTimer, QSize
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

class PoseDrawingWidget(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.setMinimumSize(400, 300)
        
        if df.empty:
            self.frames = []
            self.data_width = 0
            self.data_height = 0
            return

        self.person_ids = df["person_id"].unique()
        self.color_map = generate_color_map(self.person_ids)
        print("Color map for patient IDs:", {pid: self.color_map[pid].name() for pid in self.person_ids})

        self.frames, self.data_width, self.data_height = self.prepare_frames(df)
        self.frame_index = 0

        if not self.frames:
            return
            
    def sizeHint(self):
        return QSize(800, 600)

    def prepare_frames(self, df):
        """Group by frame_number, then person_id, and store keypoints."""
        frames = []
        max_x, max_y = 0, 0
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
                        max_x = max(max_x, x)
                        max_y = max(max_y, y)
                people[person_id] = keypoints
            frames.append(people)
        return frames, max_x, max_y

    def set_frame(self, frame_index):
        self.frame_index = frame_index
        self.update()

    def paintEvent(self, event):
        if not hasattr(self, 'frames') or not self.frames:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), Qt.GlobalColor.black)

        if self.data_width == 0 or self.data_height == 0:
            return

        widget_size = self.size()
        scale_x = widget_size.width() / self.data_width
        scale_y = widget_size.height() / self.data_height
        scale = min(scale_x, scale_y) * 0.9  # 0.9 to add some padding

        painter.save()
        painter.translate(widget_size.width() / 2, widget_size.height() / 2)
        painter.scale(scale, scale)
        painter.translate(-self.data_width / 2, -self.data_height / 2)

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
        
        painter.restore()

class PoseRenderer(QWidget):
    def __init__(self, df: pd.DataFrame):
        super().__init__()
        self.setWindowTitle("Stickman Viewer - Multiple People")
        
        self.drawing_widget = PoseDrawingWidget(df)
        
        self.play_pause_button = QPushButton("Play")
        self.play_pause_button.clicked.connect(self.toggle_play_pause)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)
        
        layout = QVBoxLayout()
        layout.addWidget(self.drawing_widget)
        layout.addWidget(self.play_pause_button)
        self.setLayout(layout)

    def next_frame(self):
        if not self.drawing_widget.frames:
            return
        frame_index = (self.drawing_widget.frame_index + 1) % len(self.drawing_widget.frames)
        self.drawing_widget.set_frame(frame_index)

    def toggle_play_pause(self):
        if self.timer.isActive():
            self.timer.stop()
            self.play_pause_button.setText("Play")
        else:
            self.timer.start(33)
            self.play_pause_button.setText("Pause")


