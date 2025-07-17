import json
import os
import shelve
from datetime import datetime
import pandas as pd

from metric_collection.body_language.find_patient import patient_finder
from model.session import Session

from metric_collection.body_language.openpose_parser import OpenPoseParser
from metric_collection.body_language.movement_metrics_processer import find_movement_metrics
from metric_collection.body_language.repetitive_metrics_processor import find_repetitive_behavior_metrics
from metric_collection.body_language.gesture_metrics_processor import find_gesture_metrics

def create_sessions_from_directory(patient_uuid: str, directory_paths: list[str]):
    """
    Loads all session JSON files from a list of directories and adds them to the database.

    Args:
        patient_uuid (str): The UUID of the patient.
        directory_paths (list[str]): A list of paths to the directories containing the JSON files.
    """
    parser = OpenPoseParser(min_confidence=0.3)
    for directory_path in directory_paths:
        session_id = os.path.basename(directory_path)
        session_df = parser.load_session_from_directory(directory_path, session_id=session_id)
        if not session_df.empty:
            person_id = patient_finder(session_df)
            print(person_id)

            movement_metrics = find_movement_metrics(session_df, person_id, session_id)
            repetitive_behavior_metrics = find_repetitive_behavior_metrics(session_df, person_id, session_id)
            gesture_metrics = find_gesture_metrics(session_df, person_id, session_id)

            session_date = datetime(2025, 1, 1).date()
            duration = pd.to_timedelta(session_df['timestamp'].max(), unit='s')
            new_session = Session(
                session_date=session_date,
                duration=duration,
                audio_preprocessing_data=None,
                language_metrics=None,
                behavioral_metrics=None,
                movement_metrics=movement_metrics,
                repetitive_behavior_metrics=repetitive_behavior_metrics,
                gesture_metrics=gesture_metrics,
                session_df=session_df
            )

            with shelve.open('database') as db:
                patients = db['patients']
                for i, patient in enumerate(patients):
                    if patient.uuid == patient_uuid:
                        patients[i].sessions.append(new_session)
                        break
                db['patients'] = patients
