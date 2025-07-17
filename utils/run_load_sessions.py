from utils.db_utils import create_sessions_from_directory

patient_uuid = "985fd01b-584d-47e1-98ab-1d09c0b8afc7"
directory_paths = ["/Users/boazcheung/asd_therapy_project/sample_data/body_swing_bs/bs_20583_D1_002_i"]

create_sessions_from_directory(patient_uuid, directory_paths)
