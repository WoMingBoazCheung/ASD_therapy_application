"""
Functions that return metrics related to language and can be obtained from
the audio data of a therapy session.
"""

from functools import reduce

from .preprocessing import PResults
from ..helpers import to_hour, to_sec_f


type LanguageComplexity = dict[str, int]
type ResponseLatencies = dict[str, list[int]]
type ResponseFrequency = dict[str, int]
type ResponseRate = dict[str, float]
type ResponseDuration = dict[str, float]
type ResponseDurationPerHour = dict[str, float]


def m_language_complexity(p_transcription: PResults) -> LanguageComplexity:
    """
    Obtains the language complexity metric for patients from a proprocessed
    transcription.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return language complexity for each patient, with language complexity
            defined as the number of unique words spoken by a given patient,
            which is a dictionary mapping the patient to language complexity

    Note for future: can also just return set of unique works for each patient
    to keep track of each patient's total vocabulary.
    """
    word_sets = {}  # patient name -> set of unique words spoken by the patient

    for word in p_transcription['words']:
        speaker = word[3]

        # Only proceed when the speaker is a patient (otherwise skip):
        if speaker not in p_transcription['patients']:
            continue

        if speaker not in word_sets:
            word_sets[speaker] = set()

        word_sets[speaker].add(word[2])

    # patient name -> number of unique words spoken
    return {speaker: len(words) for speaker, words in word_sets.items()}


def m_response_latencies(p_transcription: PResults) -> ResponseLatencies:
    """
    Obtains data on the response latency (or "inter-response time") during
    reciprocal interactions between patient(s) and therapist(s), for each
    patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return all response latencies (ms) for each patient, as a dictionary
            (from which we can easily derive mean, median, min, max, etc.)
    """
    dt_words = p_transcription['words']
    patients = p_transcription['patients']
    therapists = p_transcription['therapists']

    latencies = {}  # patient name -> list of response latencies in ms

    for word_i in range(1, len(dt_words)):
        curr_speaker = dt_words[word_i][3]
        prev_speaker = dt_words[word_i - 1][3]

        # Only proceed when the current speaker is a patient and the previous
        # one is a therapist (otherwise skip current iteration):
        if not (curr_speaker in patients and prev_speaker in therapists):
            continue

        if curr_speaker not in latencies:
            latencies[curr_speaker] = []

        latency = dt_words[word_i][0] - dt_words[word_i - 1][1]
        latencies[curr_speaker].append(latency)

    return latencies


def m_response_frequency(p_transcription: PResults) -> ResponseFrequency:
    """
    Obtains the response frequency (i.e. count of responses) of each patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return response frequency for each patient, as a dictionary
    """
    dt_segments = p_transcription['segments']
    patients = p_transcription['patients']

    return {
        patient: len(list(filter(lambda e: e[3] == patient, dt_segments)))
        for patient in patients
    }


def m_response_rate(p_transcription: PResults) -> ResponseRate:
    """
    Obtains the response rate (i.e. response frequency per hour) of
    each patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return response rate for each patient, as a dictionary
            (most useful for long term progress tracking)
    """
    response_frequencies = m_response_frequency(p_transcription)
    session_time_hour = to_hour(p_transcription['session_time'])

    return {
        patient: (frequency / session_time_hour)
        for patient, frequency in response_frequencies.items()
    }


def m_response_duration(p_transcription: PResults) -> ResponseDuration:
    """
    Obtains the total response duration of each patient (sec).

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return total response duration for each patient, as a dictionary
    """
    dt_segments = p_transcription['segments']
    patients = p_transcription['patients']

    return {
        patient: to_sec_f(reduce(lambda acc, elem: acc + (elem[1] - elem[0]),
                                 list(filter(lambda e: e[3] == patient,
                                             dt_segments)),
                                 0.0))
        for patient in patients
    }


def m_response_duration_per_hour(p_transcription: PResults) -> \
        ResponseDurationPerHour:
    """
    Obtains the total response duration (sec) per hour of each patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return total response duration per hour for each patient, as a dictionary
            (most useful for long term progress tracking)
    """
    response_durations = m_response_duration(p_transcription)
    session_time_hour = to_hour(p_transcription['session_time'])

    return {
        patient: (duration / session_time_hour)
        for patient, duration in response_durations.items()
    }
