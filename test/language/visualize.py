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

    num_speakers = p_result['num_speakers']
    p_words = p_result['words']
    # p_segments = p_result['segments']

    # words = []

    fig, ax = plt.subplot()  # subplots(2, 1) for later
    ax.eventplot()
    # ax.set(...)

    plt.show()
