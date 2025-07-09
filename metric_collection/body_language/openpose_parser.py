import json
import pandas as pd
import numpy as np
from typing import Dict, List
from pathlib import Path
from metric_collection.body_language.gesture_metrics_processor import find_gesture_metrics
from metric_collection.body_language.movement_metrics_processer import find_movement_metrics
from metric_collection.body_language.repetitive_metrics_processor import find_repetitive_behavior_metrics
from metric_collection.body_language.utils import KEYPOINT_NAMES
from model.person_pose import PersonPose, KeyPoint

class OpenPoseParser:
    """Parser for OpenPose JSON output files"""
    
    FRAME_RATE = 25
    
    def __init__(self, min_confidence: float = 0.3, tracking_threshold: float = 30.0):
        self.min_confidence = min_confidence
        self.tracking_threshold = tracking_threshold
        self.session_data = []

        self.next_person_id = 0
        self.previous_poses = []
        
    def parse_keypoints_2d(self, keypoints_array: List[float]) -> Dict[str, KeyPoint]:
        """Parse 2D keypoints array into structured keypoint dictionary"""
        keypoints = {}

        for i in range(0, len(keypoints_array), 3):
            if i + 2 < len(keypoints_array):
                kp_index = i // 3
                if kp_index < len(KEYPOINT_NAMES):
                    name = KEYPOINT_NAMES[kp_index]
                    keypoints[name] = KeyPoint(
                        x=keypoints_array[i],
                        y=keypoints_array[i + 1],
                        confidence=keypoints_array[i + 2]
                    )
        
        return keypoints
    

    def pose_distance(self, pose1: PersonPose, pose2: PersonPose) -> float:
        total_dist = 0
        count = 0

        for name in KEYPOINT_NAMES:
            kp1 = pose1.keypoints.get(name)
            kp2 = pose2.keypoints.get(name)

            if kp1 and kp2 and kp1.is_valid(self.min_confidence) and kp2.is_valid(self.min_confidence):
                dx = kp1.x - kp2.x
                dy = kp1.y - kp2.y
                total_dist += np.sqrt(dx * dx + dy * dy)
                count += 1

        return total_dist / count if count > 0 else float("inf")
    

    def assign_tracked_ids(self, current_poses: List[PersonPose]):
        for current_pose in current_poses:
            best_match = None
            best_distance = float("inf")

            for prev_pose in self.previous_poses:
                dist = self.pose_distance(current_pose, prev_pose)
                if dist < best_distance:
                    best_distance = dist
                    best_match = prev_pose

            if best_distance < self.tracking_threshold:
                current_pose.person_id = best_match.person_id
            else:
                current_pose.person_id = self.next_person_id
                self.next_person_id += 1
    
    def parse_frame(self, frame_data: Dict, frame_number: int, 
                   timestamp: float = None) -> List[PersonPose]:
        """Parse a single frame's OpenPose data"""
        if timestamp is None:
            timestamp = frame_number / self.FRAME_RATE
        
        current_poses = []
        
        for _, person_data in enumerate(frame_data.get('people', [])):
            keypoints_2d = person_data.get('pose_keypoints_2d', [])
            if not keypoints_2d:
                continue

            keypoints = self.parse_keypoints_2d(keypoints_2d)
            pose = PersonPose(
                person_id=None,  # we'll assign this below
                keypoints=keypoints,
                frame_number=frame_number,
                timestamp=timestamp
            )
            current_poses.append(pose)

        # Assign tracked IDs
        self.assign_tracked_ids(current_poses)

        # Save for next frame tracking
        self.previous_poses = current_poses

        return current_poses
        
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
        
        return self.load_session_data_from_json([str(f) for f in json_files], session_id)
    
    def load_session_data_from_json(self, json_files: List[str],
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
    
    def load_session_data(self, openpose_frame_list: List[dict], session_id: str):
        """Load a list of pose data into structured session data"""
        all_frames_data = []
        
        for frame_number, openpose_frame in enumerate(openpose_frame_list):
            people_poses = self.parse_frame(openpose_frame, frame_number)
            
            for person_pose in people_poses:
                
                # Convert to flat dictionary for DataFrame
                row_data = self._person_pose_to_dict(person_pose, session_id)
                all_frames_data.append(row_data)
                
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
            directory_path="sample_data/drumming_dr/dr_20564_D1_000_y",
        )
        
        if not all_sessions_df.empty:
            print(f"\nLoaded {all_sessions_df['session_id'].nunique()} sessions")
            print(f"Total frames: {all_sessions_df['frame_number'].nunique()}")
            print(f"Sessions: {all_sessions_df['session_id'].unique()}")
    
        # metrics = find_movement_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
        # metrics = find_repetitive_behavior_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
        # metrics = find_gesture_metrics(all_sessions_df, person_id=1, session_id='as_20583_D1_002_i')
    
        for col in all_sessions_df.columns:
            print(col)
            
    except FileNotFoundError as e:
        print(f"Multiple sessions example failed: {e}")


if __name__ == "__main__":
    example_usage()