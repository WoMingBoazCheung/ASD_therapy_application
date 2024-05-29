"""
Functions for diarizing the audio recording of a therapy session.
"""

from pyannote.audio import Pipeline
from .helpers import to_ms, timed

# NOTE: In order to use Pyannote-Audio's pretrained diarization model,
# we would have to go on the HuggingFace AI model marketplace and
# agree to a set of terms and conditions and provide contact info,
# even though the model itself is free. This might be considered
# a bit of hindrance to the independence of the software.
DIARIZATION_MODEL_NAME = 'pyannote/speaker-diarization-3.1'
PYANNOTE_AUDIO_AUTH_TOKEN = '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'


@timed
def diarize_recording(file_path: str) -> list[tuple[int, int, str]]:
    """
    Performs diarization on the audio file given (.wav format mandatory).
    Currently diarizes using a very basic pretrained model, but note that
    we are also able to use pyannote.audio to train our own model instead.

    @param file_path file path to recording (needs to be a .wav file)
    @return list of tuples denoting audio segments extracted, in the form of
            (start time in ms, end time in ms, speaker name)
    """
    # TODO: Error checking & handling

    pl = Pipeline.from_pretrained(DIARIZATION_MODEL_NAME,
                                  use_auth_token=PYANNOTE_AUDIO_AUTH_TOKEN)
    diarization = pl(file_path)

    dz_list = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        dz_list.append(
            (to_ms(turn.start), to_ms(turn.end), speaker)
        )

    # print(*dz_list[:10], sep='\n')
    return dz_list
