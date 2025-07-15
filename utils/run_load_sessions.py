from utils.db_utils import load_sessions_from_directory

patient_uuid = "985fd01b-584d-47e1-98ab-1d09c0b8afc7"
directory_paths = ["/Users/boazcheung/asd_therapy_project/sample_data/arm_swing_as/as_20583_D1_000_y"]

load_sessions_from_directory(patient_uuid, directory_paths)
