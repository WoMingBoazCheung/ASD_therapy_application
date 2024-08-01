"""
Functions for diarizing the audio recording of a therapy session.
"""

from pyannote.audio import Pipeline

from ..helpers import to_ms, timed

# NOTE: In order to use Pyannote-Audio's pretrained diarization model,
# we would have to go on the HuggingFace AI model marketplace and
# agree to a set of terms and conditions and provide contact info,
# even though the model itself is free. This might be considered
# a bit of hindrance to the independence of the software.
DIARIZATION_MODEL_NAME = 'pyannote/speaker-diarization-3.1'
PYANNOTE_AUDIO_AUTH_TOKEN = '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'


# Note that custom type definitions require Python 3.12 or above.
type Diarization = list[tuple[int, int, str]]
type Speakers = set[str]


@timed
def diarize_recording(file_path: str,
                      num_speakers: int) -> tuple[Diarization, int, Speakers]:
    """
    Performs diarization on the audio file given (.wav format mandatory).
    Currently diarizes using a very basic pretrained model, but note that
    we are also able to use pyannote.audio to train our own model instead.

    @param file_path : file path to recording (needs to be a .wav file)
    @param num_speakers : total # of speakers present in the recording
    @return a tuple containing:
            - list of tuples denoting audio segments extracted, in the form of:
                (start time in ms, end time in ms, speaker name)
            - the total number of speakers detected
            - the set of speakers detected (names)
    """
    pl = Pipeline.from_pretrained(DIARIZATION_MODEL_NAME,
                                  use_auth_token=PYANNOTE_AUDIO_AUTH_TOKEN)
    diarization = pl(file_path, num_speakers=num_speakers)  # may need min-max?

    dz_list = []
    speakers = set()  # used for accumulating the total number of speakers

    for turn, _, speaker in diarization.itertracks(yield_label=True):
        dz_list.append(
            (to_ms(turn.start), to_ms(turn.end), speaker)
        )
        speakers.add(speaker)

    # print(*dz_list[:10], sep='\n')
    return dz_list, len(speakers), speakers
