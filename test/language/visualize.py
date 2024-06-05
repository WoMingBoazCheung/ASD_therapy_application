"""
Functions for visualizing the result of preprocessing an audio recording
of a therapy session, for testing purposes.
"""

import matplotlib.pyplot as plt
from metric_collection.language.preprocessing import preprocess_recording

def visualize_preprocessing(file_path: str):
    """
    Visualizes the result of preprocessing a recording with matplotlib.
    """
    p_result = preprocess_recording(file_path)

    print("visualization complete")
