import argparse
import csv
from pathlib import Path
from diarization_runner import get_diarization_percentages

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Perform diarization on a set of files and record the results')
    parser.add_argument('-f', '--output_file_name', type=str, help='Output file name')
    #parser.add_argument('-m', '--measure', type=str, required=True, help='What stat we are using for comparing files')
    args = parser.parse_args()
    output_file = args.output_file_name

    #possible_measures = {'normal':0,'normal_without_silence':1,'simplified':2, 'simplified_without_silence':3}
    possible_measures = {0:'normal',1:'normal_without_silence',2:'simplified', 3:'simplified_without_silence'}
    # if measure not in possible_measures:
    #     print("Measure not valid")
    #     exit(1)
    paths = list(Path('.').glob('../other_files/audio/*.mp3'))
    output_path = f'../other_files/diarization_results/{output_file}.csv'

    results_dict = []
    for path in paths:
        without_extension = str.split(path.name, '.mp3')[0]
        base_diarization, improved_diarization = get_diarization_percentages(path, None, f'../other_files/cha_data/{without_extension}.cha')
        for i in range(len(possible_measures)):
            temp_dict_1 = {"percent":base_diarization[i], "type": f"base_{possible_measures[i]}"}
            temp_dict_2 = {"percent":improved_diarization[i], "type": f"improved_{possible_measures[i]}"}
        results_dict.append(temp_dict_1)
        results_dict.append(temp_dict_2)

    with open(output_path, 'w', newline='') as csvfile:
        fields = ['percent', 'type']
        writer = csv.DictWriter(csvfile, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results_dict)