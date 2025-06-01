import json
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path

@dataclass
class KeyPoint:
    """Represents a single keypoint with coordinates and confidence"""
    x: float
    y: float
    confidence: float
    
    def is_valid(self, min_confidence: float = 0.3) -> bool:
        """Check if keypoint meets minimum confidence threshold"""
        return self.confidence >= min_confidence and self.x > 0 and self.y > 0

@dataclass
class PersonPose:
    """Represents pose data for a single person"""
    person_id: int
    keypoints: Dict[str, KeyPoint]
    frame_number: int
    timestamp: float
    
    def get_valid_keypoints(self, min_confidence: float = 0.3) -> Dict[str, KeyPoint]:
        """Return only keypoints that meet confidence threshold"""
        return {name: kp for name, kp in self.keypoints.items() 
                if kp.is_valid(min_confidence)}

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
    
    def __init__(self, min_confidence: float = 0.3):
        self.min_confidence = min_confidence
        self.session_data = []
        
    def parse_keypoints_2d(self, keypoints_array: List[float]) -> Dict[str, KeyPoint]:
        """Parse 2D keypoints array into structured keypoint dictionary"""
        keypoints = {}
        
        # OpenPose format: [x1, y1, conf1, x2, y2, conf2, ...]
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
            timestamp = frame_number / 30.0  # Assume 30 FPS if not provided
            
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
        
        # Find all JSON files matching the pattern
        json_files = list(directory.glob(file_pattern))
        
        if not json_files:
            raise FileNotFoundError(f"No JSON files found in {directory_path} matching pattern {file_pattern}")
        
        # Sort files to ensure proper frame order
        json_files.sort()
        
        print(f"Found {len(json_files)} JSON files in {directory_path}")
        
        # Use session_id from directory name if not provided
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
            # Common patterns: frame_000001.json, 000001_keypoints.json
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

class SessionDataProcessor:
    """Process parsed session data for analysis"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        
    def get_session_stats(self) -> Dict:
        """Get basic statistics about the session"""
        return {
            'total_frames': self.df['frame_number'].nunique(),
            'total_people_detected': self.df['person_id'].nunique(),
            'avg_people_per_frame': self.df.groupby('frame_number')['person_id'].nunique().mean(),
            'session_duration': self.df['timestamp'].max() - self.df['timestamp'].min(),
            'fps': len(self.df['frame_number'].unique()) / (self.df['timestamp'].max() - self.df['timestamp'].min()),
            'keypoint_detection_rates': self._calculate_detection_rates()
        }
    
    def _calculate_detection_rates(self) -> Dict[str, float]:
        """Calculate detection rates for each keypoint"""
        detection_rates = {}
        keypoint_columns = [col for col in self.df.columns if col.endswith('_valid')]
        
        for col in keypoint_columns:
            kp_name = col.replace('_valid', '')
            detection_rates[kp_name] = self.df[col].mean()
            
        return detection_rates
    
    def filter_reliable_detections(self, min_detection_rate: float = 0.5) -> pd.DataFrame:
        """Filter out unreliable keypoint detections"""
        detection_rates = self._calculate_detection_rates()
        
        # Keep only keypoints with good detection rates
        reliable_keypoints = [kp for kp, rate in detection_rates.items() 
                            if rate >= min_detection_rate]
        
        # Select relevant columns
        base_columns = ['session_id', 'frame_number', 'timestamp', 'person_id']
        keypoint_columns = []
        
        for kp_name in reliable_keypoints:
            keypoint_columns.extend([
                f'{kp_name}_x', f'{kp_name}_y', 
                f'{kp_name}_conf', f'{kp_name}_valid'
            ])
        
        return self.df[base_columns + keypoint_columns].copy()
    
    def interpolate_missing_keypoints(self, method: str = 'linear') -> pd.DataFrame:
        """Interpolate missing keypoint data"""
        df_interpolated = self.df.copy()
        
        # Group by person_id to interpolate each person's trajectory separately
        for person_id in df_interpolated['person_id'].unique():
            person_mask = df_interpolated['person_id'] == person_id
            person_data = df_interpolated[person_mask].copy()
            
            # Sort by frame number for proper interpolation
            person_data = person_data.sort_values('frame_number')
            
            # Interpolate x, y coordinates for each keypoint
            coordinate_columns = [col for col in person_data.columns 
                                if col.endswith('_x') or col.endswith('_y')]
            
            for col in coordinate_columns:
                # Only interpolate if confidence is above threshold
                conf_col = col.replace('_x', '_conf').replace('_y', '_conf')
                if conf_col in person_data.columns:
                    # Set low confidence values to NaN for interpolation
                    low_conf_mask = person_data[conf_col] < self.min_confidence
                    person_data.loc[low_conf_mask, col] = np.nan
                
                # Interpolate missing values
                person_data[col] = person_data[col].interpolate(method=method)
            
            # Update the main dataframe
            df_interpolated.loc[person_mask] = person_data
        
    def load_multiple_sessions(self, base_directory: str,
                             session_pattern: str = "*",
                             file_pattern: str = "*.json") -> pd.DataFrame:
        """Load multiple therapy sessions from different directories"""
        base_path = Path(base_directory)
        
        if not base_path.exists():
            raise FileNotFoundError(f"Base directory not found: {base_directory}")
        
        # Find all session directories matching the pattern
        session_dirs = [d for d in base_path.glob(session_pattern) if d.is_dir()]
        
        if not session_dirs:
            raise FileNotFoundError(f"No session directories found in {base_directory}")
        
        session_dirs.sort()
        print(f"Found {len(session_dirs)} session directories")
        
        all_sessions_data = []
        
        for session_dir in session_dirs:
            try:
                print(f"\nProcessing session: {session_dir.name}")
                session_df = self.load_session_from_directory(
                    str(session_dir), 
                    session_id=session_dir.name,
                    file_pattern=file_pattern
                )
                all_sessions_data.append(session_df)
                
            except Exception as e:
                print(f"Error processing session {session_dir.name}: {e}")
                continue
        
        if all_sessions_data:
            combined_df = pd.concat(all_sessions_data, ignore_index=True)
            print(f"\nTotal combined data: {len(combined_df)} pose detections across {len(all_sessions_data)} sessions")
            return combined_df
        else:
            return pd.DataFrame()
        

# Example usage and testing
def example_usage():
    """Example of how to use the OpenPose parser with directories"""
    
    # Initialize parser
    parser = OpenPoseParser(min_confidence=0.3)
    
    try:
        all_sessions_df = parser.load_multiple_sessions(
            base_directory="./dr_20564_D1_000_y/",
            session_pattern="*"
        )
        
        if not all_sessions_df.empty:
            print(f"\nLoaded {all_sessions_df['session_id'].nunique()} sessions")
            print(f"Total frames: {all_sessions_df['frame_number'].nunique()}")
            print(f"Sessions: {all_sessions_df['session_id'].unique()}")
            
    except FileNotFoundError as e:
        print(f"Multiple sessions example failed: {e}")


if __name__ == "__main__":
    example_usage()