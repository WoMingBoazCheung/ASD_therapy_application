"""
This is a custom diarization algorithm which modifies the one described in the paper in order
to improve diarization accuracy during non-silent speech segments. This uses a deep neural network
to filter the audio file and thresholding to get non-silent intervals, and intersects this with
a simplified diarization to get an overall accurate diarization. This custom model is the subject
of the report "Improving Child-Adult Speaker Diarization During Non-Silent Segments"

Functions for diarizing the audio recording of a therapy session.
"""

from metric_collection.helpers import timed
from metric_collection.language.diarize_improved import diarize_recording as dir_rec
from metric_collection.language.diarize_custom import get_simpler_diarization_list, get_intersection
import torch
import tempfile
from pydub import AudioSegment
from pathlib import Path, WindowsPath
import librosa
from df.enhance import enhance, init_df, load_audio, save_audio
import numpy as np

# Note that custom type definitions require Python 3.12 or above.
type Diarization = list[tuple[int, int, str]]
type Speakers = set[str]
SAMPLE_RATE = 48000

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
    dz_list, speakers_len, speakers = dir_rec(file_path, num_speakers)
    dz_list = sorted(dz_list, key=lambda x:int(x[0]))

    # Extending the diarization intervals
    simpler_dz_list = get_simpler_diarization_list(dz_list)
    
    if isinstance(file_path, WindowsPath):
        file_path = file_path.__str__()
    else:
        file_path = str(file_path)
        
    # Checking the file type
    if ".mp3" in file_path:
        session_recording = AudioSegment.from_mp3(file_path)
    elif ".wav" in file_path:
        session_recording = AudioSegment.from_wav(file_path)
    else:
        print("diarization does not support this file type")
        exit(1)

    # Exporting the new audio clip as a new file in a temporary directory
    # to run the deep neural network noise suppressor on it
    with tempfile.TemporaryDirectory() as tempdir_name:
        temp_path = Path(tempdir_name) / 'temp.wav'  # should work on Windows?
        session_recording.export(temp_path, format='wav')

        # Load the default model
        model, df_state, _ = init_df()

        audio, _ = load_audio(temp_path, sr=df_state.sr())

    # We have to process the audio in chunks in order to avoid CUDA out of memory errors
    chuck_size = 60 * SAMPLE_RATE
    audio_chunks = torch.split(audio, chuck_size,dim=1)
    audio_chucks_enchanced = []
    for audio in audio_chunks:
        enhanced = enhance(model, df_state, audio)
        audio_chucks_enchanced.append(enhanced)
    enhanced = torch.cat(audio_chucks_enchanced, dim=1)

    # We process the audio manually to create voice activity intervals
    with tempfile.TemporaryDirectory() as tempdir_name:
        temp_path = Path(tempdir_name) / 'temp.wav'
        save_audio(temp_path, enhanced, df_state.sr())
        FRAME_LENGTH = 2048
        HOP_LENGTH = 512

        sound, sr = librosa.load(temp_path, sr=None)

        # We use rms as a measure of volume
        clip_rms = librosa.feature.rms(y=sound,
                                       frame_length=FRAME_LENGTH,
                                       hop_length=HOP_LENGTH)
        # We remove near silent portions of the audio (note that the value in which we
        # use for thresholding is a hyperparameter and was chosen empirically)
        filtered_clip_rms = np.where(clip_rms > 0.001, 1, 0).squeeze()

        non_zero_indices = np.nonzero(filtered_clip_rms)[0]
        intervals_before_processing = []
        start_interval = -1
        end_interval = -1

        # We create intervals and use a gap value to determine when an interval ends
        # (note that the gap value is a hyperparameter and was chosen empirically)
        gap = 150
        for value in non_zero_indices:
            if start_interval == -1:
                start_interval = value
                end_interval = start_interval
            else:
                if value - end_interval > gap:
                    if end_interval == start_interval:
                        start_interval = value
                        end_interval = start_interval
                    else:
                        intervals_before_processing.append((start_interval,end_interval))
                        start_interval = value
                        end_interval = start_interval
                else:
                    end_interval = value
        if start_interval != end_interval and start_interval != -1 and end_interval != -1:
            intervals_before_processing.append((start_interval,end_interval))
        processed_intervals = [(round((x*HOP_LENGTH)/SAMPLE_RATE*100)*10,round((y * HOP_LENGTH)/SAMPLE_RATE*100)*10) for (x,y) in intervals_before_processing]

    # Intersecting the voice activation intervals with the diarization intervals
    sorted_dz_list = get_intersection(simpler_dz_list, processed_intervals)

    return sorted_dz_list, len(speakers), speakers