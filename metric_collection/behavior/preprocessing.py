"""
Functions for preprocessing the video recording of a therapy session,
transforming it into a frame-by-frame, per person gaze estimation from which
different metrics can be obtained.
"""

import torch
import tempfile
from pathlib import Path
import json
from ffmpeg import FFmpeg

from .detection.densepose_apply_net import densepose_apply_net
from .detection.densepose_postprocessing import process_densepose_result
from .gaze_estimation.gaze360.model import GazeLSTM

import importlib.resources as resources
from .gaze_estimation import gaze360

DEFAULT_GAZE360_MODEL_PATH = 'gaze360_model.pth.tar'


def preprocess_video(file_path: str, use_body_position: bool = False):
    """
    Preprocesses a given video into gaze direction data (& more) for
    metric extrapolation.

    @param file_path file path to the video recording that is to be processed
                     (assume that the file exists and is a valid video file)
    @param use_body_position incorporate body position in gaze estimation,
                             affects the algorithm being used
    """
    # Step 0: Gather metadata of the video that we are about to process.
    ffprobe = (
        FFmpeg(executable='ffprobe')
        .input(file_path, print_format='json', show_streams=None)
    )
    metadata = json.loads(ffprobe.execute())
    video_metadata = metadata['streams'][0]  # isolating video stream

    num_frames = int(video_metadata['nb_frames'])
    num_frame_digits = len(str(num_frames))  # for file naming purposes

    # Note that the average fps data is expressed in the format 'int/int'.
    avg_fps_strings = video_metadata['avg_frame_rate'].split('/')
    avg_fps = int(avg_fps_strings[0]) / int(avg_fps_strings[1])  # may be float

    # Step 1: Covert the video into all its frames, and store them in a
    # temporary directory. (also needed for all the remaining steps)
    with tempfile.TemporaryDirectory() as tempdir_name:
        ffmpeg = (
            FFmpeg()
            .option('y')
            .input(file_path)
            .output(Path(tempdir_name) / f"frame%0{num_frame_digits}d.jpg")
            # %0{num}d makes the frame number zero-padded to {num} digits
        )
        ffmpeg.execute()

        # Step 2: Run DensePose's apply_net function on the directory
        # containing the frames.
        dp_raw_data = densepose_apply_net(tempdir_name)

        # Step 3: Postprocess the raw data from the DensePose algorithm
        # to get the head boxes & eye positions of all the people in all
        # the frames.
        dp_data = process_densepose_result(dp_raw_data, num_frame_digits)

        # Step 4: Apply the appropriate gaze estimation algorithm on the data.
        # if not use_body_position:
        #     result = gaze360_algorithm(densepose_data)
        # else:
        #     result = kyoto_uni_algorithm(densepose_data)  # TODO: implement

    return dp_data  # TODO temp


def gaze360_algorithm():
    """
    Helper function to preprocess_video, that uses the Gaze360 algorithm.
    """
    model = GazeLSTM()

    model_resource_dir = resources.files(gaze360)
    model_path = model_resource_dir / DEFAULT_GAZE360_MODEL_PATH

    if torch.cuda.is_available():
        model = torch.nn.DataParallel(model).cuda()
        checkpoint = torch.load(model_path)
    else:
        model = torch.nn.DataParallel(model).cpu()
        checkpoint = torch.load(model_path, map_location='cpu')
    # model.cuda() or model.cpu() can be printed for debugging purposes btw
    # (Also note that in Python, an if-else block does not create a new scope.)

    model.load_state_dict(checkpoint['state_dict'])
    # print(model.eval())

    # TODO: Input post-processed data from DensePose into the model to obtain
    # gaze directions / vectors for each person in each relevant frame.
    pass


def kyoto_uni_algorithm():
    """
    Helper Function to preprocess_video, that uses the algorithm provided by
    Kyoto University.
    """

    pass
