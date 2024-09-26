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
import math

import imageio.v3 as iio
from PIL import Image
import torchvision.transforms as transforms
from macholib.macho_dump import print_file

from ..helpers import sperical_to_cantesian_vec

from .detection.densepose_apply_net import densepose_apply_net
from .detection.densepose_postprocessing import process_densepose_result

from .gaze_estimation.gaze360.model import GazeLSTM
from .gaze_estimation import gaze360

from .gaze_estimation.kyoto_gazenet.models.gazenet import GazeNet
from .gaze_estimation import kyoto_gazenet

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
    dp_data = process_densepose_result(dp_raw_data, num_frame_digits)

    # Step 4: Apply the appropriate gaze estimation algorithm on the data.
    if not use_body_position:
        result = gaze360_algorithm(dp_data, file_path)
    else:
        result = kyoto_uni_algorithm(dp_data, file_path)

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
    # Note: Can further optimize it by looping through the frames already
    # obtained via ffmpeg, but beed to make sure that the temp directory is
    # available during this process.
    frames = iio.imread(video_path, plugin='pyav')
    try:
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
                        # (X-left, Y-upper, X-right, Y-lower)
                        (bbox[0], bbox[1], bbox[2], bbox[3])
                    )

                    # Normalize and resize the image before adding it to images:
                    input_images[image_count, :, :, :] = image_normalize(
                        transforms.ToTensor()(
                            transforms.Resize((224, 224))(new_image)
                        )
                    )
                    image_count += 1

                # bbox, eyes, _ = densepose_data[frame_index][person_id]
                # bbox = np.asarray(bbox).astype(int)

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
                    # where Y axis runs BOTTOM TO UP, origin point at eye position
                    # where Z axis runs outward to inward
                    # (Z = -1 means directly looking at camera, 1 means facing
                    # directly away from the camera)
                    'gaze_direction': gaze,

                    'gaze_direction_spherical': vec.cpu().detach().numpy(),

                    'gaze_angular_variance': var.cpu().detach().numpy()[0][0],
                }
    except:
        # Hacky way of dealing with an out-of-bounds error. Will fix later
        print(f'Error with: {frame_index}')
        return gaze360_result
    return gaze360_result


@torch.no_grad()  # CRUCIAL!!!
def kyoto_uni_algorithm(densepose_data, video_path):
    """
    Helper Function to preprocess_video, that uses the algorithm provided by
    Kyoto University.
    """

    # Step 1: Load the ML model.
    # (n_frames is a hyper-parameter: the # of adjacent frames to process)
    model = GazeNet(n_frames=7)

    model_resource_dir = resources.files(kyoto_gazenet)
    model_path = model_resource_dir / DEFAULT_GAZENET_MODEL_PATH

    if torch.cuda.is_available():
        checkpoint = torch.load(model_path)
        model.cuda()
    else:
        checkpoint = torch.load(model_path, map_location='cpu')

    model.load_state_dict(checkpoint['state_dict'])

    # Step 2: Prepare for running GazeNet.
    # video_fps = iio.immeta(video_path, plugin='pyav')['fps']

    # Image normalization helper object from torchvision:
    image_normalize = transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )

    gazenet_result = {}

    # Step 3: Loop through all the video frames to analyze them.
    # (same note as above)
    frames = iio.imread(video_path, plugin='pyav')

    for frame_index, frame in enumerate(frames):
        # Skip the frame if it has no people in it.
        if frame_index not in densepose_data.keys():
            continue

        gazenet_result[frame_index] = {}

        for person_id in densepose_data[frame_index].keys():

            # Max 7 images, each with 3 channels, of size 256 x 192,
            # (which is different from Gaze360 btw) also includes
            # binary head masks for each image (1 == head pixel), and 2D
            # body movement velocity for each frame (can be 0 in testing)
            input_images = torch.zeros(7, 3, 256, 192)
            input_head_masks = torch.zeros(7, 1, 256, 192)
            input_body_dvs = torch.zeros(7, 2)  # (not calculated for now)

            image_count = 0
            consecutive_frame_start_index = 0  # useful for obtaining dv later

            # Gather adjacent images & create head masks for those images:
            # (Note that this time we are starting from the frame itself,
            # and going forward 7 frames, according to gazenet/dataloader/gafa)
            for j in range(frame_index, frame_index + 7, 1):  # interval is 1

                if j in densepose_data and person_id in densepose_data[j]:
                    new_image = Image.fromarray(frames[j], 'RGB')
                    bbox_head, eyes, bbox_body = densepose_data[j][person_id]
                    valid_consecutive_frame = True
                else:
                    new_image = Image.fromarray(frames[frame_index], 'RGB')
                    bbox_head, eyes, bbox_body = \
                        densepose_data[frame_index][person_id]
                    valid_consecutive_frame = False

                # Cropping out the body bounding box, resize and normalize it:
                new_image = new_image.crop(
                    # (X-left, Y-upper, X-right, Y-lower)
                    (bbox_body[0], bbox_body[1], bbox_body[2], bbox_body[3])
                )
                new_image = image_normalize(
                    transforms.ToTensor()(
                        transforms.Resize((256, 192))(new_image)
                    )
                )

                # Creating a new head mask for the cropped image:
                # (HEIGHT/Y-axis of 256 and WIDTH/X-axis of 192)
                new_head_mask = torch.zeros(1, 256, 192)

                # Real original sizes of the body bounding box in pixels:
                # (the abs is not needed but just putting here as a failsafe)
                bodybox_X_size = abs(bbox_body[2] - bbox_body[0])
                bodybox_Y_size = abs(bbox_body[3] - bbox_body[1])

                # Note: we cannot guarantee that the headbox will be perfectly
                # within the bodybox, thus the calculation considers it:
                # Formula: coord_offset / bodybox_axis_size * resized_axis_size
                mask_X_left = math.floor(
                    max(bbox_head[0] - bbox_body[0], 0) / bodybox_X_size * 192
                )
                mask_Y_upper = math.floor(
                    max(bbox_head[1] - bbox_body[1], 0) / bodybox_Y_size * 256
                )
                mask_X_right = math.ceil(
                    max(bbox_head[2] - bbox_body[0], 0) / bodybox_X_size * 192
                )
                mask_Y_lower = math.ceil(
                    max(bbox_head[3] - bbox_body[1], 0) / bodybox_Y_size * 256
                )
                new_head_mask[:,
                              mask_Y_upper:mask_Y_lower,
                              mask_X_left:mask_X_right] = 1

                # Normalize and resize the image before adding it to image list
                # (and also adds head mask to list of head masks).
                # Note: adds image to beginning if not valid consecutive frame.
                # (an invalid consecutive frame is the same as the root frame)
                if valid_consecutive_frame:
                    # Add the frame normally at the last position
                    input_images[image_count, :, :, :] = new_image
                    input_head_masks[image_count, :, :, :] = new_head_mask
                    image_count += 1
                else:
                    # First move all the existing frams by 1 position
                    for temp_i in range(image_count - 1, -1, -1):
                        # loops from (image_count - 1) to 0, moves each image
                        # at index temp_i to (temp_i + 1)
                        input_images[temp_i + 1, :, :, :] = \
                            input_images[temp_i, :, :, :]
                        input_head_masks[temp_i + 1, :, :, :] = \
                            input_head_masks[temp_i, :, :, :]

                    # Then add the invalid frame to index 0
                    input_images[0, :, :, :] = new_image
                    input_head_masks[0, :, :, :] = new_head_mask
                    image_count += 1
                    consecutive_frame_start_index += 1

            # Apply model on input:
            print(f"[INFO] About to run GazeNet on frame {frame_index}")

            if torch.cuda.is_available():
                images = input_images.cuda().unsqueeze(0)
                head_masks = input_head_masks.cuda().unsqueeze(0)
                dvs = input_body_dvs.cuda().unsqueeze(0)
                gaze_result, _, _ = model(images, head_masks, dvs)
            else:
                images = input_images.cpu().unsqueeze(0)
                head_masks = input_head_masks.cpu().unsqueeze(0)
                dvs = input_body_dvs.cpu().unsqueeze(0)
                gaze_result, _, _ = model(images, head_masks, dvs)

            # Fix eye position to be relative to original image size:
            eyes = np.asarray(eyes).astype(float)
            eyes[0] = eyes[0] / float(frames[frame_index].shape[1])
            eyes[1] = eyes[1] / float(frames[frame_index].shape[0])

            gaze_direction = gaze_result['direction'][0].cpu().detach().numpy()
            gaze_confidence = gaze_result['kappa'][0].cpu().detach().numpy()

            # Original algorithm returns gaze directions of all input frames,
            # but the final result only needs the first frame's result.
            # (the frame that we're actually calculating the result for)
            gazenet_result[frame_index][person_id] = {
                # Relative eye position, values in range [0, 1],
                # format is [X, Y], where X axis runs horizonally left to right
                # and Y axis runs vertically from top to bottom.
                'eye_position': eyes,

                # The gaze direction returned is already cartesian.
                # 3D gaze unit vector with length 1, format is [X, Y, Z],
                # (the X, Y, Z values can be negative or positive)
                # where X axis runs left to right, origin point at eye position
                # where Y axis runs TOP TO BOTTOM, origin point at eye position
                # where Z axis runs outward to inward
                # (Z = -1 means directly looking at camera, 1 means facing
                # directly away from the camera)
                'gaze_direction': gaze_direction[0],

                'gaze_confidence': gaze_confidence[0],
            }

    return gazenet_result
