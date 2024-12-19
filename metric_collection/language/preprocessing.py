"""
Functions for preprocessing the audio recording of a therapy session,
transforming it into a word-by-word diarized transcription from which
different metrics can be obtained.
"""

import tempfile
from pathlib import Path
from pydub import AudioSegment

from .constants import USE_IMPROVED_DIARIZATION

if USE_IMPROVED_DIARIZATION:
    from .diarize_threshold_custom import diarize_recording, Diarization, Speakers
else:
    from .diarize import diarize_recording, Diarization, Speakers

from .transcribe import transcribe_recording, \
                        get_timestamped_words, get_timestamped_segments, \
                        TWords, TSegments
from ..helpers import to_sec


type DWords = list[tuple[int, int, str, str]]     # diarized words
type DSegments = list[tuple[int, int, str, str]]  # diarized segments

# Type alias for the result of preprocessing:
type PResults = dict[str, DWords | DSegments | Speakers | int]


def preprocess_recording(file_path: str, therapist_inputs: list[str],
                         num_participants: int) -> PResults:
    """
    Preprocesses the audio recording of a therapy session into:
      - a word-by-word diarized transcription
      - a segment-by-segment diarized transcription
    for metric extrapolation, also identifies therapists' and patients' voices
    given that all participating therapists (& parents) provide a sample of
    their own voices beforehand.

    @param file_path : file path to recording (can be relative or absolute)
                       also must be of .wav format, since diarization library
                       only supports .wav files
    @param therapist_inputs : the audio recordings given by the therapist(s)
                              to identify them & distinguish them from patients
                              (also must be value .wav files)
                              (assume that this is non-empty)
    @param num_participants : the number of participants in this session
                              (therapists + patients)
    @return a dicitonary containing the following data:
            - 'words': a list of tuples, each describing one transcribed word:
                (start time in ms, end time in ms, word, speaker)
            - 'segments': a list of tuples, each describing one segment (which
                        can be a full sentence, or part of a sentence):
                (start time in ms, end time in ms, segement text, speaker)
            - 'num_speakers': the total number of speakers in the recording
            - 'speakers': a set of speakers detected during diarization
            - 'therapists': a set of all therapists inferred
            - 'patients': a set of all the patients inferred
            - 'session_time': total time of session in seconds (not ms)
    """
    # Step 1: Process therapist inputs and obtain metadata for recovery later
    if not USE_IMPROVED_DIARIZATION:
        therapist_clips = [AudioSegment.from_wav(f) for f in therapist_inputs]
        t_clip_lengths = [len(clip) for clip in therapist_clips]  # lengths in ms
        total_t_length = sum(t_clip_lengths)

    # Step 2: Process session recording, attaching therapist inputs at the
    # front to make a new file for the diarization algorithm to use CURRENTLY DISABLED BECAUSE NEW ALGORITHM DOESNT NEED THIS
    session_recording = AudioSegment.from_wav(file_path)
    session_length = len(session_recording)  # session total time (ms)

    stiched_audio = AudioSegment.empty()
    if not USE_IMPROVED_DIARIZATION:
        for clip in therapist_clips:
            stiched_audio = stiched_audio.append(clip, crossfade=0)

        gap = AudioSegment.silent(duration=2000)
        stiched_audio = stiched_audio.append(gap, crossfade=0)

    stiched_audio = stiched_audio.append(session_recording, crossfade=0)

    # Step 3: Export the new audio clip as a new file in a temporary directory
    # and diarize & transcribe it, saving the results
    # (Note: "with" does not create new scope, and the temp directory is
    # cleared after the "with" block.)
    with tempfile.TemporaryDirectory() as tempdir_name:
        temp_path = Path(tempdir_name) / 'temp.wav'  # should work on Windows?
        temp_path_2 = Path(tempdir_name) / 'temp2.wav'
        stiched_audio.export(temp_path, format='wav')
        stiched_audio.export(temp_path_2, format='mp3')


        diarization, n_speakers, speakers = diarize_recording(temp_path,
                                                              num_participants)

        # NOTE: Later on, the user should be able to choose the model used
        # (and thus the precision of the transcription) in the future.
        transcription = transcribe_recording(temp_path_2)

    # (Since our helper functions have no side effects, it's okay to proceed
    # outside of the "with" block.)
    timestamped_words = get_timestamped_words(transcription)
    timestamped_punctuated_words = get_timestamped_words(transcription,remove_punctuation=False)

    # Past implementation of getting transcribed segments
    # timestamped_segments = get_timestamped_segments(transcription)

    # diarized timestamped words and segments:
    dt_words = w_transcription_helper(diarization, timestamped_words)

    dt_words_punctuated = w_transcription_helper(diarization, timestamped_punctuated_words)

    # Past implementation of getting transcribed segements with diarization
    # dt_segments = s_transcription_helper(diarization, timestamped_segments)

    dt_segments = make_segments_from_dt_words(dt_words_punctuated)
    # Step 4: Identify the therapists and the patients by looking at when
    # the words are spoken, and by whom
    therapists = set()
    if not USE_IMPROVED_DIARIZATION:
        for word in dt_words:
            word_start_time = word[0]
            if word_start_time < total_t_length:
                therapists.add(word[3])
            if word_start_time > total_t_length:
                break
    else:
        therapists.add('adult')
    patients = set()
    for speaker in speakers:
        if speaker not in therapists:
            patients.add(speaker)

    # Step 5: Cleanup & Return
    # We need to filter out all the transcribed words and segments from
    # the therapists' inputs before returning.
    # Note that the timestamps are still off by total_t_length.
    if not USE_IMPROVED_DIARIZATION:
        return {
            'words': list(filter(lambda e: e[0] > total_t_length, dt_words)),
            'segments': list(filter(lambda e: e[0] > total_t_length, dt_segments)),
            'num_speakers': n_speakers,
            'speakers': speakers,
            'therapists': therapists,
            'patients': patients,
            'session_time': to_sec(session_length),
        }
    # We don't need to do filtering with the new diarization implementation
    return {
        'words': dt_words,
        'segments':  dt_segments,
        'num_speakers': n_speakers,
        'speakers': speakers,
        'therapists': therapists,
        'patients': patients,
        'session_time': to_sec(session_length),
    }


def w_transcription_helper(diarization: Diarization,
                           timestamped_words: TWords) -> DWords:
    """
    Helper function that returns a word-by-word diarized transcription,
    given timestamped words and the result of diarization.
    To be used by preprocess_recording only!
    """
    word_transcription = []

    for word in timestamped_words:
        word_start = word[0]
        word_end = word[1]
        word_text = word[2]

        child_counter = 0
        adult_counter = 0

        # For each segment count up how likely it is that the child said it and adult said it
        for d_segment in diarization:
            d_start = d_segment[0]
            d_end = d_segment[1]
            d_speaker = d_segment[2]

            intersection_amount = max(min([d_end, word_end]) - max([d_start, word_start]),0)
            if d_speaker == 'child':
                child_counter += intersection_amount
            elif d_speaker == 'adult':
                adult_counter += intersection_amount

        # If it is more likely that the child said it, label it child. Otherwise, label it adult
        if child_counter > adult_counter:
            word_transcription.append(
                (word_start, word_end, word_text, 'child')
            )
        else:
            word_transcription.append(
                (word_start, word_end, word_text, 'adult')
            )
            # PAST IMPLEMENTATION OF GETTING A WORD TRANSCRIPTION
            # # Criterion: the d_segment and the word are not completely disjoint
            # if not (d_end < word_start or d_start > word_end):
            #     word_transcription.append(
            #         (word_start, word_end, word_text, d_speaker)
            #     )
            #     break  # greedy approach, may need fine-tuning

    return word_transcription

def make_segments_from_dt_words(words: DWords) -> DSegments:
    segment_transcription = []
    start_time = 0
    end_time = 0
    speaker = ""
    segment = ""
    ending = {".", "!", "?"}
    child_speak_time = 0
    adult_speak_time = 0
    for word in words:
        if word[2]['text'] == 'music' or word[2]['text'] == 'MUSIC':
            if speaker != "":
                if child_speak_time > adult_speak_time:
                    segment_transcription.append((start_time, end_time, segment, 'child'))
                else:
                    segment_transcription.append((start_time, end_time, segment, 'adult'))
                speaker = ""
        else:
            if speaker == "":
                start_time = word[0]
            speaker = word[3]
            end_time = word[1]
            segment += f' {word[2]['text']}'
            if speaker == 'child':
                child_speak_time += 1 + (len(word[2]['text']) * 0.1)
            elif speaker == 'adult':
                adult_speak_time += 1 + (len(word[2]['text']) * 0.1)
            segment_complete = False

            for end in ending:
                if end in word[2]['text']:
                    segment_complete = True
            if segment_complete:
                if child_speak_time > adult_speak_time:
                    segment_transcription.append((start_time, end_time, segment, 'child'))
                else:
                    segment_transcription.append((start_time, end_time, segment, 'adult'))
                segment = ""
                start_time = word[0]
                child_speak_time = 0
                adult_speak_time = 0


    segment_transcription.append((start_time, end_time, segment, speaker))
    return segment_transcription

def s_transcription_helper(diarization: Diarization,
                           timestamped_segments: TSegments) -> DSegments:
    """
    Helper function that returns a segment-by-segment diarized transcription,
    given timestamped segments and the result of diarization.
    To be used by preprocess_recording only!
    """
    segment_transcription = []

    for segment in timestamped_segments:
        segment_start = segment[0]
        segment_end = segment[1]
        segment_text = segment[2]

        # The idea is to see which speaker is most likely to be speaking during
        # a given segment by accumulating speaking time from the diarization
        # results.
        potential_speakers = {}  # speaker -> total overlap length

        for d_segment in diarization:
            d_start = d_segment[0]
            d_end = d_segment[1]
            d_speaker = d_segment[2]

            # If the two segments are disjoint, then skip:
            if d_start > segment_end or d_end < segment_start:
                continue

            # If there is overlap, then record / accumulate the length of the
            # overlap for the given d_speaker:
            overlap_len = min(segment_end, d_end) - max(segment_start, d_start)

            if d_speaker not in potential_speakers:
                potential_speakers[d_speaker] = overlap_len
            else:
                potential_speakers[d_speaker] += overlap_len

        # (rare case where the transcribed sections has no speaker assigned?)
        if len(potential_speakers) == 0:
            continue

        speaker = list(sorted(potential_speakers.items(),
                              key=lambda e: e[1], reverse=True))[0][0]
        segment_transcription.append(
            (segment_start, segment_end, segment_text, speaker)
        )

    return segment_transcription
