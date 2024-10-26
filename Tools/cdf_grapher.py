import argparse
import pandas as pd
import csv
import seaborn
import matplotlib
try:
    matplotlib.use('TkAgg')
except:
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({
    "figure.constrained_layout.use": True,
    "figure.figsize": (6, 4),
    "font.size": 12,
    "hatch.linewidth": 0.5,
    "legend.fontsize": 12,
    "legend.framealpha": 0.5,
    "lines.linewidth": 1.0,
    "lines.markersize": 4.0,
    "savefig.dpi": 300,
})

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog='cdf_grapher',
        description="A Script that graphs a cdf function from data"
    )

    parser.add_argument('-d', '--data', required=True)
    parser.add_argument('-f', '--figure_export_name', required=False)
    parser.add_argument('-his', '--histogram', action='store_true')
    parser.add_argument('-m', '--measure', type=str, required=True, help='What stat we are using for comparing files')

    args = vars(parser.parse_args())
    data = args['data']
    figure_export_name = args['figure_export_name']
    histogram = args['histogram']
    measure = args['measure']

    data_frames = []
    measures = measure.split(",")
    possible_measures = {'normal':0,'normal_without_silence':1,'simplified':2, 'simplified_without_silence':3}
    for measure in measures:
        if measure not in possible_measures:
            print("Measure not valid")
            exit(1)

    new_measures = dict()

    counter = 0
    for measure in measures:
        new_measures[f'base_{measure}'] = counter
        new_measures[f'improved_{measure}'] = counter + 1
        counter += 2
    possible_measures = new_measures

    data_wrapper = []
    for i in possible_measures:
        data_wrapper.append([])

    file_name = data.split('/')[-1]
    file_name = file_name.replace(".csv","")

    with open(data, "r") as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            data_wrapper[possible_measures[row[1]]].append(float(row[0]))
    for i in possible_measures:
        print(i)
        df = pd.DataFrame({f'{i}:': data_wrapper[possible_measures[i]]})
        data_frames.append(df)

    both = pd.concat(data_frames, axis=1)

    print(both)
    print(both.count())
    if histogram:
        # for frame in data_frames:
        #     plot = seaborn.displot(data=frame)
        #     plt.title("Histogram of percentages for diarization")
        #     plt.xlabel("Successful diarization rate (%)")
        plot = seaborn.displot(data=both)
        plt.title("Histogram of percentages for diarization")
        plt.xlabel("Successful diarization rate (%)")
        fig = plot.fig
        if figure_export_name is not None:
            fig.savefig(f'{figure_export_name}.png')
    else:
        plot = seaborn.ecdfplot(data=both)
        fig = plot.get_figure()
        plt.xlabel("Successful diarization rate (%")
        if figure_export_name is not None:
            fig.savefig(f'{figure_export_name}.png')
    if figure_export_name is None:
        plt.show()

