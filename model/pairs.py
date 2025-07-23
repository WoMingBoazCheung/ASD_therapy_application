from dataclasses import dataclass
from typing import Optional

from model.pose_metrics import PoseMetrics


@dataclass
class ExpertFeedback:
    """Structure for storing expert feedback on session pairs"""
    pair_id: str
    expert_id: str
    preferred_session: str  # 'A', 'B', or 'tie'
    confidence_level: float  # 1-5 scale
    reasoning: Optional[str] = None
    timestamp: Optional[str] = None

    
@dataclass
class SessionPair:
    """Data structure for session pairs used in expert comparison"""
    session_a_id: str
    session_b_id: str
    session_a_metrics: PoseMetrics
    session_b_metrics: PoseMetrics
    session_a_heuristic_score: float
    session_b_heuristic_score: float
    expert_preference: Optional[str] = None  # 'A', 'B', or 'tie'
    expert_confidence: Optional[float] = None  # 1-5 scale
    pair_id: Optional[str] = None
