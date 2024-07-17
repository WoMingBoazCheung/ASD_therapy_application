"""
Functions that return metrics related to behavior and can be obtained from
the vieo data of a therapy session.
"""

from ..helpers import to_hour


def m_mutual_attention_span(video_metadata, p_gaze1, p_gaze2) -> float:
    """
    Obtains the mutual attention span metric between a therapist and a patient
    from preprocessed video recording data.

    Note that the algoritm should be given recording data from 2 separate
    recordings from cameras that are at least NOT directly opposite each other
    in the room.

    The algorthm performs best when there is 1 therapist & 1 patient.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze1 : preprocessed gaze data returned by preprocess_video() from
                     camera 1
    @param p_gaze2 : preprocessed gaze data returned by preprocess_video() from
                     camera 2
    @return mutual attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to each other
            (i.e. looking at each other)
    """
    pass


def m_mutual_attention_rate(video_metadata, p_gaze1, p_gaze2) -> float:
    """
    Obtains the mutual attention rate metric between a therapist and a patient
    from preprocessed video recording data.

    Note that the algoritm should be given recording data from 2 separate
    recordings from cameras that are at least NOT directly opposite each other
    in the room.

    The algorthm performs best when there is 1 therapist & 1 patient.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze1 : preprocessed gaze data returned by preprocess_video() from
                     camera 1
    @param p_gaze2 : preprocessed gaze data returned by preprocess_video() from
                     camera 2
    @return mutual attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to each
            other (i.e. looking at each other) per unit hour
    """
    video_running_time = video_metadata['running_time_sec']
    attention_span = m_mutual_attention_span(video_metadata, p_gaze1, p_gaze2)

    return attention_span / to_hour(video_running_time)


def m_joint_attention_span(video_metadata, p_gaze1, p_gaze2) -> float:
    """
    Obtains the joint attention span metric between a therapist and a patient
    from preprocessed video recording data.

    Note that the algoritm should be given recording data from 2 separate
    recordings from cameras that are at least NOT directly opposite each other
    in the room.

    The algorthm performs best when there is 1 therapist & 1 patient.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze1 : preprocessed gaze data returned by preprocess_video() from
                     camera 1
    @param p_gaze2 : preprocessed gaze data returned by preprocess_video() from
                     camera 2
    @return joint attention span (in seconds), defined as the total time
            the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other
    """
    pass


def m_joint_attention_rate(video_metadata, p_gaze1, p_gaze2) -> float:
    """
    Obtains the joint attention rate metric between a therapist and a patient
    from preprocessed video recording data.

    Note that the algoritm should be given recording data from 2 separate
    recordings from cameras that are at least NOT directly opposite each other
    in the room.

    The algorthm performs best when there is 1 therapist & 1 patient.

    @param video_metadata : a dictionary conatining metatdata of the video
                            that we are deriving metrics from, including fps,
                            running time, etc.
    @param p_gaze1 : preprocessed gaze data returned by preprocess_video() from
                     camera 1
    @param p_gaze2 : preprocessed gaze data returned by preprocess_video() from
                     camera 2
    @return joint attention rate (in seconds per hour), defined as the total
            time the therapist and the patient are paying attention to the same
            thing (i.e. looking at the same thing), but not each other, per
            unit hour
    """
    video_running_time = video_metadata['running_time_sec']
    attention_span = m_joint_attention_span(video_metadata, p_gaze1, p_gaze2)

    return attention_span / to_hour(video_running_time)
