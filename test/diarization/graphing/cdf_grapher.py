import argparse
from pathlib import Path

import pandas as pd
import csv
import seaborn
import matplotlib
try:
    matplotlib.use('TkAgg')
except:
    matplotlib.use('Agg')
import matplotlib.pyplot as plt

COLUMN_WIDTH = 241.14749 / 72.27
COLUMN_HEIGHT = 2
plt.rcParams.update({
    "figure.constrained_layout.use": True,
    "figure.figsize": (COLUMN_WIDTH, COLUMN_HEIGHT),
    "font.size": 8,
    "hatch.linewidth": 0.5,
    "legend.fontsize": 7,
    "legend.framealpha": 0.5,
    "lines.linewidth": 1.0,
    "lines.markersize": 4.0,
    "savefig.dpi": 300,
})

if __name__ == "__main__":
    # Taking in command line args
    parser = argparse.ArgumentParser(
        prog='cdf_grapher',
        description="A Script that graphs a cdf function from data"
    )
    parser.add_argument('-d', '--data', required=False, help='Usually left empty. The csv file to graph. '
                                                             'Uses all csv files in other_files/diarization_results if left empty.')
    parser.add_argument('-f', '--figure_export_name', required=False)
    parser.add_argument('-his', '--histogram', action='store_true', help='Flag to make a histogram instead')
    parser.add_argument('-m', '--measure', type=str, required=True, help='What stat we are using for comparing files')
    parser.add_argument('-t', '--type', type=str, required=True, help='What models we are comparing')

    args = vars(parser.parse_args())
    data = args['data']
    figure_export_name = args['figure_export_name']
    histogram = args['histogram']
    measure = args['measure']
    types_string = args['type']
    # Categories of data
    measures = measure.split(",")
    possible_measures = {'normal':0,'normal_without_silence':1,'simplified':2, 'simplified_without_silence':3, 'diarization_error':4, 'normal_without_silence_2':5, 'silence_percent':6}
    for measure in measures:
        if measure not in possible_measures:
            print("Measure not valid")
            exit(1)

    # Variable initialization
    data_frames = []
    possible_measures = dict()
    data_wrapper = []
    counter = 0

    possible_types = {'base':'Pyannote model', 'improved':'Paper model', 'improved_custom':'Custom model'}
    types_of_models = types_string.split(",")
    # Assigning each measure an index in the data wrapper
    for model_type in types_of_models:
        if model_type not in possible_types:
            print("Type not valid")
            exit(1)
        for measure in measures:
            possible_measures[f'{model_type}_{measure}'] = counter
            counter += 1

    # Filling the data wrapper with empty lists
    for i in possible_measures:
        data_wrapper.append([])

    if data is None:
        # Loading in the data from all the csv files
        paths = list(Path('.').glob('../../../other_files/diarization_results/*.csv'))
        for path in paths:
            with open(path, "r") as file:
                reader = csv.reader(file)
                next(reader, None)
                for row in reader:
                    if row[1] in possible_measures:
                        data_wrapper[possible_measures[row[1]]].append(float(row[0]))
    else:
        # Loading in the data for one csv file
        file_name = data.split('/')[-1]
        file_name = file_name.replace(".csv","")
        with open(data, "r") as file:
            reader = csv.reader(file)
            next(reader, None)
            for row in reader:
                data_wrapper[possible_measures[row[1]]].append(float(row[0]))

    translation_dict_improved_multi_measure = {"improved_normal_without_silence":"Paper diarization \n un-extended",
                 "improved_simplified_without_silence":"Paper diarization \n extended"}
    # Turning data into data frames for plotting
    for i in possible_measures:
        print(i)
        if len(measures) == 1:
            type_list = i.split("_")
            if "custom" in type_list:
                temp_type = "improved_custom"
            else:
                temp_type = type_list[0]
            df = pd.DataFrame({f'{possible_types[temp_type]}': data_wrapper[possible_measures[i]]})
        else:
            if types_of_models[0] == "improved":
                df = pd.DataFrame({f'{translation_dict_improved_multi_measure[i]}:': data_wrapper[possible_measures[i]]})
            else:
                df = pd.DataFrame({f'{i}:': data_wrapper[possible_measures[i]]})
        data_frames.append(df)

    both = pd.concat(data_frames, axis=1)

    print(both)
    print(both.count())

    if histogram:
        # Histogram plotting
        plot = seaborn.displot(data=both)
        plt.title("Histogram of percentages for diarization")
        plt.xlabel("Successful diarization rate (%)")
        fig = plot.fig
        if figure_export_name is not None:
            fig.savefig(f'{figure_export_name}.pdf', format="pdf", backend="pgf")
    else:
        # CDF plotting
        plot = seaborn.ecdfplot(data=both)
        fig = plot.get_figure()
        # if "without_silence" in measures[0]:
        #     plt.xlabel("Successful diarization percentage <non-silences> (%)")
        # else:
        if "silence_percent" == measure:
            plt.xlabel("Silence detection accuracy (%)")
        else:
            plt.xlabel("Successful diarization percentage (%)")
        if figure_export_name is not None:
            fig.savefig(f'{figure_export_name}.pdf', format="pdf", backend="pgf")
    if figure_export_name is None:
        plt.show()

