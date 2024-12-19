"""
This is a custom diarization algorithm which modifies the one described in the paper in order
to improve diarization accuracy during non-silent speech segments. However, this diarization
model has no significant accuracy changes compared to the paper's model, therefore, this model
is basically unused. Note: It uses a voice activity detection software to detect silences in
the audio file.
Functions for diarizing the audio recording of a therapy session.
"""

from metric_collection.helpers import timed
from metric_collection.language.diarize_improved import diarize_recording as dir_rec
import torch

# Note that custom type definitions require Python 3.12 or above.
type Diarization = list[tuple[int, int, str]]
type Speakers = set[str]
SAMPLE_RATE = 16000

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

    # Using a voice activation detector to get a set of timestamps where there are voices
    model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad', model='silero_vad')
    (get_speech_timestamps, _, read_audio, _, _) = utils
    wav = read_audio(file_path)
    speech_timestamps = get_speech_timestamps(
        wav,
        model,
        sampling_rate=SAMPLE_RATE,
        return_seconds=False,  # Return speech timestamps in seconds (default is samples)
        min_speech_duration_ms=100,
        threshold=0.20,
        speech_pad_ms=10
    )
    # Formatting timestamps
    detected = [(round(x['start']/SAMPLE_RATE * 100)*10, round(x['end']/SAMPLE_RATE * 100) * 10) for x  in speech_timestamps]

    # Intersecting the voice activation intervals with the diarization intervals
    sorted_dz_list = get_intersection(simpler_dz_list, detected)

    return sorted_dz_list, len(speakers), speakers