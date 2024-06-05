"""
Functions that return metrics related to language and can be obtained from
the audio data of a therapy session.
"""


def m_language_complexity(p_transcription: dict) -> list[tuple[str, int]]:
    """
    Obtain the language complexity metric from a proprocessed transcription.

    @param p_transcription : a preprocessed transcription returned by
                             preprocess_recording()
    @return language complexity for each speaker (sorted least to most)
            with language complexity defined as the number of unique words
            spoken by a given speaker, which is a list of tuples:
            (speaker, number of unique words spoken by the speaker)
    """
    # TODO: auto patient determination (or manually specify who's the patient)

    word_sets = {}  # speaker name -> set of unique words spoken by the speaker
    for word in p_transcription['words']:
        speaker = word[3]
        if speaker not in word_sets:
            word_sets[speaker] = set()
        word_sets[speaker].add(word[2])

    word_nums = {}  # speaker name -> number of unique words
    for speaker in word_sets:
        word_nums[speaker] = len(word_sets[speaker])

    return list(sorted(word_nums.items(), key=lambda item: item[1]))


def m_response_latency(p_transcription: dict):
    """
    Obtain data on the response latency (or "inter-response time") during
    reciprocal interactions between patient(s) and therapist(s).
    """
    pass


def m_response_frequency(p_transcription: dict):
    """
    Obtain the response frequency (or "social responsiveness") of patient(s).
    """
    pass
