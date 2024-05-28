"""
Functions for preprocessing the audio recording of a therapy session,
transforming it into a word-by-word diarized transcription from which
different metrics can be obtained.
"""

from .diarize import *
from .transcribe import *


def proprocess_recording(file_path: str):
    """
    Preprocesses the audio recording of a therapy session into
    a word-by-word diarized transcription.

    @param file_path : file path to recording (can be relative or absolute)
                       also must be of .wav format, since diarization library
                       only supports .wav
    @return
    """

    pass
