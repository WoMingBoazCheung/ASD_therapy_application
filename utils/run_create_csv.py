import argparse
from utils.db_utils import create_csv_from_directory_of_sessions

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a CSV file from a directory of sessions.")
    parser.add_argument("directory_paths", help="The path to the directory containing session data.")
    parser.add_argument("output_csv_path", help="The path to save the output CSV file.")
    args = parser.parse_args()

    create_csv_from_directory_of_sessions(args.directory_paths, args.output_csv_path)
