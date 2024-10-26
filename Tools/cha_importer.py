"""
Dataclass for a cha file.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
import re


@dataclass
class TranscriptionData:
    """
    Dataclass for keeping track of all the data for one patient.
    """
    cha_list: list
    diarization_list: list
    participants: list  # participants in the audio

def create_data(file: str):
    with open(file) as cha_file:
        cha_list = []
        dirarization_list = []
        participants = []
        ignore_symbols = {"%mor", "%gra", "%xnar", "%xcoh"}

        for line in cha_file:
            if "how" in line:
                a = 2
                pass
            line = re.sub('\n', '', line)
            line = re.sub('\t', '', line)
            first_symbol_check = re.match("(\\*.*?):", line)
            if "@Participants" in line:
                people = line.split("@Participants:")[1]
                people_bindings = people.split(",")
                for people_binding in people_bindings:
                    participants.append(tuple(people_binding.strip().split(" ")))
            elif first_symbol_check is not None:
                structure_list = []
                first_symbol = first_symbol_check.group(1)
                split_on_colon = re.split("\\*.*?:", line,1)
                if "\x15" in line:
                    split_on_unknown_chr = split_on_colon[1].split("\x15")
                    structure_list.append(first_symbol)
                    dirization_window = split_on_unknown_chr[1]
                    dirization_tuple = tuple(dirization_window.split("_"))
                    structure_list.append(dirization_tuple)
                else:
                    structure_list.append(split_on_colon[1])
                cha_list.append(structure_list)
                dirarization_list.append(structure_list)
            else:
                cha_list.append([line])
    return TranscriptionData(cha_list,dirarization_list,participants)

def convert_dirization_for_test(dir_list, excluded_speakers):
    converted_list = []
    for line in dir_list:
        if "CHI" in line[0]:
            converted_list.append((int(line[1][0]),int(line[1][1]),"child"))
        elif not any (excluded_speaker in line[0] for excluded_speaker in excluded_speakers):
            converted_list.append((int(line[1][0]),int(line[1][1]),"adult"))
    return converted_list

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='Import a cha file')

    parser.add_argument('-c', '--cha_file', required=True, type=str, help='The input cha file')
    args = parser.parse_args()

    data = create_data(args.cha_file)
    converted_list = convert_dirization_for_test(data.diarization_list, ["COD","AAC"])