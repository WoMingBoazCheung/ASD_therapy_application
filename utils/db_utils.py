import os
import re
import shelve
from datetime import datetime
import pandas as pd

from metric_collection.body_language.find_patient import patient_finder
from metric_collection.body_language.autism_characteristic_score import get_autism_characteristic_score
from model.session import Session

from metric_collection.body_language.openpose_parser import OpenPoseParser
from metric_collection.body_language.movement_metrics_processer import find_movement_metrics
from metric_collection.body_language.repetitive_metrics_processor import find_repetitive_behavior_metrics
from metric_collection.body_language.gesture_metrics_processor import find_gesture_metrics


def parse_duration(duration_str):
    """Parses the duration string from the CSV file."""
    if not isinstance(duration_str, str):
        return 0.0
    
    time_match = re.match(r'(\d+) days (\d{2}):(\d{2}):(\d+(?:\.\d+)?)', duration_str)
    if time_match:
        days, hours, minutes, seconds = time_match.groups()
        total_seconds = (int(days) * 86400 + 
            int(hours) * 3600 + 
            int(minutes) * 60 + 
            float(seconds))
        return total_seconds
    
    return 0.0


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

            movement_metrics = find_movement_metrics(session_df, person_id, session_id)
            behavior_metrics = find_repetitive_behavior_metrics(session_df, person_id, session_id)
            gesture_metrics = find_gesture_metrics(session_df, person_id, session_id)
            

            body_language_metrics = [movement_metrics, behavior_metrics, gesture_metrics]

            autism_characteristic_score = get_autism_characteristic_score(body_language_metrics)

            session_date = datetime(2025, 1, 1).date()
            duration = pd.to_timedelta(session_df['timestamp'].max(), unit='s')
            new_session = Session(
                session_date=session_date,
                duration=duration,
                audio_preprocessing_data=None,
                autism_characteristic_score=autism_characteristic_score,
                language_metrics=None,
                behavioral_metrics=None,
                movement_metrics=movement_metrics,
                repetitive_behavior_metrics=behavior_metrics,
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

from datetime import date, timedelta

def _flatten_object_recursively(obj, prefix='') -> dict:
    """Recursively flattens any object with a __dict__ attribute."""
    flat_data = {}

    # If the object is not something we can inspect, return empty
    if not hasattr(obj, '__dict__'):
        return flat_data

    # Iterate over all attributes of the object
    for key, value in obj.__dict__.items():
        # Skip attributes that we don't want to export, like the raw DataFrame
        if key in ['session_df', 'audio_preprocessing_data']:
            continue

        new_key = f'{prefix}_{key}' if prefix else key

        if value is None:
            continue
        elif isinstance(value, (int, float, str, bool)):
            flat_data[new_key] = value
        elif isinstance(value, (date, timedelta)):
            flat_data[new_key] = str(value) # Convert date/timedelta to string
        elif isinstance(value, list):
            flat_data[f'{new_key}_count'] = len(value)
        elif isinstance(value, dict):
            for sub_key, sub_value in value.items():
                flat_data[f'{new_key}_{sub_key}'] = sub_value
        # This is the recursive step for nested objects
        elif hasattr(value, '__dict__'):
            flat_data.update(_flatten_object_recursively(value, prefix=new_key))

    return flat_data

def create_csv_from_directory_of_sessions(root_directory_path: str, output_csv_path: str):
    """
    Processes a directory of session directories and generates a single CSV file
    containing the metrics for each session.

    Args:
        root_directory_path (str): The path to the root directory containing session folders.
        output_csv_path (str): The path to save the output CSV file.
    """
    parser = OpenPoseParser(min_confidence=0.3)
    all_session_rows = []

    for session_dir_name in os.listdir(root_directory_path):
        session_dir_path = os.path.join(root_directory_path, session_dir_name)
        if not os.path.isdir(session_dir_path):
            continue

        print(f"Processing session: {session_dir_name}...")
        session_id = session_dir_name
        try:
            session_df = parser.load_session_from_directory(session_dir_path, session_id=session_id)
            if session_df.empty:
                print(f"  Skipping empty session: {session_dir_name}")
                continue

            patient_id = patient_finder(session_df)
            if patient_id == -1:
                print(f"  Could not identify patient in session: {session_dir_name}")
                continue

            # --- Calculate all available metrics and create a Session object ---
            movement_metrics = find_movement_metrics(session_df, patient_id, session_id)
            behavior_metrics = find_repetitive_behavior_metrics(session_df, patient_id, session_id)
            gesture_metrics = find_gesture_metrics(session_df, patient_id, session_id)

            body_language_metrics = [movement_metrics, behavior_metrics, gesture_metrics]

            therapy_progress_score = get_therapy_progress_score(body_language_metrics)
            session_obj = Session(
                session_date=datetime.now().date(),  # Using current date as placeholder
                duration=pd.to_timedelta(session_df['timestamp'].max(), unit='s'),
                                autism_characteristic_score=autism_characteristic_score,
                session_df=session_df,
                movement_metrics=movement_metrics,
                repetitive_behavior_metrics=behavior_metrics,
                gesture_metrics=gesture_metrics,
                language_metrics=None,
                behavioral_metrics=None,
                audio_preprocessing_data=None,
            )

            # --- Flatten the entire session object for the CSV row ---
            session_row = _flatten_object_recursively(session_obj)
            session_row['session_id'] = session_id
            session_row['duration'] = parse_duration(session_row['duration'])
            session_row.pop('session_date', None)
            all_session_rows.append(session_row)
            print(f"  Successfully processed session: {session_dir_name}")

        except Exception as e:
            print(f"  Error processing session {session_dir_name}: {e}")
            continue

    if not all_session_rows:
        print("No sessions were processed successfully. CSV not created.")
        return

    # Create DataFrame and save to CSV
    metrics_df = pd.DataFrame.from_records(all_session_rows)

    metrics_df.to_csv(output_csv_path, index=False)
    print(f"Successfully created metrics CSV at: {output_csv_path}")
