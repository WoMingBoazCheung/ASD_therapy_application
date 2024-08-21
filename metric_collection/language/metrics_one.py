"""
Functions that return metrics related to language and can be obtained from
the audio data of a therapy session.

!!! Exactly the same as metrics.py, but only for 1 therapist and 1 patient
(i.e. 1-to-1 therapy sessions).
"""

from functools import reduce

from .preprocessing import PResults
from ..helpers import to_hour, to_sec_f


def m_language_complexity(p_transcription: PResults) -> int:
    """
    Obtains the language complexity metric of a patient from a proprocessed
    transcription.
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return language complexity for the patient, with language complexity
            defined as the number of unique words spoken by a given patient.

    Note for future: can also just return set of unique works for the patient
    to keep track of the patient's total vocabulary.
    """
    word_set = set()  # set of unique words spoken by the one patient

    for word in p_transcription['words']:
        speaker = word[3]

        # Only proceed when the speaker is a patient (otherwise skip):
        if speaker not in p_transcription['patients']:
            continue

        word_set.add(word[2])

    return len(word_set)


def m_response_latencies(p_transcription: PResults) -> list[int]:
    """
    Obtains data on the response latency (or "inter-response time") during
    reciprocal interactions between the patient and the therapist.
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return all response latencies (ms) for the patient, as a list
            (from which we can easily derive mean, median, min, max, etc.)
    """
    dt_words = p_transcription['words']
    patients = p_transcription['patients']
    therapists = p_transcription['therapists']

    latencies = []  # list of response latencies in ms

    for word_i in range(1, len(dt_words)):
        curr_speaker = dt_words[word_i][3]
        prev_speaker = dt_words[word_i - 1][3]

        # Only proceed when the current speaker is a patient and the previous
        # one is a therapist (otherwise skip current iteration):
        if not (curr_speaker in patients and prev_speaker in therapists):
            continue

        latency = dt_words[word_i][0] - dt_words[word_i - 1][1]
        latencies.append(latency)

    return latencies


def m_response_frequency(p_transcription: PResults) -> int:
    """
    Obtains the response frequency (i.e. count of responses) of the patient.
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return response frequency for the patient, as an integer
    """
    dt_segments = p_transcription['segments']
    patients = p_transcription['patients']

    return len(
        list(filter(lambda e: e[3] in patients, dt_segments))
    )


def m_response_rate(p_transcription: PResults) -> float:
    """
    Obtains the response rate (i.e. response frequency per hour) of
    the patient.
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return response rate for the patient, as a float
            (most useful for long term progress tracking)
    """
    response_frequency = m_response_frequency(p_transcription)
    session_time_hour = to_hour(p_transcription['session_time'])

    return response_frequency / session_time_hour


def m_response_duration(p_transcription: PResults) -> float:
    """
    Obtains the total response duration of the patient (sec).
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return total response duration for the patient, as a float
    """
    dt_segments = p_transcription['segments']
    patients = p_transcription['patients']

    return to_sec_f(
        reduce(
            lambda acc, elem: acc + (elem[1] - elem[0]),
            list(filter(lambda e: e[3] in patients, dt_segments)),
            0.0
        )
    )


def m_response_duration_per_hour(p_transcription: PResults) -> float:
    """
    Obtains the total response duration (sec) per hour of the patient.
    !!! Assumes that there's only 1 patient. And that the diarzation correctly
    !!! identified the voice of that one patient.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return total response duration per hour for the patient, as a float
            (most useful for long term progress tracking)
    """
    response_duration = m_response_duration(p_transcription)
    session_time_hour = to_hour(p_transcription['session_time'])

    return response_duration / session_time_hour
