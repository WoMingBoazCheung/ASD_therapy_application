"""
Functions that return metrics related to behavior and can be obtained from
the vieo data of a therapy session.
"""

from itertools import combinations
import numpy as np
import math

from ..helpers import to_hour

# Default FOV degree of a person; hyperparameter
DEFAULT_FOV_DEG = 15 / 2  # Divide by 2 cause FOV is cone shaped


def m_mutual_attention_span(video_metadata, p_gaze) -> float:
    """
    Obtains the mutual attention span metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.
    The camera needs to be directly above or almost directly above the
    people in the video.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze : preprocessed gaze data returned by preprocess_video()
    @return mutual attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to each other
            (i.e. looking at each other)
    """
    video_fps = video_metadata['fps']

    frame_count = 0

    for frame_id in p_gaze:  # loops through keys btw
        frame = p_gaze[frame_id]

        if len(frame.keys()) < 2:
            continue

        for person_id1, person_id2 in combinations(frame, 2):
            vec1 = frame[person_id1]['gaze_direction']
            vec2 = frame[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame[person_id1]:
                var1 = frame[person_id1]['gaze_direction_angular_variance']
                var2 = frame[person_id2]['gaze_direction_angular_variance']
            else:
                var1 = math.radians(DEFAULT_FOV_DEG)
                var2 = math.radians(DEFAULT_FOV_DEG)

            cross_prod = np.cross(vec1, vec2)
            cross_prod_mag = np.linalg.norm(cross_prod)

            # Assuming the gaze vectors are unit vectors
            if np.arcsin(cross_prod_mag) < min(var1, var2):
                frame_count += 1
                break

    return frame_count / video_fps


def m_mutual_attention_rate(video_metadata, p_gaze) -> float:
    """
    Obtains the mutual attention rate metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.
    The camera needs to be directly above or almost directly above the
    people in the video.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze : preprocessed gaze data returned by preprocess_video()
    @return mutual attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to each
            other (i.e. looking at each other) per unit hour
    """
    video_running_time = video_metadata['running_time_sec']
    attention_span = m_mutual_attention_span(video_metadata, p_gaze)

    return attention_span / to_hour(video_running_time)


def m_joint_attention_span(video_metadata, p_gaze) -> float:
    """
    Obtains the joint attention span metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.
    The camera needs to be directly above or almost directly above the
    people in the video.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze : preprocessed gaze data returned by preprocess_video()
    @return joint attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other
    """
    video_fps = video_metadata['fps']

    frame_count = 0

    for frame_id in p_gaze:
        frame = p_gaze[frame_id]

        if len(frame.keys()) < 2:
            continue

        for person_id1, person_id2 in combinations(frame, 2):
            # Array of 2 to array of 3 elements:
            eye1 = np.append(frame[person_id1]['eye_position'], 0)
            eye2 = np.append(frame[person_id2]['eye_position'], 0)

            vec1 = frame[person_id1]['gaze_direction']
            vec2 = frame[person_id2]['gaze_direction']

            if 'gaze_direction_angular_variance' in frame[person_id1]:
                var1 = frame[person_id1]['gaze_direction_angular_variance']
                var2 = frame[person_id2]['gaze_direction_angular_variance']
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
                frame_count += 1
                continue

    return frame_count / video_fps


def m_joint_attention_rate(video_metadata, p_gaze) -> float:
    """
    Obtains the joint attention rate metric between a therapist and a patient
    from preprocessed video recording data.
    The algorthm performs best when there is 1 therapist & 1 patient.
    The camera needs to be directly above or almost directly above the
    people in the video.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze : preprocessed gaze data returned by preprocess_video()
    @return joint attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other, per
            unit hour
    """
    video_running_time = video_metadata['running_time_sec']
    attention_span = m_joint_attention_span(video_metadata, p_gaze)

    return attention_span / to_hour(video_running_time)
