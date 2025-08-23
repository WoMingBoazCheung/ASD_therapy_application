from utils.db_utils import create_sessions_from_directory

patient_uuid = "aa04d6b8-99f3-4f8f-ae02-9b7ac7d7130f"
directory_paths = ["/Users/boazcheung/asd_therapy_project/sample_data/ms_40743_D16_004_y"]

create_sessions_from_directory(patient_uuid, directory_paths)
