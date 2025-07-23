from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from model.pairs import ExpertFeedback, SessionPair
from model.pose_metrics import PoseMetrics
from therapy_scorer.heuristic_scorer import ASDHeuristicScorer


class PairwiseComparisonSystem:
    """
    System for creating session pairs and collecting expert feedback
    Integrates with heuristic scoring for Stage 2 refinement
    """
    
    def __init__(self, min_score_difference: float = 0.1, max_pairs_per_session: int = 3):
        """
        Initialize the pairwise comparison system
        
        Args:
            min_score_difference: Minimum heuristic score difference for interesting pairs
            max_pairs_per_session: Maximum number of pairs any session can appear in
        """
        self.min_score_difference = min_score_difference
        self.max_pairs_per_session = max_pairs_per_session
        self.session_scores = {}
        self.session_metrics = {}
        self.pairs = []
        self.expert_feedback = []
        
    def add_scored_session(self, session_id: str, metrics: PoseMetrics, 
                          heuristic_score: float, detailed_breakdown: Dict):
        """Add a scored session to the system"""
        self.session_scores[session_id] = {
            'overall_score': heuristic_score,
            'breakdown': detailed_breakdown
        }
        self.session_metrics[session_id] = metrics
        
    def create_strategic_pairs(self, strategy: str = 'mixed') -> List[SessionPair]:
        """
        Create session pairs using different strategies for expert comparison
        
        Args:
            strategy: 'disagreement', 'similar', 'diverse', or 'mixed'
            
        Returns:
            List of SessionPair objects
        """
        session_ids = list(self.session_scores.keys())
        if len(session_ids) < 2:
            return []
            
        pairs = []
        session_pair_counts = {sid: 0 for sid in session_ids}
        
        if strategy == 'disagreement':
            # Focus on pairs where heuristic might be uncertain
            pairs = self._create_disagreement_pairs(session_ids, session_pair_counts)
        elif strategy == 'similar':
            # Pairs with similar heuristic scores (harder to distinguish)
            pairs = self._create_similar_score_pairs(session_ids, session_pair_counts)
        elif strategy == 'diverse':
            # Pairs with very different scores
            pairs = self._create_diverse_pairs(session_ids, session_pair_counts)
        else:  # mixed strategy
            # Combination of all strategies
            pairs.extend(self._create_disagreement_pairs(session_ids, session_pair_counts, limit=2))
            pairs.extend(self._create_similar_score_pairs(session_ids, session_pair_counts, limit=2))
            pairs.extend(self._create_diverse_pairs(session_ids, session_pair_counts, limit=2))
            
        self.pairs.extend(pairs)
        return pairs
    
    def _create_disagreement_pairs(self, session_ids: List[str], 
                                 session_pair_counts: Dict, limit: Optional[int] = None) -> List[SessionPair]:
        """Create pairs where different scoring components disagree"""
        pairs = []
        
        for i, session_a in enumerate(session_ids):
            if session_pair_counts[session_a] >= self.max_pairs_per_session:
                continue
                
            for session_b in session_ids[i+1:]:
                if session_pair_counts[session_b] >= self.max_pairs_per_session:
                    continue
                    
                # Check for component disagreement
                breakdown_a = self.session_scores[session_a]['breakdown']['category_scores']
                breakdown_b = self.session_scores[session_b]['breakdown']['category_scores']
                
                # Find cases where different components rank sessions differently
                disagreement_score = self._calculate_disagreement_score(breakdown_a, breakdown_b)
                
                if disagreement_score > 0.3:  # Significant disagreement
                    pair = self._create_session_pair(session_a, session_b, 'disagreement')
                    pairs.append(pair)
                    session_pair_counts[session_a] += 1
                    session_pair_counts[session_b] += 1
                    
                    if limit and len(pairs) >= limit:
                        break
            if limit and len(pairs) >= limit:
                break
                
        return pairs
    
    def _create_similar_score_pairs(self, session_ids: List[str], 
                                  session_pair_counts: Dict, limit: Optional[int] = None) -> List[SessionPair]:
        """Create pairs with similar overall scores"""
        pairs = []
        
        # Sort sessions by score for easier similar pair finding
        sorted_sessions = sorted(session_ids, key=lambda x: self.session_scores[x]['overall_score'])
        
        for i, session_a in enumerate(sorted_sessions):
            if session_pair_counts[session_a] >= self.max_pairs_per_session:
                continue
                
            # Look for sessions with similar scores
            for j in range(i+1, min(i+4, len(sorted_sessions))):  # Check next 3 sessions
                session_b = sorted_sessions[j]
                if session_pair_counts[session_b] >= self.max_pairs_per_session:
                    continue
                    
                score_diff = abs(self.session_scores[session_a]['overall_score'] - 
                               self.session_scores[session_b]['overall_score'])
                
                if score_diff < 0.15:  # Similar scores
                    pair = self._create_session_pair(session_a, session_b, 'similar')
                    pairs.append(pair)
                    session_pair_counts[session_a] += 1
                    session_pair_counts[session_b] += 1
                    
                    if limit and len(pairs) >= limit:
                        return pairs
                        
        return pairs
    
    def _create_diverse_pairs(self, session_ids: List[str], 
                            session_pair_counts: Dict, limit: Optional[int] = None) -> List[SessionPair]:
        """Create pairs with very different scores"""
        pairs = []
        
        # Sort sessions by score
        sorted_sessions = sorted(session_ids, key=lambda x: self.session_scores[x]['overall_score'])
        
        # Pair high and low scoring sessions
        for i in range(min(3, len(sorted_sessions) // 2)):  # Top 3 and bottom 3
            session_low = sorted_sessions[i]
            session_high = sorted_sessions[-(i+1)]
            
            if (session_pair_counts[session_low] < self.max_pairs_per_session and 
                session_pair_counts[session_high] < self.max_pairs_per_session):
                
                score_diff = abs(self.session_scores[session_low]['overall_score'] - 
                               self.session_scores[session_high]['overall_score'])
                
                if score_diff > self.min_score_difference:
                    pair = self._create_session_pair(session_low, session_high, 'diverse')
                    pairs.append(pair)
                    session_pair_counts[session_low] += 1
                    session_pair_counts[session_high] += 1
                    
                    if limit and len(pairs) >= limit:
                        break
                        
        return pairs
    
    def _calculate_disagreement_score(self, breakdown_a: Dict, breakdown_b: Dict) -> float:
        """Calculate disagreement between component scores"""
        disagreements = []
        
        for component in breakdown_a.keys():
            score_a = breakdown_a[component]
            score_b = breakdown_b[component]
            
            # Check if this component ranks sessions differently than others
            component_diff = score_a - score_b
            disagreements.append(abs(component_diff))
            
        # High disagreement = components give conflicting rankings
        return np.std(disagreements) if len(disagreements) > 1 else 0
    
    def _create_session_pair(self, session_a: str, session_b: str, pair_type: str) -> SessionPair:
        """Create a SessionPair object"""
        pair_id = f"{session_a}_vs_{session_b}_{pair_type}"
        
        return SessionPair(
            session_a_id=session_a,
            session_b_id=session_b,
            session_a_metrics=self.session_metrics[session_a],
            session_b_metrics=self.session_metrics[session_b],
            session_a_heuristic_score=self.session_scores[session_a]['overall_score'],
            session_b_heuristic_score=self.session_scores[session_b]['overall_score'],
            pair_id=pair_id
        )
    
    def add_expert_feedback(self, feedback: ExpertFeedback):
        """Add expert feedback for a session pair"""
        self.expert_feedback.append(feedback)
        
        # Update the corresponding pair with expert preference
        for pair in self.pairs:
            if pair.pair_id == feedback.pair_id:
                pair.expert_preference = feedback.preferred_session
                pair.expert_confidence = feedback.confidence_level
                break
    
    def get_feedback_summary(self) -> Dict:
        """Get summary statistics of expert feedback"""
        if not self.expert_feedback:
            return {"message": "No expert feedback collected yet"}
            
        total_feedback = len(self.expert_feedback)
        preferences = [f.preferred_session for f in self.expert_feedback]
        confidences = [f.confidence_level for f in self.expert_feedback]
        
        return {
            'total_pairs_reviewed': total_feedback,
            'preference_distribution': {
                'A': preferences.count('A'),
                'B': preferences.count('B'), 
                'tie': preferences.count('tie')
            },
            'average_confidence': np.mean(confidences),
            'confidence_std': np.std(confidences),
            'high_confidence_pairs': sum(1 for c in confidences if c >= 4)
        }

class Stage2ModelRefiner:
    """
    Model that learns from expert feedback to refine heuristic predictions
    """
    
    def __init__(self, heuristic_scorer: ASDHeuristicScorer):
        self.heuristic_scorer = heuristic_scorer
        self.pairwise_system = PairwiseComparisonSystem()
        self.refined_model = None
        self.feature_weights = None
        
    def prepare_training_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare training data from expert feedback for pairwise ranking
        
        Returns:
            Tuple of (X_pairs, y_preferences) for training
        """
        if not self.pairwise_system.expert_feedback:
            raise ValueError("No expert feedback available for training")
            
        X_pairs = []
        y_preferences = []
        
        for feedback in self.pairwise_system.expert_feedback:
            # Find the corresponding pair
            pair = None
            for p in self.pairwise_system.pairs:
                if p.pair_id == feedback.pair_id:
                    pair = p
                    break
                    
            if pair is None:
                continue
                
            # Extract features for both sessions
            features_a = self._extract_session_features(pair.session_a_metrics, pair.session_a_id)
            features_b = self._extract_session_features(pair.session_b_metrics, pair.session_b_id)
            
            # Create pairwise feature vector (difference)
            feature_diff = features_a - features_b
            X_pairs.append(feature_diff)
            
            # Convert expert preference to ranking label
            if feedback.preferred_session == 'A':
                y_preferences.append(1)  # A > B
            elif feedback.preferred_session == 'B': 
                y_preferences.append(-1)  # B > A
            else:  # tie
                y_preferences.append(0)  # A = B
                
        return np.array(X_pairs), np.array(y_preferences)
    
    def _extract_session_features(self, metrics: PoseMetrics, session_id: str) -> np.ndarray:
        """Extract feature vector from session metrics"""
        # Get heuristic breakdown
        _, breakdown = self.heuristic_scorer.calculate_overall_score(metrics)
        
        # Create comprehensive feature vector
        features = []
        
        # Heuristic component scores
        component_scores = breakdown['category_scores']
        features.extend([
            component_scores['movement'],
            component_scores['repetitive_behaviors'],
            component_scores['interactive_behaviors'],
            component_scores['gestures']
        ])
        
        # Raw metric features (normalized)
        features.extend([
            np.mean(metrics.joint_angular_velocity) / 100,  # Normalize
            np.std(metrics.joint_angular_velocity) / 100,
            np.mean(np.abs(metrics.joint_angular_acceleration)) / 1000,
            np.mean(metrics.movement_jerk) + 3,  # Shift to positive range
            metrics.stimming_pattern_count / 20,  # Normalize
            metrics.stimming_duration / metrics.session_duration,  # As percentage
            len(metrics.inter_movement_intervals) / 10,  # Normalize count
            metrics.approach_events / 10,  # Normalize
            metrics.withdrawal_events / 10,  # Normalize 
            metrics.personal_space_violations / metrics.session_duration,  # As percentage
            metrics.pointing_events / 10,  # Normalize
            metrics.wave_count / 5,  # Normalize
            (metrics.head_nod_count + metrics.head_shake_count) / 10,  # Total head gestures
            metrics.hand_raise_events / 10  # Normalize
        ])
        
        return np.array(features)
    
    def train_refined_model(self):
        """Train the refined model using expert feedback"""
        try:
            X_pairs, y_preferences = self.prepare_training_data()
            
            if len(X_pairs) < 5:
                print("Warning: Very few training examples. Model may not be reliable.")
            
            # Use Random Forest for pairwise ranking
            # Convert pairwise problem to binary classification
            self.refined_model = RandomForestRegressor(n_estimators=100, random_state=42)
            
            # Train model to predict preference strength
            self.refined_model.fit(X_pairs, y_preferences)
            
            # Calculate feature importance (weights)
            self.feature_weights = self.refined_model.feature_importances_
            
            print(f"Refined model trained on {len(X_pairs)} expert comparisons")
            
        except Exception as e:
            print(f"Error training refined model: {e}")
            self.refined_model = None
    
    def predict_refined_score(self, metrics: PoseMetrics, session_id: str) -> Tuple[float, Dict]:
        """
        Predict refined ASD score incorporating expert feedback
        
        Returns:
            Tuple of (refined_score, explanation)
        """
        # Get original heuristic score
        heuristic_score, heuristic_breakdown = self.heuristic_scorer.calculate_overall_score(metrics)
        
        if self.refined_model is None:
            return heuristic_score, {
                'method': 'heuristic_only',
                'heuristic_score': heuristic_score,
                'refinement_applied': False
            }
        
        # Extract features for this session
        session_features = self._extract_session_features(metrics, session_id)
        
        # Get relative ranking strength (how much experts would prefer this over average)
        # This is approximate since we need pairwise comparison
        baseline_features = np.zeros_like(session_features)  # Baseline/average session
        feature_diff = session_features - baseline_features
        
        ranking_strength = self.refined_model.predict([feature_diff])[0]
        
        # Combine heuristic and expert-learned preferences
        # Adjust heuristic score based on learned preferences
        adjustment_factor = np.tanh(ranking_strength) * 0.2  # Bounded adjustment
        refined_score = np.clip(heuristic_score + adjustment_factor, 0, 1)
        
        explanation = {
            'method': 'heuristic_plus_expert_feedback',
            'heuristic_score': heuristic_score,
            'expert_adjustment': adjustment_factor,
            'refined_score': refined_score,
            'refinement_applied': True,
            'ranking_strength': ranking_strength
        }
        
        return refined_score, explanation
