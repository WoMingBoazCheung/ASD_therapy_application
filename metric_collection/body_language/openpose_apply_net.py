import os
import json
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Union
import logging

# You'll need to install and import your OpenPose library
# This example assumes you're using the python OpenPose bindings
try:
    import pyopenpose as op
except ImportError:
    print("OpenPose not installed. Please install OpenPose Python bindings.")
    op = None

def setup_openpose_params(model_folder: str = None) -> Dict:
    """
    Setup OpenPose parameters
    
    @param model_folder: Path to OpenPose models directory
    @return: OpenPose parameters dictionary
    """
    params = dict()
    
    # Default model folder (adjust path as needed)
    if model_folder is None:
        model_folder = "path/to/openpose/models"  # Update this path
    
    params["model_folder"] = model_folder
    params["face"] = False  # Set to True if you want face keypoints
    params["hand"] = False  # Set to True if you want hand keypoints
    params["body"] = 1  # BODY_25 model
    params["number_people_max"] = -1  # No limit on number of people
    params["render_threshold"] = 0.05
    params["alpha_pose"] = 0.6
    
    return params

def get_input_file_list(input_path: str) -> List[str]:
    """
    Get list of image files from input path
    
    @param input_path: Path to file or directory
    @return: List of image file paths
    """
    supported_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    
    if os.path.isfile(input_path):
        if Path(input_path).suffix.lower() in supported_extensions:
            return [input_path]
        else:
            return []
    elif os.path.isdir(input_path):
        file_list = []
        for ext in supported_extensions:
            file_list.extend(Path(input_path).glob(f'*{ext}'))
            file_list.extend(Path(input_path).glob(f'*{ext.upper()}'))
        return [str(f) for f in sorted(file_list)]
    else:
        return []

def format_openpose_output(datum, file_name: str) -> Dict:
    """
    Format OpenPose output to match the expected JSON structure
    
    @param datum: OpenPose datum object
    @param file_name: Name of the processed file
    @return: Formatted dictionary
    """
    result = {
        "version": 1.3,
        "people": []
    }
    
    if datum.poseKeypoints is not None and datum.poseKeypoints.size > 0:
        # datum.poseKeypoints shape: [num_people, num_keypoints, 3] (x, y, confidence)
        num_people = datum.poseKeypoints.shape[0]
        
        for person_idx in range(num_people):
            person_data = {
                "person_id": [-1],  # OpenPose doesn't track IDs by default
                "pose_keypoints_2d": [],
                "face_keypoints_2d": [],
                "hand_left_keypoints_2d": [],
                "hand_right_keypoints_2d": [],
                "pose_keypoints_3d": [],
                "face_keypoints_3d": [],
                "hand_left_keypoints_3d": [],
                "hand_right_keypoints_3d": []
            }
            
            # Flatten pose keypoints (x, y, confidence for each keypoint)
            pose_keypoints = datum.poseKeypoints[person_idx].flatten().tolist()
            person_data["pose_keypoints_2d"] = pose_keypoints
            
            # Add face keypoints if available
            if hasattr(datum, 'faceKeypoints') and datum.faceKeypoints is not None:
                if datum.faceKeypoints.size > 0 and person_idx < datum.faceKeypoints.shape[0]:
                    face_keypoints = datum.faceKeypoints[person_idx].flatten().tolist()
                    person_data["face_keypoints_2d"] = face_keypoints
            
            # Add hand keypoints if available
            if hasattr(datum, 'handKeypoints') and datum.handKeypoints is not None:
                if len(datum.handKeypoints) > 0:
                    # Left hand
                    if datum.handKeypoints[0].size > 0 and person_idx < datum.handKeypoints[0].shape[0]:
                        left_hand = datum.handKeypoints[0][person_idx].flatten().tolist()
                        person_data["hand_left_keypoints_2d"] = left_hand
                    
                    # Right hand
                    if len(datum.handKeypoints) > 1 and datum.handKeypoints[1].size > 0:
                        if person_idx < datum.handKeypoints[1].shape[0]:
                            right_hand = datum.handKeypoints[1][person_idx].flatten().tolist()
                            person_data["hand_right_keypoints_2d"] = right_hand
            
            result["people"].append(person_data)
    
    return result

def openpose_apply_net(input_path: str, model_folder: str = None) -> List[Dict]:
    """
    Run OpenPose on the input provided (may be an image or a directory of
    images), then returns the result.
    
    @param input_path: path to the input file / directory
    @param model_folder: path to OpenPose models directory
    @return: a list of openpose dict on the input, for all frames
    """
    if op is None:
        raise ImportError("OpenPose not available. Please install OpenPose Python bindings.")
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Setup OpenPose
    params = setup_openpose_params(model_folder)
    
    try:
        # Initialize OpenPose
        opWrapper = op.WrapperPython()
        opWrapper.configure(params)
        opWrapper.start()
        
        # Get input files
        file_list = get_input_file_list(input_path)
        if not file_list:
            logger.warning(f"No input images found for {input_path}")
            return []
        
        results = []
        
        for file_name in file_list:
            logger.info(f"Processing image: {file_name}")
            
            # Read image
            image = cv2.imread(file_name)
            if image is None:
                logger.warning(f"Could not read image: {file_name}")
                continue
            
            # Create datum
            datum = op.Datum()
            datum.cvInputData = image
            
            # Process image
            opWrapper.emplaceAndPop(op.VectorDatum([datum]))
            
            # Format output
            result = format_openpose_output(datum, file_name)
            result["file_name"] = file_name  # Add file name to result
            results.append(result)
        
        return results
        
    except Exception as e:
        logger.error(f"Error in OpenPose processing: {str(e)}")
        return []
    
    finally:
        # Cleanup
        if 'opWrapper' in locals():
            opWrapper.stop()

# Alternative implementation using OpenPose command line (if Python bindings not available)
def openpose_apply_net_cli(input_path: str, openpose_dir: str = None) -> List[Dict]:
    """
    Alternative implementation using OpenPose command line interface
    
    @param input_path: path to the input file / directory
    @param openpose_dir: path to OpenPose installation directory
    @return: a list of openpose dict on the input, for all frames
    """
    import subprocess
    import tempfile
    
    if openpose_dir is None:
        openpose_dir = "path/to/openpose"  # Update this path
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Get input files
    file_list = get_input_file_list(input_path)
    if not file_list:
        logger.warning(f"No input images found for {input_path}")
        return []
    
    results = []
    
    with tempfile.TemporaryDirectory() as temp_dir:
        for file_name in file_list:
            logger.info(f"Processing image: {file_name}")
            
            # OpenPose command
            cmd = [
                os.path.join(openpose_dir, "bin", "OpenPoseDemo.exe"),
                "--image_dir", os.path.dirname(file_name),
                "--write_json", temp_dir,
                "--display", "0",
                "--render_pose", "0"
            ]
            
            try:
                # Run OpenPose
                subprocess.run(cmd, check=True, capture_output=True)
                
                # Read JSON output
                json_file = os.path.join(temp_dir, 
                                       os.path.basename(file_name).split('.')[0] + "_keypoints.json")
                
                if os.path.exists(json_file):
                    with open(json_file, 'r') as f:
                        result = json.load(f)
                        result["file_name"] = file_name
                        results.append(result)
                else:
                    logger.warning(f"No JSON output found for {file_name}")
                    
            except subprocess.CalledProcessError as e:
                logger.error(f"OpenPose failed for {file_name}: {e}")
                continue
    
    return results

# Example usage
if __name__ == "__main__":
    # Example usage
    input_path = "path/to/your/images"
    
    # Using Python bindings (preferred)
    try:
        results = openpose_apply_net(input_path)
        print(f"Processed {len(results)} images")
        
        # Print first result as example
        if results:
            print("First result:")
            print(json.dumps(results[0], indent=2))
            
    except ImportError:
        # Fallback to CLI version
        print("Using CLI version...")
        results = openpose_apply_net_cli(input_path)
        print(f"Processed {len(results)} images")