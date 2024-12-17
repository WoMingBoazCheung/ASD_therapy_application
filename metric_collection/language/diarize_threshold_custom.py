"""
This is a custom diarization algorithm which modifies the one described in the paper in order
to improve diarization accuracy during non-silent speech segments. This uses a deep neural network
to filter the audio file and thresholding to get non-silent intervals, and intersects this with
a simplified diarization to get an overall accurate diarization. This custom model is the subject
of the report "Improving Child-Adult Speaker Diarization During Non-Silent Segments"

Functions for diarizing the audio recording of a therapy session.
"""

from metric_collection.helpers import to_ms, timed
from metric_collection.language.diarize_improved import diarize_recording as dir_rec
import torch
import tempfile
from pydub import AudioSegment
from pathlib import Path, WindowsPath
import librosa
import soundfile as sf
from df.enhance import enhance, init_df, load_audio, save_audio
import numpy as np

# Note that custom type definitions require Python 3.12 or above.
type Diarization = list[tuple[int, int, str]]
type Speakers = set[str]
SAMPLE_RATE = 48000

def get_simpler_diarization_list(diarization):
    """
    Converts a diarization list into a form in which there is a speaker speaking at every moment
    :param diarization:
    :return:
    """
    sorted_lst = diarization
    new_list = []
    prev = ""
    start_time = 0

    prev_end = 0

    # Making the intervals fill up the entire time interval
    for i in sorted_lst:
        if prev != "" and i[2] != prev:
            middle = prev_end + int((i[0] - prev_end)/2)
            new_list.append((start_time, middle, prev))
            start_time = middle
            prev = i[2]
            prev_end = i[1]
        else:
            prev_end = i[1]
            prev = i[2]
    new_list.append((start_time, prev_end, prev))
    return new_list

def get_intersection(first_list, intersect_list):
    """
    Getting the intersection of intervals in the first list and the intersect list
    :param first_list:
    :param intersect_list:
    :return:
    """
    first_list_counter = 0
    intersect_list_counter = 0
    overlap_intervals = []

    # Only take the intervals which overlap
    while first_list_counter < len(first_list) and intersect_list_counter < len(intersect_list):
        real_interval_start, real_interval_end, real_speaker = first_list[first_list_counter]
        predicted_interval_start, predicted_interval_end = intersect_list[intersect_list_counter]

        if real_interval_end < predicted_interval_end or intersect_list_counter >= len(intersect_list) - 1:
            first_list_counter += 1
        else:
            intersect_list_counter += 1

        if ((real_interval_start <= predicted_interval_start < real_interval_end) or
                (predicted_interval_start <= real_interval_start < predicted_interval_end)):
            overlap_intervals.append((max(predicted_interval_start,real_interval_start),min(predicted_interval_end,real_interval_end),real_speaker))
    return overlap_intervals

# https://stackoverflow.com/questions/58054927/python-how-to-separate-out-noise-from-human-speech-in-audio-file
# We must make sure the audio is resampled to 48000 kHz
def re_sample_audio(audio_path, sr):
    print("Resampling audio")
    audio, _ = librosa.load(audio_path, sr=16000)
    audio_resampled = librosa.resample(audio, target_sr=sr, orig_sr=16000)
    sf.write(audio_path, audio_resampled, 48000)
    print("Resampling done")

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
    simpler_dz_list = get_simpler_diarization_list(dz_list)
    if isinstance(file_path, WindowsPath):
        file_path = file_path.__str__()


    # Step 3: Export the new audio clip as a new file in a temporary directory
    # and diarize & transcribe it, saving the results
    # (Note: "with" does not create new scope, and the temp directory is
    # cleared after the "with" block.)
    if ".mp3" in file_path:
        session_recording = AudioSegment.from_mp3(file_path)
    elif ".wav" in file_path:
        session_recording = AudioSegment.from_wav(file_path)
    else:
        print("diarization does not support this file type")
        exit(1)

    with tempfile.TemporaryDirectory() as tempdir_name:
        temp_path = Path(tempdir_name) / 'temp.wav'  # should work on Windows?
        session_recording.export(temp_path, format='wav')

        # Load the default model
        model, df_state, _ = init_df()

        audio, _ = load_audio(temp_path, sr=df_state.sr())

    chuck_size = 60 * SAMPLE_RATE
    audio_chunks = torch.split(audio, chuck_size,dim=1)
    audio_chucks_enchanced = []
    for audio in audio_chunks:
        enhanced = enhance(model, df_state, audio)
        audio_chucks_enchanced.append(enhanced)
    enhanced = torch.cat(audio_chucks_enchanced, dim=1)

    with tempfile.TemporaryDirectory() as tempdir_name:
        temp_path = Path(tempdir_name) / 'temp.wav'
        save_audio(temp_path, enhanced, df_state.sr())
        FRAME_LENGTH = 2048
        HOP_LENGTH = 512

        sound, sr = librosa.load(temp_path, sr=None)

        clip_rms = librosa.feature.rms(y=sound,
                                       frame_length=FRAME_LENGTH,
                                       hop_length=HOP_LENGTH)
        # THE THRESHOLD IS A HYPERPARAMETER
        filtered_clip_rms = np.where(clip_rms > 0.001, 1, 0).squeeze()
        i = 0

        non_zero_indices = np.nonzero(filtered_clip_rms)[0]
        intervals_before_processing = []
        start_interval = -1
        end_interval = -1

        # THIS GAP VALUE IS ALSO A HYPERPARAMETER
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


    sorted_dz_list = get_intersection(simpler_dz_list, processed_intervals)

    return sorted_dz_list, len(speakers), speakers