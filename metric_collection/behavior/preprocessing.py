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
import numpy as np
import importlib.resources as resources

import imageio.v3 as iio
from PIL import Image
import torchvision.transforms as transforms

from ..helpers import sperical_to_cantesian_vec

from .detection.densepose_apply_net import densepose_apply_net
from .detection.densepose_postprocessing import process_densepose_result

from .gaze_estimation.gaze360.model import GazeLSTM
from .gaze_estimation import gaze360

# from .gaze_estimation.kyoto_gazenet.models.gazenet import GazeNet
# from .gaze_estimation import kyoto_gazenet

DEFAULT_GAZE360_MODEL_PATH = 'gaze360_model.pth.tar'
DEFAULT_GAZENET_MODEL_PATH = 'gazenet_model.pth'


def preprocess_video(file_path: str, use_body_position: bool = False):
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

    # Note that the average fps data is expressed in the format 'int/int'.
    # avg_fps_strings = video_metadata['avg_frame_rate'].split('/')
    # avg_fps = int(avg_fps_strings[0]) / int(avg_fps_strings[1])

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
    # TODO: If need to use KyotoU algorithm, then need to add body
    # bounding box too.
    dp_data = process_densepose_result(dp_raw_data, num_frame_digits)

    # Step 4: Apply the appropriate gaze estimation algorithm on the data.
    if not use_body_position:
        result = gaze360_algorithm(dp_data, file_path)
    else:
        result = kyoto_uni_algorithm(dp_data)  # TODO: implement

    # Before Returning: Gather some metadata about the video so that
    # the metric algorithms can use them.
    video_fps = iio.immeta(file_path, plugin='pyav')['fps']

    video_metadata_dict = {
        'num_frames': num_frames,
        'fps': video_fps,
        'running_time_sec': num_frames / video_fps,
    }

    return video_metadata_dict, result


@torch.no_grad()  # CRUCIAL!!! Otherwise RAM usage blows up.
def gaze360_algorithm(densepose_data, video_path):
    """
    Helper function to preprocess_video, that uses the Gaze360 algorithm.
    """
    # Step 1: Load Gaze360 model.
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

    # Step 2: Prepare for running Gaze360.
    video_fps = iio.immeta(video_path, plugin='pyav')['fps']
    # Gaze 360 requires multiple images adjacent to the frame to analyze it,
    # this is the number representing the gap between a group of frames.
    gap = max(int(video_fps) // 8, 1)

    # Image normalization helper object from torchvision:
    image_normalize = transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )

    gaze360_result = {}

    # Step 3: Loop through all the video frames to analyze them.
    # NOTE: Can further optimize it by looping through the frames already
    # obtained via ffmpeg, but beed to make sure that the temp directory is
    # available during this process.
    frames = iio.imread(video_path, plugin='pyav')

    for frame_index, frame in enumerate(frames):
        # Skip the frame if it has no people in it.
        if frame_index not in densepose_data.keys():
            continue

        gaze360_result[frame_index] = {}

        for person_id in densepose_data[frame_index].keys():
            # Max 7 images, each with 3 channels, of size 224 x 224:
            input_images = torch.zeros(7, 3, 224, 224)
            image_count = 0

            # Gather adjacent images:
            for j in range(frame_index - 3 * gap, frame_index + 4 * gap, gap):
                if j in densepose_data and person_id in densepose_data[j]:
                    new_image = Image.fromarray(frames[j], 'RGB')
                    bbox, eyes, _ = densepose_data[j][person_id]
                else:
                    new_image = Image.fromarray(frames[frame_index], 'RGB')
                    bbox, eyes, _ = densepose_data[frame_index][person_id]

                # Cropping out the headbox:
                new_image = new_image.crop(
                    (bbox[0], bbox[1], bbox[2], bbox[3])
                )

                # Normalize and resize the image before adding it to images:
                input_images[image_count, :, :, :] = image_normalize(
                    transforms.ToTensor()(
                        transforms.Resize((224, 224))(new_image)
                    )
                )
                image_count += 1

            bbox, eyes, _ = densepose_data[frame_index][person_id]
            bbox = np.asarray(bbox).astype(int)

            # Apply model on input:
            print(f"[INFO] About to run Gaze360 on frame {frame_index}")

            if torch.cuda.is_available():
                # Outputs an angular vector, and angular variance.
                vec, var = model(input_images.view(1, 7, 3, 224, 224).cuda())
            else:
                vec, var = model(input_images.view(1, 7, 3, 224, 224).cpu())

            gaze = sperical_to_cantesian_vec(vec).detach().numpy()
            gaze = gaze.reshape((-1))  # ensure it's an array just in case
            gaze[0] = -gaze[0]

            # Fix eye position to be relative to original image size:
            eyes = np.asarray(eyes).astype(float)
            eyes[0] = eyes[0] / float(frames[frame_index].shape[1])
            eyes[1] = eyes[1] / float(frames[frame_index].shape[0])

            gaze360_result[frame_index][person_id] = {
                # Relative eye position, values in range [0, 1],
                # format is [X, Y], where X axis runs horizonally left to right
                # and Y axis runs vertically from top to bottom.
                'eye_position': eyes,

                # 3D gaze unit vector with length 1, format is [X, Y, Z],
                # where X axis runs left to right, origin point at eye position
                #     (at least it should be the case)
                # where Y axis runs BOTTOM TO UP, origin point at eye position;
                # where Z axis runs outward to inward;
                # (Z = -1 means directly looking at camera, 1 means facing
                # directly away from the camera)
                'gaze_direction': gaze,

                'gaze_direction_spherical': vec.cpu().detach().numpy(),

                'gaze_direction_angular_variance': var.cpu().detach().numpy(),
            }

    return gaze360_result


@torch.no_grad()  # CRUCIAL!!!
def kyoto_uni_algorithm(densepose_data):
    """
    Helper Function to preprocess_video, that uses the algorithm provided by
    Kyoto University.
    """

    # Step 1: Load the ML model.
    # (n_frames is a hyper-parameter: the # of adjacent frames to process)
    # model = GazeNet(n_frames=7)
    #
    # model_resource_dir = resources.files(kyoto_gazenet)
    # model_path = model_resource_dir / DEFAULT_GAZENET_MODEL_PATH
    #
    # checkpoint = torch.load(model_path, map_location='cpu')
    #
    # model.load_state_dict(checkpoint['state_dict'])

    pass  # TODO implement
