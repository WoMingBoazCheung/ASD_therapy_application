import json
import pandas as pd
import numpy as np
from typing import Dict, List
from pathlib import Path
from metric_collection.body_language.gesture_metrics_processor import find_gesture_metrics
from metric_collection.body_language.movement_metrics_processer import find_movement_metrics
from metric_collection.body_language.repetitive_metrics_processor import find_repetitive_behavior_metrics
from model.person_pose import PersonPose, KeyPoint

class OpenPoseParser:
    """Parser for OpenPose JSON output files"""
    
    # OpenPose BODY_25 keypoint mapping
    KEYPOINT_NAMES = [
        'Nose', 'Neck', 'RShoulder', 'RElbow', 'RWrist',
        'LShoulder', 'LElbow', 'LWrist', 'MidHip', 'RHip',
        'RKnee', 'RAnkle', 'LHip', 'LKnee', 'LAnkle',
        'REye', 'LEye', 'REar', 'LEar', 'LBigToe',
        'LSmallToe', 'LHeel', 'RBigToe', 'RSmallToe', 'RHeel'
    ]

    FRAME_RATE = 25
    
    def __init__(self, min_confidence: float = 0.3):
        self.min_confidence = min_confidence
        self.session_data = []
        
    def parse_keypoints_2d(self, keypoints_array: List[float]) -> Dict[str, KeyPoint]:
        """Parse 2D keypoints array into structured keypoint dictionary"""
        keypoints = {}

        for i in range(0, len(keypoints_array), 3):
            if i + 2 < len(keypoints_array):
                kp_index = i // 3
                if kp_index < len(self.KEYPOINT_NAMES):
                    name = self.KEYPOINT_NAMES[kp_index]
                    keypoints[name] = KeyPoint(
                        x=keypoints_array[i],
                        y=keypoints_array[i + 1],
                        confidence=keypoints_array[i + 2]
                    )
        
        return keypoints
    
    def parse_frame(self, frame_data: Dict, frame_number: int, 
                   timestamp: float = None) -> List[PersonPose]:
        """Parse a single frame's OpenPose data"""
        if timestamp is None:
            timestamp = frame_number / self.FRAME_RATE
        
        people_poses = []
        
        for person_idx, person_data in enumerate(frame_data.get('people', [])):
            # Parse 2D pose keypoints
            keypoints_2d = person_data.get('pose_keypoints_2d', [])
            if not keypoints_2d:
                continue
                
            keypoints = self.parse_keypoints_2d(keypoints_2d)
            
            # Create PersonPose object
            person_pose = PersonPose(
                person_id=person_idx,  # Will be refined later with tracking
                keypoints=keypoints,
                frame_number=frame_number,
                timestamp=timestamp
            )
            
            people_poses.append(person_pose)
        
        return people_poses
    
    def load_session_from_directory(self, directory_path: str, 
                                   session_id: str = None,
                                   file_pattern: str = "*.json") -> pd.DataFrame:
        """Load and parse all JSON files from a directory"""
        directory = Path(directory_path)
        
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        json_files = list(directory.glob(file_pattern))
        
        if not json_files:
            raise FileNotFoundError(f"No JSON files found in {directory_path} matching pattern {file_pattern}")
        
        json_files.sort()
        
        print(f"Found {len(json_files)} JSON files in {directory_path}")
        
        if session_id is None:
            session_id = directory.name
        
        return self.load_session_data([str(f) for f in json_files], session_id)
    
    def load_session_data(self, json_files: List[str], 
                         session_id: str = None) -> pd.DataFrame:
        """Load and parse multiple JSON files into structured session data"""
        all_frames_data = []
        
        print(f"Processing {len(json_files)} JSON files...")
        
        for file_idx, json_file in enumerate(json_files):
            try:
                with open(json_file, 'r') as f:
                    frame_data = json.load(f)
                
                # Extract frame number from filename if possible
                frame_number = self._extract_frame_number(json_file, file_idx)
                
                people_poses = self.parse_frame(frame_data, frame_number)
                
                for person_pose in people_poses:
                    # Convert to flat dictionary for DataFrame
                    row_data = self._person_pose_to_dict(person_pose, session_id)
                    all_frames_data.append(row_data)
                    
            except Exception as e:
                print(f"Error processing {json_file}: {e}")
                continue
            
            # Progress indicator
            if (file_idx + 1) % 100 == 0:
                print(f"Processed {file_idx + 1}/{len(json_files)} files...")
        
        print(f"Successfully processed {len(all_frames_data)} pose detections")
        return pd.DataFrame(all_frames_data)
    
    def _extract_frame_number(self, filename: str, default: int) -> int:
        """Extract frame number from filename"""
        try:
            path = Path(filename)
            stem = path.stem
            
            # Look for numeric patterns
            import re
            numbers = re.findall(r'\d+', stem)
            if numbers:
                return int(numbers[-1])  # Take the last number found
        except:
            pass
        
        return default
    
    def _person_pose_to_dict(self, person_pose: PersonPose, 
                           session_id: str = None) -> Dict:
        """Convert PersonPose to flat dictionary for DataFrame"""
        row_data = {
            'session_id': session_id,
            'frame_number': person_pose.frame_number,
            'timestamp': person_pose.timestamp,
            'person_id': person_pose.person_id,
            'total_keypoints': len(person_pose.keypoints),
            'valid_keypoints': len(person_pose.get_valid_keypoints(self.min_confidence))
        }
        
        # Add individual keypoint data
        for kp_name, keypoint in person_pose.keypoints.items():
            row_data[f'{kp_name}_x'] = keypoint.x
            row_data[f'{kp_name}_y'] = keypoint.y
            row_data[f'{kp_name}_conf'] = keypoint.confidence
            row_data[f'{kp_name}_valid'] = keypoint.is_valid(self.min_confidence)
        
        return row_data


# Example usage and testing
def example_usage():
    """Example of how to use the OpenPose parser with directories"""
    # Initialize parser
    parser = OpenPoseParser(min_confidence=0.3)
    
    try:
        all_sessions_df = parser.load_session_from_directory(
            directory_path="sample_data/arm_swing_as/as_20583_D1_002_i",
        )
        
        if not all_sessions_df.empty:
            print(f"\nLoaded {all_sessions_df['session_id'].nunique()} sessions")
            print(f"Total frames: {all_sessions_df['frame_number'].nunique()}")
            print(f"Sessions: {all_sessions_df['session_id'].unique()}")
    
        # metrics = find_movement_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
        # metrics = find_repetitive_behavior_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
        metrics = find_gesture_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
        print(metrics)
            
    except FileNotFoundError as e:
        print(f"Multiple sessions example failed: {e}")


if __name__ == "__main__":
    example_usage()