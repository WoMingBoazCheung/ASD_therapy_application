"""
This is an adaption of the diarization model from the paper. No significant changes
have been made from the model described in the paper to this implementation.

Functions for diarizing the audio recording of a therapy session.
"""
from .child_adult_diarization.whisper_modeling.scripts.convert_output import majority_filter, get_timestamps
from metric_collection.helpers import to_ms, timed

from .child_adult_diarization.whisper_modeling.models.whisper import WhisperWrapper
from .child_adult_diarization.whisper_modeling import models
import importlib.resources as resources
import torch
import numpy as np
from subprocess import CalledProcessError, run

# NOTE: In order to use Pyannote-Audio's pretrained diarization model,
# we would have to go on the HuggingFace AI model marketplace and
# agree to a set of terms and conditions and provide contact info,
# even though the model itself is free. This might be considered
# a bit of hindrance to the independence of the software.
DIARIZATION_MODEL_NAME = 'pyannote/speaker-diarization-3.1'
PYANNOTE_AUDIO_AUTH_TOKEN = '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'
DEFAULT_WHISPER_DIARIZE_MODEL_PATH = "whisper-base_rank8_pretrained_50k.pt"

# Note that custom type definitions require Python 3.12 or above.
type Diarization = list[tuple[int, int, str]]
type Speakers = set[str]
SAMPLE_RATE = 16000

# Taken from OpenAI's whisper repository
def load_audio(file: str, sr: int = SAMPLE_RATE):
    """
    Open an audio file and read as mono waveform, resampling as necessary

    Parameters
    ----------
    file: str
        The audio file to open

    sr: int
        The sample rate to resample the audio if necessary

    Returns
    -------
    A NumPy array containing the audio waveform, in float32 dtype.
    """

    # This launches a subprocess to decode audio while down-mixing
    # and resampling as necessary.  Requires the ffmpeg CLI in PATH.
    # fmt: off
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-threads", "0",
        "-i", file,
        "-f", "s16le",
        "-ac", "1",
        "-acodec", "pcm_s16le",
        "-ar", str(sr),
        "-filter:a" , "dynaudnorm=p=0.9:s=30:g=3",
        "-"
    ]
    # fmt: on
    try:
        out = run(cmd, capture_output=True, check=True).stdout
    except CalledProcessError as e:
        raise RuntimeError(f"Failed to load audio: {e.stderr.decode()}") from e

    return np.frombuffer(out, np.int16).flatten().astype(np.float32) / 32768.0
def get_simpler_csv(file):
    sorted_lst = file
    new_list = []
    prev = ""
    start_time = 0

    for i in sorted_lst:
        if prev != "" and i[2] != prev:
            new_list.append((start_time, i[0], prev))
            start_time = i[0]
            prev = i[2]
        else:
            prev = i[2]
    return new_list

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
    audio = load_audio(file_path)
    audio = torch.from_numpy(audio)
    audio = audio.unsqueeze(0)
    model = WhisperWrapper()
    model.backbone_model.encoder.embed_positions = model.backbone_model.encoder.embed_positions.from_pretrained(
        model.embed_positions[:500])
    model_resource_dir = resources.files(models)
    model_path = model_resource_dir / DEFAULT_WHISPER_DIARIZE_MODEL_PATH
    model.load_state_dict(torch.load(model_path))
    model.cuda()

    output = model.forward_eval(audio)
    filtered_output = majority_filter(output)
    timestamps = get_timestamps(filtered_output)

    dz_list = []
    speakers = set()  # used for accumulating the total number of speakers

    number_map = {0:"child", 1:"adult", 2:"overlap"}
    for q in range(len(timestamps)):
        for i in timestamps[q]:
            start_time = i[0]
            end_time = i[1]
            speaker = number_map[q]
            dz_list.append((start_time, end_time, speaker))
            speakers.add(speaker)
    sorted_dz_list = sorted(dz_list, key=lambda x:int(x[0]))
    return sorted_dz_list, len(speakers), speakers