
from metric_collection.language.diarize import diarize_recording as dir_rec
from metric_collection.language.diarize_improved import diarize_recording as dir_rec2
from metric_collection.language.diarize_custom import diarize_recording as dir_rec3
from metric_collection.language.diarize_threshold_custom import diarize_recording as dir_rec4
from cha_importer import create_data as create_transcription_data
from cha_importer import convert_dirization_for_test
import csv

def load_csv(file):
    """
    This function loads a csv into the list format required for diarization accuracy calculations
    :param file:
    :return:
    """
    with open(file, mode='r') as file:
        return_list = []
        csv_file = csv.reader(file)
        for line in csv_file:
            return_list.append((int(line[0]),int(line[1]),line[2]))
        sorted_lst = sorted(return_list, key=lambda x:x[0])
        return sorted_lst

def get_simpler_diarization_list(diarization):
    """
    Converts a diarization list into a form in which there is a speaker speaking at every moment
    :param diarization:
    :return:
    """
    sorted_lst = diarization
    new_list = []
    prev = ""
    start_time = 0

    prev_end = 0

    # Making the intervals fill up the entire time interval
    for i in sorted_lst:
        if prev != "" and i[2] != prev:
            middle = prev_end + int((i[0] - prev_end)/2)
            new_list.append((start_time, middle, prev))
            start_time = middle
            prev = i[2]
            prev_end = i[1]
        else:
            prev_end = i[1]
            prev = i[2]
    new_list.append((start_time, prev_end, prev))
    return new_list

def get_voice_at_num(lst, num):
    """
    Gets the voice at the specific timestamp
    :param lst:
    :param num:
    :return:
    """
    person_lst = set()

    # Gets the speakers during the timestamp
    for entry in lst:
        if int(entry[0]) <= num <= int(entry[1]):
            person_lst.add(entry[2])

    # Returns a code based on the number of speakers
    if len(person_lst) == 1:
        return person_lst.pop()
    elif len(person_lst) >= 2:
        return "overlap"
    else:
        return "s"
def add_silences_to_intervals(intervals):
    """
    Adds silence intervals between the intervals which people are speaking
    :param intervals:
    :return:
    """
    interval_set = []
    moving_counter = 0

    for interval in intervals:
        interval_start, interval_end, speaker = interval
        if interval_start - moving_counter > 0:
            interval_set.append((moving_counter,interval_start,"s"))
        interval_set.append(interval)
        moving_counter = interval_end
    return interval_set
def make_no_overlap(data):
    """
    Makes a list of intervals in data have no overlap
    :param data:
    :return:
    """
    from queue import Queue
    new_interval = []

    # Converting the intervals into segments and sorting
    for tup in data:
        new_interval.append((f'{tup[2]}_start',tup[0]))
        new_interval.append((f'{tup[2]}_end',tup[1]))
    sorted_interval = sorted(new_interval, key=lambda x:int(x[1]))

    disjoint_intervals = []
    working_set = set()
    start_queue = Queue()
    recent_start = 0
    reject_dict = dict()

    filtered_sorted_intervals = []

    # Removing intervals of the same speaker overlapping themselves
    for possible_interval in sorted_interval:
        if "start" in possible_interval[0]:
            interval_person = possible_interval[0].split("_start")[0]
            if interval_person not in reject_dict:
                reject_dict[interval_person] = 1
            else:
                reject_dict[interval_person] += 1
            if reject_dict[interval_person] == 1:
                filtered_sorted_intervals.append(possible_interval)

        if "end" in possible_interval[0]:
            interval_person = possible_interval[0].split("_end")[0]
            if interval_person not in reject_dict:
                print("error")
                exit(1)
            else:
                assert reject_dict[interval_person] > 0
                reject_dict[interval_person] -= 1
                if reject_dict[interval_person] == 0:
                    filtered_sorted_intervals.append(possible_interval)

    # Converting the segments into disjointed intervals
    for possible_interval in filtered_sorted_intervals:

        if "start" in possible_interval[0]:
            interval_person = possible_interval[0].split("_start")[0]
            if len(working_set) > 0:
                in_set = working_set.pop()
                working_set.add(in_set)
                interval_start = start_queue.get()
                disjoint_intervals.append((interval_start,int(possible_interval[1]),in_set.strip()))

            start_queue.put(int(possible_interval[1]))
            working_set.add(interval_person)

        if "end" in possible_interval[0]:
            interval_person = possible_interval[0].split("_end")[0]
            if start_queue.qsize() == 0:
                print("error")
                exit(1)

            interval_start = start_queue.get()
            if interval_start < recent_start:
                interval_start = recent_start

            if len(working_set) == 1:
                disjoint_intervals.append((interval_start,int(possible_interval[1]),interval_person.strip()))
            elif len(working_set) > 1:
                disjoint_intervals.append((interval_start,int(possible_interval[1]),'overlap'))
                start_queue.put(int(possible_interval[1]))
            else:
                print("error")
                exit(1)
            if int(possible_interval[1]) > recent_start:
                recent_start = int(possible_interval[1])
            working_set.remove(interval_person)
    return disjoint_intervals

def get_percent_overlap_2(disjoint_real_data, disjoint_predicted_data, only_real_total=False):
    """
    Gets the percent overlap of two lists assuming that each of the lists only contain disjoint intervals
    :param disjoint_real_data:
    :param disjoint_predicted_data:
    :return:
    """
    real_data_counter = 0
    predicted_data_counter = 0

    total_predictions_counter = 0
    successful_predictions_counter = 0

    # Getting the prediction correctness and total predictions done with the intervals
    while real_data_counter < len(disjoint_real_data) and predicted_data_counter < len(disjoint_predicted_data):
        real_interval_start, real_interval_end, real_speaker = disjoint_real_data[real_data_counter]
        predicted_interval_start, predicted_interval_end, predicted_speaker = disjoint_predicted_data[predicted_data_counter]

        if real_interval_end < predicted_interval_end:
            real_data_counter += 1
        else:
            predicted_data_counter += 1

        if predicted_speaker == real_speaker and ((real_interval_start <= predicted_interval_start < real_interval_end) or
                                                  (predicted_interval_start <= real_interval_start < predicted_interval_end)):
            successful_predictions_counter += min(predicted_interval_end,real_interval_end) - max(predicted_interval_start,real_interval_start)

    # Getting the total amount of predictions
    if only_real_total:
        for item in disjoint_real_data:
            interval_start, interval_end, _ = item
            assert interval_end >= interval_start
            total_predictions_counter += interval_end - interval_start
    else:
        total_list = disjoint_real_data.copy()
        total_list.extend(disjoint_predicted_data)
        total_list = make_no_overlap(total_list)
        for item in total_list:
            interval_start, interval_end, _ = item
            assert interval_end >= interval_start
            total_predictions_counter += interval_end - interval_start

    return successful_predictions_counter/total_predictions_counter
def get_diarization_error_rate(disjoint_real_data, disjoint_predicted_data):
    """
    Gets the diarization error rate of two diarizations assuming that each of the diarizations only contain disjoint intervals
    :param disjoint_real_data:
    :param disjoint_predicted_data:
    :return:
    """
    real_data_counter = 0
    predicted_data_counter = 0

    total_predictions_counter = 0
    incorrect_predictions_counter = 0

    last_real_time = disjoint_real_data[-1][1]
    last_predicted_time = disjoint_predicted_data[-1][1]

    # Padding intervals
    if last_real_time < last_predicted_time:
        disjoint_real_data.append((last_real_time,last_predicted_time,"s"))
    elif last_real_time > last_predicted_time:
        disjoint_predicted_data.append((last_predicted_time,last_real_time,"s"))

    # Getting the prediction correctness and total predictions done with the intervals
    while real_data_counter < len(disjoint_real_data) and predicted_data_counter < len(disjoint_predicted_data):
        real_interval_start, real_interval_end, real_speaker = disjoint_real_data[real_data_counter]
        predicted_interval_start, predicted_interval_end, predicted_speaker = disjoint_predicted_data[predicted_data_counter]

        if real_interval_end < predicted_interval_end:
            real_data_counter += 1
        else:
            predicted_data_counter += 1

        if predicted_speaker != real_speaker and ((real_interval_start <= predicted_interval_start < real_interval_end) or
                                                  (predicted_interval_start <= real_interval_start < predicted_interval_end)):
            incorrect_predictions_counter += min(predicted_interval_end,real_interval_end) - max(predicted_interval_start,real_interval_start)

    # Getting the total amount of predictions
    for item in disjoint_real_data:
        interval_start, interval_end, speaker = item
        assert interval_end >= interval_start
        if speaker != "s":
            total_predictions_counter += interval_end - interval_start

    return incorrect_predictions_counter/total_predictions_counter
def get_silence_percent(disjoint_real_data, disjoint_predicted_data):
    """
    Gets the silence detection accuracy percentage of two diarizations assuming that each of the diarizations only contain disjoint intervals
    :param disjoint_real_data:
    :param disjoint_predicted_data:
    :return:
    """
    real_data_counter = 0
    predicted_data_counter = 0

    total_predictions_counter = 0
    correct_predictions_counter = 0

    last_real_time = disjoint_real_data[-1][1]
    last_predicted_time = disjoint_predicted_data[-1][1]

    # Padding intervals
    if last_real_time < last_predicted_time:
        disjoint_real_data.append((last_real_time,last_predicted_time,"s"))
    elif last_real_time > last_predicted_time:
        disjoint_predicted_data.append((last_predicted_time,last_real_time,"s"))

    # Getting the prediction correctness and total predictions done with the intervals
    while real_data_counter < len(disjoint_real_data) and predicted_data_counter < len(disjoint_predicted_data):
        real_interval_start, real_interval_end, real_speaker = disjoint_real_data[real_data_counter]
        predicted_interval_start, predicted_interval_end, predicted_speaker = disjoint_predicted_data[predicted_data_counter]

        if real_interval_end < predicted_interval_end:
            real_data_counter += 1
        else:
            predicted_data_counter += 1

        if predicted_speaker == "s" and predicted_speaker == real_speaker and ((real_interval_start <= predicted_interval_start < real_interval_end) or
                                                  (predicted_interval_start <= real_interval_start < predicted_interval_end)):
            correct_predictions_counter += min(predicted_interval_end,real_interval_end) - max(predicted_interval_start,real_interval_start)

    # Getting the total amount of predictions
    for item in disjoint_real_data:
        interval_start, interval_end, speaker = item
        assert interval_end >= interval_start
        if speaker == "s":
            total_predictions_counter += interval_end - interval_start
    return correct_predictions_counter/total_predictions_counter

def get_percent_overlap(real_data, predicted_data, count_empty=False):
    """
    This function gets the percent overlap between the intervals of real_data and predicted_data.
    The algorithm is very basic, and thus very slow.
    :param real_data:
    :param predicted_data:
    :param count_empty:
    :return:
    """
    real_data_sorted = sorted(real_data, key=lambda x:int(x[0]))
    predicted_data_sorted = sorted(predicted_data, key=lambda x:int(x[0]))
    max_ts = int(real_data_sorted[-1][1])

    counter = 0
    silence = 0

    # Iterate though each second and see if the speakers in both lists are the same
    for i in range(0,max_ts+1):
        real_voice = get_voice_at_num(real_data_sorted, i)
        predicted_voice = get_voice_at_num(predicted_data_sorted, i)
        if count_empty and real_voice == "s":
            silence += 1
        elif real_voice == predicted_voice:
            counter +=1

    return counter / (max_ts - silence + 1)

def get_diarization_percentages(audio, csv_file, cha_file):
    """
    This function runs diarization on an audio file and compares the accuracy of diarization with
    transcription file (.cha file or .csv file)
    :param audio:
    :param csv_file:
    :param cha_file:
    :return:
    """
    # We can only have one file used to get diarization accuracy
    if csv_file is not None and cha_file is not None:
        print("tcsv and tcha cannot be enabled at the same time!")
        exit(1)

    # Loading in the csv file
    if csv_file is not None:
        normal_csv = load_csv(csv_file)

    # Loading in the cha file
    if cha_file is not None:
        transcription_data = create_transcription_data(cha_file)
        converted_list = convert_dirization_for_test(transcription_data.diarization_list, ["COD","AAC"])
        normal_csv = converted_list

    # Making the list of diarization samples have disjointed intervals
    normal_csv = make_no_overlap(normal_csv)

    # Diarization with the base model
    lst_rec, speaker_num, speakers = dir_rec(audio, 2)

    # Making the list of predicted diarization samples have disjointed intervals
    lst_rec = make_no_overlap(lst_rec)

    # With the first diarization model, we cannot tell which speaker is a child and which is an adult.
    # Assume that we have 2 speakers.
    if len(speakers) != 2:
        print(f"Found invalid speaker count in file {audio}")
        with open("Error.txt") as errorFile:
            errorFile.write()
    speaker1 = speakers.pop()
    speaker2 = speakers.pop()

    # Creating the diarization list assuming the first speaker form speakers is a child
    lst_rec1v1 = []
    print(f'speaker1: {speaker1}, speaker2: {speaker2}')
    for i in lst_rec:
        if i[2] == speaker1:
            lst_rec1v1.append((i[0],i[1],"child"))
        else:
            lst_rec1v1.append((i[0],i[1],"adult"))

    # Creating the diarization list assuming the second speaker form speakers is a child
    lst_rec1v2 = []
    for i in lst_rec:
        if i[2] == speaker2:
            lst_rec1v2.append((i[0],i[1],"child"))
        else:
            lst_rec1v2.append((i[0],i[1],"adult"))

    # Diarization with the new model
    lst_rec2, speaker_num2, speakers2 = dir_rec2(audio, 2)

    # Diarization with the test model
    lst_rec3, speaker_num3, speakers3 = dir_rec4(audio, 2)

    # Sorting all the diarization lists with the starting timestamp of the diarization intervals
    lst_rec1v1 = sorted(lst_rec1v1, key=lambda x:int(x[0]))
    lst_rec1v2 = sorted(lst_rec1v2, key=lambda x:int(x[0]))
    lst_rec2 = sorted(lst_rec2, key=lambda x:int(x[0]))
    lst_rec3 = sorted(lst_rec3, key=lambda x:int(x[0]))

    # Getting diarization accuracies for the different techniques of getting accuracies
    base_diarization_1 = [get_percent_overlap_2(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v1)), get_percent_overlap_2(normal_csv,lst_rec1v1,only_real_total=True),
                          get_percent_overlap_2(add_silences_to_intervals(normal_csv), get_simpler_diarization_list(lst_rec1v1)), get_percent_overlap_2(normal_csv, get_simpler_diarization_list(lst_rec1v1),only_real_total=True),
                          get_diarization_error_rate(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v1)), get_percent_overlap_2(normal_csv,lst_rec1v1),
                          get_silence_percent(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v1))]
    base_diarization_2 = [get_percent_overlap_2(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v2)), get_percent_overlap_2(normal_csv,lst_rec1v2,only_real_total=True),
                          get_percent_overlap_2(add_silences_to_intervals(normal_csv), get_simpler_diarization_list(lst_rec1v2)), get_percent_overlap_2(normal_csv, get_simpler_diarization_list(lst_rec1v2),only_real_total=True),
                          get_diarization_error_rate(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v2)), get_percent_overlap_2(normal_csv,lst_rec1v2),
                          get_silence_percent(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec1v2))]
    improved_diarization = [get_percent_overlap_2(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec2)), get_percent_overlap_2(normal_csv,lst_rec2,only_real_total=True),
                            get_percent_overlap_2(add_silences_to_intervals(normal_csv), get_simpler_diarization_list(lst_rec2)), get_percent_overlap_2(normal_csv, get_simpler_diarization_list(lst_rec2),only_real_total=True),
                            get_diarization_error_rate(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec2)), get_percent_overlap_2(normal_csv,lst_rec2),
                            get_silence_percent(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec2))]
    improved_diarization_2 = [get_percent_overlap_2(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec3)), get_percent_overlap_2(normal_csv,lst_rec3,only_real_total=True),
                              get_percent_overlap_2(add_silences_to_intervals(normal_csv), get_simpler_diarization_list(lst_rec3)), get_percent_overlap_2(normal_csv, get_simpler_diarization_list(lst_rec3),only_real_total=True),
                              get_diarization_error_rate(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec3)), get_percent_overlap_2(normal_csv,lst_rec3),
                              get_silence_percent(add_silences_to_intervals(normal_csv),add_silences_to_intervals(lst_rec3))]
    # Getting the correct diarization list for dir_rec as one of them is correct
    if base_diarization_1[1] > base_diarization_2[1]:
        return base_diarization_1,improved_diarization, improved_diarization_2
    else:
        return base_diarization_2,improved_diarization, improved_diarization_2

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Perform diarization and test the diarization accuracy')

    parser.add_argument('-i', '--audio', type=str, required=True, help='Audio file name')
    parser.add_argument('-tcsv', '--test_csv', type=str, help='The test csv')
    parser.add_argument('-tcha', '--test_cha', type=str, help='The test cha')
    args = parser.parse_args()

    audio = args.audio
    csv_file = args.test_csv
    cha_file = args.test_cha
    assert cha_file is not None or csv_file is not None

    print("starting diarization")
    base_dirization, improved_diarization, improved_diarization_2 = get_diarization_percentages(audio, csv_file, cha_file)
    possible_measures = {0:'normal',1:'normal_without_silence',2:'simplified', 3:'simplified_without_silence', 4:'diarization_error', 5:'normal_without_silence_2', 6:'silence_percent'}
    measure_translation = {'normal':'accuracy with silences','normal_without_silence':"accuracy without silences",
    'simplified':'accuracy with silences on extended diarization intervals', 'simplified_without_silence':'accuracy without silences on enxtended diarization intervals',
     'diarization_error':'diarization error', 'normal_without_silence_2':'alternate calculation for accuracy without silences' , 'silence_percent':'accuracy of guessing silences'}

    for i in range(len(possible_measures)):
        print(f"Pyannote:{measure_translation[possible_measures[i]]}. Percent: {base_diarization[i],}")
        print(f"Paper:{measure_translation[possible_measures[i]]}. Percent: {improved_diarization[i],}")
        print(f"Custom:{measure_translation[possible_measures[i]]}. Percent: {improved_diarization_2[i],}")
