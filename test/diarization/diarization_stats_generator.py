import csv
from pathlib import Path
from diarization_runner import get_diarization_percentages
import datetime

if __name__ == "__main__":
    """
    Perform diarization on a set of files and record the results
    """
    possible_measures = {0:'normal',1:'normal_without_silence',2:'simplified', 3:'simplified_without_silence', 4:'diarization_error', 5:'normal_without_silence_2', 6:'silence_percent'}

    paths = list(Path('.').glob('../../other_files/audio/*.mp3'))

    Path("../../other_files/diarization_results").mkdir(parents=True, exist_ok=True)
    for path in paths:
        # Print the current time diarization starts
        now = datetime.datetime.now()
        print(now)

        # Getting the name of the input file and output file
        results_dict = []
        without_extension = str.split(path.name, '.mp3')[0]
        output_path = f'../../other_files/diarization_results/{without_extension}.csv'

        # If the output file exists, we don't need to regenerate it
        if Path(output_path).is_file():
            print(f'File {output_path} exists! Skipping...')
            continue

        # Running diarization on the file and getting accuracy data
        base_diarization, improved_diarization, improved_diarization_2 = get_diarization_percentages(path, None, f'../../other_files/cha_data/{without_extension}.cha')
        for i in range(len(possible_measures)):
            temp_dict_1 = {"percent":base_diarization[i], "type": f"base_{possible_measures[i]}"}
            temp_dict_2 = {"percent":improved_diarization[i], "type": f"improved_{possible_measures[i]}"}
            temp_dict_3 = {"percent":improved_diarization_2[i], "type": f"improved_custom_{possible_measures[i]}"}
            results_dict.append(temp_dict_1)
            results_dict.append(temp_dict_2)
            results_dict.append(temp_dict_3)

        # Outputting data as a CSV file
        with open(output_path, 'w', newline='') as csvfile:
            fields = ['percent', 'type']
            writer = csv.DictWriter(csvfile, fieldnames=fields)
            writer.writeheader()
            writer.writerows(results_dict)