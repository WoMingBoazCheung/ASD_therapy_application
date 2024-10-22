from metric_collection.language.diarize import diarize_recording as dir_rec
from metric_collection.language.diarize_improved import diarize_recording as dir_rec2
from Tools.cha_importer import create_data as create_transcription_data
from Tools.cha_importer import convert_dirization_for_test
import csv
def load_csv(file):
    with open(file, mode='r') as file:
        return_list = []
        csv_file = csv.reader(file)
        for line in csv_file:
            return_list.append((int(line[0]),int(line[1]),line[2]))
        sorted_lst = sorted(return_list, key=lambda x:x[0])
        return sorted_lst

def load_simplified_csv(file):
    sorted_lst = load_csv(file)
    new_list = []
    prev = ""
    start_time = 0
    recent_end = 0
    for i in sorted_lst:
        if prev != "" and (i[2] != prev or (i[2] == prev and i[1]-recent_end > 100)):
            new_list.append((start_time, recent_end, prev))
            start_time = i[0]
            recent_end = i[1]
            prev = i[2]
        else:
            prev = i[2]
            recent_end = i[1]
    return new_list
def get_simpler_csv(file):
    sorted_lst = file
    new_list = []
    prev = ""
    start_time = 0

    for i in sorted_lst:
        if prev != "" and i[2] != prev:
            new_list.append((start_time, i[0], prev))
            start_time = i[0]
            prev = i[2]
        else:
            prev = i[2]
    return new_list

def get_voice_at_num(lst, num):
    person_lst = set()
    for entry in lst:
        if int(entry[0]) <= num <= int(entry[1]):
            person_lst.add(entry[2])
    if len(person_lst) == 1:
        return person_lst.pop()
    elif len(person_lst) >= 2:
        return "overlap"
    else:
        return "s"

def get_percent_overlap(real_data, predicted_data, count_empty=False):
    real_data_sorted = sorted(real_data, key=lambda x:int(x[0]))
    predicted_data_sorted = sorted(predicted_data, key=lambda x:int(x[0]))
    max_ts = int(real_data_sorted[-1][1])

    counter = 0
    silence = 0
    for i in range(0,max_ts+1):
        real_voice = get_voice_at_num(real_data_sorted, i)
        predicted_voice = get_voice_at_num(predicted_data_sorted, i)
        if count_empty and real_voice == "s":
            silence += 1
        elif real_voice == predicted_voice:
            counter +=1

    return counter / (max_ts - silence + 1)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Perform diarization and test it with results')

    parser.add_argument('-i', '--audio', type=str, required=True, help='The input audio')
    parser.add_argument('-tcsv', '--test_csv', type=str, help='The test csv')
    parser.add_argument('-tcha', '--test_cha', type=str, help='The test cha')
    args = parser.parse_args()

    audio = args.audio
    csv_file = args.test_csv
    cha_file = args.test_cha

    if csv_file is not None and cha_file is not None:
        print("tcsv and tcha cannot be enabled at the same time!")
        exit(1)

    if csv_file is not None:
        normal_csv = load_csv(csv_file)
        sectional_csv = load_simplified_csv(csv_file)
    if cha_file is not None:
        transcription_data = create_transcription_data(cha_file)
        converted_list = convert_dirization_for_test(transcription_data.diarization_list, ["COD","AAC"])
        normal_csv = converted_list
        sectional_csv = converted_list

    lst_rec, speaker_num, speakers = dir_rec(audio, 2)
    speaker1 = speakers.pop()
    speaker2 = speakers.pop()
    lst_rec1v1 = []
    print(f'speaker1: {speaker1}, speaker2: {speaker2}')
    for i in lst_rec:
        if i[2] == speaker1:
            lst_rec1v1.append((i[0],i[1],"child"))
        else:
            lst_rec1v1.append((i[0],i[1],"adult"))
    lst_rec1v2 = []
    for i in lst_rec:
        if i[2] == speaker2:
            lst_rec1v2.append((i[0],i[1],"child"))
        else:
            lst_rec1v2.append((i[0],i[1],"adult"))
    lst_rec2, speaker_num2, speakers2 = dir_rec2(audio, 2)

    lst_rec1v1 = sorted(lst_rec1v1, key=lambda x:int(x[0]))
    lst_rec1v2 = sorted(lst_rec1v2, key=lambda x:int(x[0]))
    lst_rec2 = sorted(lst_rec2, key=lambda x:int(x[0]))
    if csv_file is None:
        print("From base diarization v1")
        for i in lst_rec1v1:
            print(f'{i[0]},{i[1]},{i[2]}')

        print("From base diarization v2")
        for i in lst_rec1v2:
            print(f'{i[0]},{i[1]},{i[2]}')

        print("From improved diarization")
        sorted_lst_rec2 = sorted(lst_rec2, key=lambda x:int(x[0]))
        for i in sorted_lst_rec2:
            print(f'{i[0]},{i[1]},{i[2]}')

    if csv_file is not None or cha_file is not None:
        #print(normal_csv)
        #print(sectional_csv)
        print(f'Percent overlap for lst_rec1v1 with normal csv: {get_percent_overlap(normal_csv,lst_rec1v1)}')
        print(f'EC Percent overlap for lst_rec1v1 with normal csv: {get_percent_overlap(normal_csv,lst_rec1v1, True)}')
        if csv_file:
            print(f'Percent overlap for lst_rec1v1 with sectional csv: {get_percent_overlap(sectional_csv,lst_rec1v1)}')
        print(f'Percent overlap for lst_rec1v1 with simpler csv: {get_percent_overlap(get_simpler_csv(normal_csv),get_simpler_csv(lst_rec1v1), True)}')

        print(f'Percent overlap for lst_rec1v2 with normal csv: {get_percent_overlap(normal_csv,lst_rec1v2)}')
        print(f'EC Percent overlap for lst_rec1v2 with normal csv: {get_percent_overlap(normal_csv,lst_rec1v2, True)}')
        if csv_file:
            print(f'Percent overlap for lst_rec1v2 with sectional csv: {get_percent_overlap(sectional_csv,lst_rec1v2)}')
        print(f'Percent overlap for lst_rec1v2 with simpler csv: {get_percent_overlap(get_simpler_csv(normal_csv),get_simpler_csv(lst_rec1v2), True)}')

        print(f'Percent overlap for lst_rec2 with normal csv: {get_percent_overlap(normal_csv,lst_rec2)}')
        print(f'EC Percent overlap for lst_rec2 with normal csv: {get_percent_overlap(normal_csv,lst_rec2, True)}')
        if csv_file:
            print(f'Percent overlap for lst_rec2 with sectional csv: {get_percent_overlap(sectional_csv,lst_rec2)}')
        print(f'Percent overlap for lst_rec2v2 with simpler csv: {get_percent_overlap(get_simpler_csv(normal_csv),get_simpler_csv(lst_rec2), True)}')