"""
Functions for transcribing the audio recording of a therapy session.
"""

import whisper_timestamped as wsp
import string

from ..helpers import to_ms, timed

# WHISPER_MODEL = 'small'  # Available models: tiny, base, small, medium, large
# WHISPER_DEVICE = 'cpu'


type TWords = list[tuple[int, int, str]]     # timestamped words
type TSegments = list[tuple[int, int, str]]  # timestamped segments
type Transcription = dict  # looks useless, but necessary for type checking


# NOTE: Default model here is arbitrary.
@timed
def transcribe_recording(file_path: str, model_name: str = 'medium',
                         device: str = 'cpu') -> Transcription:
    """
    Performs word-by-word transcription on the audio file given
    (.wav format mandatory, because diazrization only works with .wav files).
    Note that different models may have different hardware performance
    requirements.

    @param file_path : file path to recording (can be relative or absolute)
    @param model_name : name of the AI model to be used, built in ones are:
                        tiny, base, small, medium, large; or can be a path
                        to a local model or an online model on HuggingFace
    @param device : the device to run the transcription algorithm on, can
                    be the CPU or the GPU
    @return transcription result, which is a JSON-like dictionary
    """
    audio = wsp.load_audio(file_path)
    model = wsp.load_model(model_name, device=device)
    # TODO: In the future, the models should be decided by the user
    # (e.g. transcription precision), and the device should be GPU whenever
    # possible, and then CPU if no GPU device is available.

    # Transcription is a JSON-like dictionary that needs to be parsed.
    # (To use default whisper parameters, add the following parameters:
    #     beam_size=5, best_of=5, temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0))
    transcription = wsp.transcribe(model, audio)
    print(get_transcribed_text(transcription))
    return transcription


def get_transcribed_text(transcription: Transcription) -> str:
    """
    Parses the result of a whisper_timestamped transcription and returns
    the full transcribed text as a single string (including punctuation).

    @param transcription : a transcription returned by transcribe_recording
    @return the full transcribed text as a string
    """

    return transcription['text'][1:]


def get_timestamped_words(transcription: Transcription, remove_punctuation=True) -> TWords:
    """
    Parses the result of a whisper_timestamped transcription and returns
    a list of all the individual words transcribed, in order, with timestamps
    attached to each word.

    @param transcription : a transcription returned by transcribe_recording
    @param remove_punctuation : option to remove punctuation
    @return a list of tuples, each describing one transcribed word, like so:
            (start time in ms, end time in ms, word)
    """

    segments = transcription['segments']

    timestamped_words = []
    for segment in segments:
        words = segment['words']
        for word in words:
            # We must remove any punctuation attached, and make it lower-cased:
            if remove_punctuation:
                translation_table = str.maketrans('', '', string.punctuation)
                word_pure = word['text'].translate(translation_table).lower()

                timestamped_words.append(
                    (to_ms(word['start']), to_ms(word['end']), word_pure)
                )
            else:
                timestamped_words.append(
                    (to_ms(word['start']), to_ms(word['end']), word)
                )

    return timestamped_words


def get_timestamped_segments(transcription: Transcription) -> TSegments:
    """
    Parses the result of a whisper_timestamped transcription and returns
    a list of all the segments (may or may not be full sentences) transcribed,
    in order, with timestamps attached to each segment.

    @param transcription : a transcription returned by transcribe_recording
    @return a list of tuples, each describing one transcribed word, like so:
            (start time in ms, end time in ms, segment)
    """
    segments = transcription['segments']

    timestamped_segments = []
    for segment in segments:
        # Removing the extra space character at the front:
        text_pure = segment['text'][1:]

        timestamped_segments.append(
            (to_ms(segment['start']), to_ms(segment['end']), text_pure)
        )

    return timestamped_segments
