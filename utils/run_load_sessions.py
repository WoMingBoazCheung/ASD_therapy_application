from utils.db_utils import create_sessions_from_directory

patient_uuid = "f516e011-a8b6-4fa5-9989-a2fc2ba9c856"
directory_paths = ["/Users/boazcheung/asd_therapy_project/sample_data/ms_40743_D16_004_y"]

create_sessions_from_directory(patient_uuid, directory_paths)
