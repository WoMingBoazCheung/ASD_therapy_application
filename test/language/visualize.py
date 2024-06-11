"""
Functions for visualizing the result of preprocessing an audio recording
of a therapy session, for testing purposes.
"""

import matplotlib.pyplot as plt

from metric_collection.language.preprocessing import preprocess_recording, \
                                                     PResults


def visualize_preprocessing(file_path: str, therapist_inputs: list[str],
                            num_participants: int) -> PResults:
    """
    Preprocesses a recording and visualizes the result with matplotlib.
    Also returns the result of preprocessing.
    """
    p_result = preprocess_recording(file_path, therapist_inputs,
                                    num_participants)

    num_speakers = p_result['num_speakers']
    p_speakers = p_result['speakers']
    p_words = p_result['words']
    p_segments = p_result['segments']

    # Step 0: Map each speaker to an interger ID starting at 0.
    # This is critical for steps 1 and 2 below.
    curr_id = 0
    speaker_ids = {}
    for speaker in p_speakers:
        if speaker not in speaker_ids:  # speaker's name
            speaker_ids[speaker] = curr_id
            curr_id += 1

    # Step 1: Organize the words transcribed, by speaker, where each speaker
    # has their own list of word start times and durations packed into 2 lists
    # of lists.
    word_start_times = [[] for _ in range(num_speakers)]
    word_durations = [[] for _ in range(num_speakers)]
    for entry in p_words:
        word_start_times[speaker_ids[entry[3]]].append(entry[0])
        word_durations[speaker_ids[entry[3]]].append(entry[1] - entry[0])

    # Step 2: Organize the segments transcribed, by speaker, with lengths.
    segment_start_times = [[] for _ in range(num_speakers)]
    segment_durations = [[] for _ in range(num_speakers)]
    for entry in p_segments:
        segment_start_times[speaker_ids[entry[3]]].append(entry[0])
        segment_durations[speaker_ids[entry[3]]].append(entry[1] - entry[0])

    # Step 3: Transform the data into a graph.
    # NOTE: Need to do custom visualization later in production.
    offsets = [2 * (x + 1) for x in range(num_speakers)]  # offsets for graph

    colors = ['C' + str(x) for x in speaker_ids.values()]

    # fig, axs = plt.subplots(2, 1)
    #
    # axs[0].eventplot(word_start_times,
    #                  lineoffsets=offsets, colors=colors)
    #
    # # TODO: fix event lengths to encompass entire segments
    # axs[1].eventplot(segment_start_times,
    #                  lineoffsets=offsets, colors=colors)

    fig, ax = plt.subplot()
    ax.eventplot(word_start_times, lineoffsets=offsets, colors=colors)

    plt.show()

    return p_result
