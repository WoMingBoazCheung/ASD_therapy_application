import tempfile
from pathlib import Path
import json
from ffmpeg import FFmpeg

from metric_collection.behavior.processing import behavior_processing
from metric_collection.body_language import openpose_apply_net
from metric_collection.behavior.detection import densepose_apply_net


def preprocess_video(file_path: str, selected_metrics: list, use_body_position: bool):
    """
    Preprocesses a given video into gaze direction data (& more) for
    metric extrapolation.

    @param file_path file path to the video recording that is to be processed
                     (assume that the file exists and is a valid video file)
    @param use_body_position incorporate body position in gaze estimation,
                             affects the algorithm being used
    @return a tuple: (video metadata dicitonary, preprocessed result data)
            both of which need to be used in the metric algorithms
    """
    # Step 0: Gather metadata of the video that we are about to process.
    ffprobe = (
        FFmpeg(executable='ffprobe')
        .input(file_path, print_format='json', show_streams=None)
    )
    metadata = json.loads(ffprobe.execute())
    video_metadata = metadata['streams'][0]  # isolating video stream

    num_frames = int(video_metadata['nb_frames'])
    num_frame_digits = len(str(num_frames)) + 1  # for file naming purposes

    # Step 1: Covert the video into all its frames, and store them in a
    # temporary directory. (also needed for all the remaining steps)
    with tempfile.TemporaryDirectory() as tempdir_name:
        ffmpeg = (
            FFmpeg()
            .option('y')
            .input(file_path)
            .output(Path(tempdir_name) / f"frame%0{num_frame_digits}d.jpg")
        )
        ffmpeg.execute()

        # Step 2: Run DensePose's apply_net function on the directory
        # containing the frames.
        if 'body_language' in selected_metrics:
            dp_raw_data = openpose_apply_net(tempdir_name)
            print(dp_raw_data)
            # body_langugage_metrics = body_langugage_processing()

            

        if 'eye_contact' in selected_metrics:
            dp_raw_data = densepose_apply_net(tempdir_name)
            v_meta, video_res = behavior_processing(dp_raw_data, num_frames, num_frame_digits, file_path, use_body_position)
