"""
Functions for preprocessing the audio recording of a therapy session,
transforming it into a word-by-word diarized transcription from which
different metrics can be obtained.
"""

from .diarize import diarize_recording
from .transcribe import transcribe_recording, get_timestamped_words


def preprocess_recording(file_path: str) -> list[tuple[int, int, str, str]]:
    """
    Preprocesses the audio recording of a therapy session into
    a word-by-word diarized transcription for metric extrapolation.

    @param file_path : file path to recording (can be relative or absolute)
                       also must be of .wav format, since diarization library
                       only supports .wav files
    @return a list of tuples, each describing one transcribed word, like so:
            (start time in ms, end time in ms, word, speaker)
    """

    diarized_segments = diarize_recording(file_path)

    # TODO: The user should be able to choose the model used (and thus the
    # precision of the transcription) in the future.
    transcription = transcribe_recording(file_path)
    timestamped_words = get_timestamped_words(transcription)

    # ALSO TODO: Error handling!!! (for all the above steps + file path check)

    diarized_transcription = []
    for word in timestamped_words:
        word_start = word[0]
        word_end = word[1]
        word_text = word[2]

        for segment in diarized_segments:
            segment_start = segment[0]
            segment_end = segment[1]
            segment_speaker = segment[2]

            # Criterion: the segment and the word are not completely disjoint
            if not (segment_end < word_start or segment_start > word_end):
                diarized_transcription.append(
                    (word_start, word_end, word_text, segment_speaker)
                )
                break  # greedy approach, may need fine-tuning

    return diarized_transcription
