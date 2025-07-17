import pandas as pd
import numpy as np

def patient_finder(session_df: pd.DataFrame, presence_threshold: float = 0.9) -> int:
    """
    Finds the patient ID of the child patient in the pose frame.

    The patient is assumed to be the second-largest person by average height
    who is present for a significant portion of the session.

    Args:
        session_df: A DataFrame containing the pose data for a session.
        presence_threshold: The minimum percentage of frames a person must be
                            present in to be considered a candidate.

    Returns:
        The person_id of the patient, or -1 if no suitable candidate is found.
    """
    if session_df.empty:
        return -1

    # Calculate total number of frames in the session
    total_frames = session_df['frame_number'].nunique()
    if total_frames == 0:
        return -1

    # Calculate frame presence for each person
    presence_counts = session_df.groupby('person_id')['frame_number'].nunique()
    presence_ratio = presence_counts / total_frames

    # Filter for people who are present for enough frames
    candidate_ids = presence_ratio[presence_ratio >= presence_threshold].index.tolist()

    # If no one meets the threshold, consider all persons as candidates as a fallback
    if not candidate_ids:
        candidate_ids = session_df['person_id'].unique().tolist()

    if not candidate_ids:
        return -1

    person_heights = {}

    # Get all x and y columns once
    x_cols = [col for col in session_df.columns if col.endswith('_x')]
    y_cols = [col for col in session_df.columns if col.endswith('_y')]

    for person_id in candidate_ids:
        person_df = session_df[session_df['person_id'] == person_id]

        # Sample up to 10 frames
        sample_size = min(len(person_df), 10)
        if sample_size == 0:
            continue
        sample_df = person_df.sample(n=sample_size, random_state=42)

        heights = []
        for _, row in sample_df.iterrows():
            # Filter out invalid keypoints (x or y <= 0 or NaN)
            valid_y = row[y_cols][(row[y_cols] > 0) & row[y_cols].notna()]
            if valid_y.empty:
                continue

            height = valid_y.max() - valid_y.min()
            if height > 0:
                heights.append(height)

        if heights:
            person_heights[person_id] = sum(heights) / len(heights)

    if len(person_heights) < 2:
        return -1

    # Sort by height (descending) and get the second one
    sorted_persons = sorted(person_heights.items(), key=lambda item: item[1], reverse=True)
    patient_id = sorted_persons[1][0]
    return int(patient_id)
