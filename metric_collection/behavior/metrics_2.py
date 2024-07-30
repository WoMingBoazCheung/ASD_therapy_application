"""
Functions that return metrics related to behavior and can be obtained from
the vieo data of a therapy session.
An alternate version, where we have 2 cameras set up not directly opposite
each other.
"""

from itertools import combinations
import numpy as np
import math

from ..helpers import to_hour

# Default FOV degree of a person; hyperparameter
DEFAULT_FOV_DEG = 15 / 2  # Divide by 2 cause FOV is cone shaped


def m_mutual_attention_span(video_1_metadata, video_2_metadata,
                            p_gaze_1, p_gaze_2) -> float:
    """
    Obtains the mutual attention span metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.

    There needs to be 2 cameras facing the participants, and they MUST NOT
    be directly opposite each other.
    We need to also make sure that the 2 video feeds have the same FPS,
    and that they run simultaneously, i.e. the two video feeds should start
    at the same time.

    @param video_1_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param video_2_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param p_gaze_1 : preprocessed gaze data returned by preprocess_video()
    @param p_gaze_2 : preprocessed gaze data returned by preprocess_video()
    @return mutual attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to each other
            (i.e. looking at each other)
    """
    assert video_1_metadata['fps'] == video_2_metadata['fps']
    video_fps = video_1_metadata['fps']

    if video_1_metadata['num_frames'] <= video_2_metadata['num_frames']:
        p_frames1 = p_gaze_1
        p_frames2 = p_gaze_2
    else:
        p_frames1 = p_gaze_2
        p_frames2 = p_gaze_1

    frame_count = 0

    for frame_id in p_frames1:
        frame1 = p_frames1[frame_id]
        frame2 = p_frames2[frame_id]

        if len(frame1.keys()) < 2 or len(frame2.keys()) < 2:
            continue

        frame1_pass = False
        for person_id1, person_id2 in combinations(frame1, 2):
            vec1 = frame1[person_id1]['gaze_direction']
            vec2 = frame1[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame1[person_id1]:
                var1 = frame1[person_id1]['gaze_direction_angular_variance']
                var2 = frame1[person_id2]['gaze_direction_angular_variance']
            else:
                var1 = math.radians(DEFAULT_FOV_DEG)
                var2 = math.radians(DEFAULT_FOV_DEG)

            cross_prod = np.cross(vec1, vec2)
            cross_prod_mag = np.linalg.norm(cross_prod)

            # Assuming the gaze vectors are unit vectors
            if np.arcsin(cross_prod_mag) < min(var1, var2):
                frame1_pass = True
                break

        frame2_pass = False
        for person_id1, person_id2 in combinations(frame2, 2):
            vec1 = frame2[person_id1]['gaze_direction']
            vec2 = frame2[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame2[person_id1]:
                var1 = frame2[person_id1]['gaze_direction_angular_variance']
                var2 = frame2[person_id2]['gaze_direction_angular_variance']
            else:
                var1 = math.radians(DEFAULT_FOV_DEG)
                var2 = math.radians(DEFAULT_FOV_DEG)

            cross_prod = np.cross(vec1, vec2)
            cross_prod_mag = np.linalg.norm(cross_prod)

            # Assuming the gaze vectors are unit vectors
            if np.arcsin(cross_prod_mag) < min(var1, var2):
                frame2_pass = True
                break

        if frame1_pass and frame2_pass:
            frame_count += 1

    return frame_count / video_fps


def m_mutual_attention_rate(video_1_metadata, video_2_metadata,
                            p_gaze_1, p_gaze_2) -> float:
    """
    Obtains the mutual attention rate metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.

    There needs to be 2 cameras facing the participants, and they MUST NOT
    be directly opposite each other.
    We need to also make sure that the 2 video feeds have the same FPS,
    and that they run simultaneously, i.e. the two video feeds should start
    at the same time.

    @param video_1_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param video_2_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param p_gaze_1 : preprocessed gaze data returned by preprocess_video()
    @param p_gaze_2 : preprocessed gaze data returned by preprocess_video()
    @return mutual attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to each
            other (i.e. looking at each other) per unit hour
    """
    video_1_running_time = video_1_metadata['running_time_sec']
    video_2_running_time = video_2_metadata['running_time_sec']

    # Taking average here, but technically the 2 video streams should be
    # of the exact same length:
    video_running_time = (video_1_running_time + video_2_running_time) / 2

    attention_span = m_mutual_attention_span(video_1_metadata,
                                             video_2_metadata,
                                             p_gaze_1, p_gaze_2)

    return attention_span / to_hour(video_running_time)


def m_joint_attention_span(video_1_metadata, video_2_metadata,
                           p_gaze_1, p_gaze_2) -> float:
    """
    Obtains the joint attention span metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.

    There needs to be 2 cameras facing the participants, and they MUST NOT
    be directly opposite each other.
    We need to also make sure that the 2 video feeds have the same FPS,
    and that they run simultaneously, i.e. the two video feeds should start
    at the same time.

    @param video_1_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param video_2_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param p_gaze_1 : preprocessed gaze data returned by preprocess_video()
    @param p_gaze_2 : preprocessed gaze data returned by preprocess_video()
    @return joint attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other
    """
    assert video_1_metadata['fps'] == video_2_metadata['fps']
    video_fps = video_1_metadata['fps']

    if video_1_metadata['num_frames'] <= video_2_metadata['num_frames']:
        p_frames1 = p_gaze_1
        p_frames2 = p_gaze_2
    else:
        p_frames1 = p_gaze_2
        p_frames2 = p_gaze_1

    frame_count = 0

    for frame_id in p_frames1:
        frame1 = p_frames1[frame_id]
        frame2 = p_frames2[frame_id]

        if len(frame1.keys()) < 2 or len(frame2.keys()) < 2:
            continue

        frame1_pass = False
        for person_id1, person_id2 in combinations(frame1, 2):
            # Array of 2 to array of 3 elements:
            eye1 = np.append(frame1[person_id1]['eye_position'], 0)
            eye2 = np.append(frame1[person_id2]['eye_position'], 0)

            vec1 = frame1[person_id1]['gaze_direction']
            vec2 = frame1[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame1[person_id1]:
                var1 = frame1[person_id1]['gaze_direction_angular_variance']
                var2 = frame1[person_id2]['gaze_direction_angular_variance']
            else:
                var1 = math.radians(DEFAULT_FOV_DEG)
                var2 = math.radians(DEFAULT_FOV_DEG)

            cross_prod = np.cross(vec1, vec2)
            cross_prod_mag = np.linalg.norm(cross_prod)

            # Assuming the gaze vectors are unit vectors
            if np.arcsin(cross_prod_mag) < min(var1, var2):
                continue  # must be non-parallel, i.e. must intersect

            distance = np.linalg.norm(
                np.dot(cross_prod, eye1 - eye2)
            ) / np.linalg.norm(cross_prod)

            if distance < 1.0:  # Hyperparameter
                frame1_pass = True
                break

        frame2_pass = False
        for person_id1, person_id2 in combinations(frame2, 2):
            # Array of 2 to array of 3 elements:
            eye1 = np.append(frame2[person_id1]['eye_position'], 0)
            eye2 = np.append(frame2[person_id2]['eye_position'], 0)

            vec1 = frame2[person_id1]['gaze_direction']
            vec2 = frame2[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame2[person_id1]:
                var1 = frame2[person_id1]['gaze_direction_angular_variance']
                var2 = frame2[person_id2]['gaze_direction_angular_variance']
            else:
                var1 = math.radians(DEFAULT_FOV_DEG)
                var2 = math.radians(DEFAULT_FOV_DEG)

            cross_prod = np.cross(vec1, vec2)
            cross_prod_mag = np.linalg.norm(cross_prod)

            # Assuming the gaze vectors are unit vectors
            if np.arcsin(cross_prod_mag) < min(var1, var2):
                continue  # must be non-parallel, i.e. must intersect

            distance = np.linalg.norm(
                np.dot(cross_prod, eye1 - eye2)
            ) / np.linalg.norm(cross_prod)

            if distance < 1.0:  # Hyperparameter
                frame2_pass = True
                break

        if frame1_pass and frame2_pass:
            frame_count += 1

    return frame_count / video_fps


def m_joint_attention_rate(video_1_metadata, video_2_metadata,
                           p_gaze_1, p_gaze_2) -> float:
    """
    Obtains the joint attention rate metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.

    There needs to be 2 cameras facing the participants, and they MUST NOT
    be directly opposite each other.
    We need to also make sure that the 2 video feeds have the same FPS,
    and that they run simultaneously, i.e. the two video feeds should start
    at the same time.

    @param video_1_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param video_2_metadata : a dictionary conatining metatdata of the video
                              that we are deriving metrics from, including fps,
                              running time, etc.
    @param p_gaze_1 : preprocessed gaze data returned by preprocess_video()
    @param p_gaze_2 : preprocessed gaze data returned by preprocess_video()
    @return joint attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other, per
            unit hour
    """
    video_1_running_time = video_1_metadata['running_time_sec']
    video_2_running_time = video_2_metadata['running_time_sec']

    # Taking average here, but technically the 2 video streams should be
    # of the exact same length:
    video_running_time = (video_1_running_time + video_2_running_time) / 2

    attention_span = m_joint_attention_span(video_1_metadata,
                                            video_2_metadata,
                                            p_gaze_1, p_gaze_2)

    return attention_span / to_hour(video_running_time)
