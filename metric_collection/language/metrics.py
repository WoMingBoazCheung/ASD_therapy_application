"""
Functions that return metrics related to language and can be obtained from
the audio data of a therapy session.
"""

from .preprocessing import PResults

type LanguageComplexity = list[tuple[str, int]]


def m_language_complexity(p_transcription: PResults) -> LanguageComplexity:
    """
    Obtains the language complexity metric for patients from a proprocessed
    transcription.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return language complexity for each patient (sorted least to most)
            with language complexity defined as the number of unique words
            spoken by a given patient, which is a list of tuples:
            (patient, number of unique words spoken by the patient)
    """

    word_sets = {}  # patient name -> set of unique words spoken by the patient
    for word in p_transcription['words']:
        speaker = word[3]
        if speaker not in p_transcription['patients']:
            continue
        if speaker not in word_sets:
            word_sets[speaker] = set()
        word_sets[speaker].add(word[2])

    word_nums = {}  # patient name -> number of unique words spoken
    for speaker in word_sets:
        word_nums[speaker] = len(word_sets[speaker])

    return list(sorted(word_nums.items(), key=lambda item: item[1]))


def m_response_latency(p_transcription: PResults):
    """
    Obtains data on the response latency (or "inter-response time") during
    reciprocal interactions between patient(s) and therapist(s).
    """
    pass


def m_response_frequency(p_transcription: PResults):
    """
    Obtains the response frequency (i.e. count of responses) of patient(s).
    """
    pass
