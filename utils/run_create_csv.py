from utils.db_utils import create_csv_from_directory_of_sessions


directory_paths = "/Users/boazcheung/asd_therapy_project/sample_data/"
output_csv_path = "/Users/boazcheung/asd_therapy_project/csv_output/test_full.csv"

create_csv_from_directory_of_sessions(directory_paths, output_csv_path)