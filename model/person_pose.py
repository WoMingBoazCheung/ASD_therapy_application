"""
Dataclass for a person pose and keypoint dataclass
"""
from dataclasses import dataclass
from typing import Dict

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
