import subprocess
if __name__ == "__main__":
    """
    This script makes all the graphs used in the report "Improving Child-Adult Speaker Diarization During
    Non-Silent Segments"
    """

    cmds = ["python3 cdf_grapher.py -m normal -f pyannote_vs_paper -t base,improved",
            "python3 cdf_grapher.py -m normal_without_silence -f pyannote_vs_paper_non_silence -t base,improved",
            "python3 cdf_grapher.py -m normal_without_silence,simplified_without_silence -f simplified_improved_non_silence -t improved",
            "python3 cdf_grapher.py -m normal -f all_3_normal -t base,improved,improved_custom",
            "python3 cdf_grapher.py -m normal_without_silence -f all_3_non_silence -t base,improved,improved_custom",
            "python3 box_plotter.py -m normal_without_silence -f all_3_non_silence_boxplot",
            "python3 cdf_grapher.py -m silence_percent -t base,improved,improved_custom -f silence_accuracy"]

    for cmd in cmds:
        print(cmd)
        proc = subprocess.Popen(cmd, shell=True)