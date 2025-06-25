"""
A modified version of DensePose's apply_net script, which is now not
a script but more of a library for the preprocessor to use.
(Does not contain the "show" feature for visualization, if you wish to
visualize the results, please check out the runnable script.)
"""
# Copyright (c) Facebook, Inc. and its affiliates? (code is modified so idk)

import glob
import logging
import os
import torch

from detectron2.config import get_cfg
from detectron2.data.detection_utils import read_image
from detectron2.engine.defaults import DefaultPredictor
from detectron2.utils.logger import setup_logger

from densepose import add_densepose_config
from densepose.structures import DensePoseChartPredictorOutput, \
                                 DensePoseEmbeddingPredictorOutput
from densepose.utils.logger import verbosity_to_level
from densepose.vis.extractor import (
    DensePoseOutputsExtractor,
    DensePoseResultExtractor,
)

import importlib.resources as resources
from . import densepose_configs

# Logger related parameters:
LOGGER_NAME = 'despose_apply_net'
logger = logging.getLogger(LOGGER_NAME)

# Default config related parameters;
CONFIG_FILE_PATH = 'densepose_rcnn_R_101_FPN_s1x.yaml'
ML_MODEL_PATH = 'densepose_model.pkl'


def densepose_apply_net(input_path: str) -> list[dict]:
    """
    Runs DensePose on the input provided (may be an image or a directory of
    images), then returns the result.

    @param input_path : path to the input file / directory
    @return result of running DensePose on the input, for all frames
    """
    # Logger setup:
    global logger
    logger = setup_logger(name=LOGGER_NAME)
    logger.setLevel(verbosity_to_level(1))  # 0: warning; 1: info; 2: debug;

    # Model and config importation setup:
    model_resource_dir = resources.files(__package__)
    config_resource_dir = resources.files(densepose_configs)

    model_path = model_resource_dir / ML_MODEL_PATH
    algo_config_path = config_resource_dir / CONFIG_FILE_PATH

    # Loading config file for the algorithm:
    logger.info(f"Loading config from {algo_config_path}")
    opts = []  # optional options lol
    cfg = setup_config(algo_config_path, str(model_path), opts)

    # Loading model file for the algorithm:
    logger.info(f"Loading model from {model_path}")
    predictor = DefaultPredictor(cfg)

    logger.info(f"CUDA available: {torch.cuda.is_available()}")

    # Loading input data (may contain multiple image files btw):
    logger.info(f"Loading data from {input_path}")
    file_list = get_input_file_list(input_path)
    if len(file_list) == 0:
        logger.warning(f"No input images for {input_path}")
        return

    # Running the DensePose algorithm on the input data:
    results = []

    for file_name in file_list:
        # Predictor expects BGR image.
        img = read_image(file_name, format='BGR')

        # Running DensePose on one image:
        with torch.no_grad():
            outputs = predictor(img)['instances']
        logger.info("torch.cuda.memory_allocated: %fGB"%(torch.cuda.memory_allocated(0)/1024/1024/1024))
        logger.info(f"Processing image: {file_name}")

        result = {"file_name": file_name}

        if outputs.has('scores'):
            result['scores'] = outputs.get('scores').cpu()

        if outputs.has('pred_boxes'):
            result['pred_boxes_XYXY'] = (
                outputs
                .get('pred_boxes')
                .tensor
                .cpu()
            )
            if outputs.has('pred_densepose'):
                if isinstance(outputs.pred_densepose,
                              DensePoseChartPredictorOutput):
                    extractor = DensePoseResultExtractor()
                elif isinstance(outputs.pred_densepose,
                                DensePoseEmbeddingPredictorOutput):
                    extractor = DensePoseOutputsExtractor()
                temp_lst = extractor(outputs)[0]

                # Early extraction to prevent GPU memory failures
                result['pred_densepose'] = [i.labels.cpu().numpy() for i in temp_lst]

        results.append(result)

    # Returning the output data:
    logger.info("Results obtained and about to return from apply_net.")
    return results


def setup_config(config_path, model_path, opts: list[str]):
    """
    Helper function for run_apply_net, sets up the config for DensePose.
    """
    cfg = get_cfg()
    add_densepose_config(cfg)
    cfg.merge_from_file(config_path)
    # cfg.merge_from_list(args.opts)
    if opts:
        cfg.merge_from_list(opts)
    cfg.MODEL.WEIGHTS = model_path

    # Extra code for CPU compatibility in case GPU is unavailable (CRUCIAL)
    if not torch.cuda.is_available():
        cfg.MODEL.DEVICE = "cpu"

    cfg.freeze()
    return cfg


def get_input_file_list(input_path: str):
    """
    Helper function for run_apply_net, finds all individual input files.
    """
    if os.path.isdir(input_path):
        file_list = [
            os.path.join(input_path, fname)
            for fname in os.listdir(input_path)
            if os.path.isfile(os.path.join(input_path, fname))
        ]
    elif os.path.isfile(input_path):
        file_list = [input_path]
    else:
        file_list = glob.glob(input_path)
    return file_list
