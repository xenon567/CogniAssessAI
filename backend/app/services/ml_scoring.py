"""
Machine Learning Scoring Service
Uses trained Random Forest models to predict cognitive scores
"""
import os
import json
import joblib
import numpy as np
from typing import Dict, List


class MLScoringEngine:
    """ML-based scoring using trained Random Forest models"""
    
    def __init__(self, model_dir='models'):
        self.model_dir = model_dir
        self.models = {}
        self.metadata = {}
        self.loaded = False
        
    def load_models(self):
        """Load all trained models from disk"""
        
        if self.loaded:
            return True
        
        metadata_path = os.path.join(self.model_dir, 'model_metadata.json')
        
        if not os.path.exists(metadata_path):
            print(f"⚠ No trained models found at {metadata_path}")
            return False
        
        # Load metadata
        with open(metadata_path, 'r') as f:
            self.metadata = json.load(f)
        
        # Load each model
        for target_name in self.metadata['target_names']:
            model_path = os.path.join(self.model_dir, f'{target_name}_model.pkl')
            
            if os.path.exists(model_path):
                self.models[target_name] = joblib.load(model_path)
            else:
                print(f"⚠ Model not found: {model_path}")
                return False
        
        self.loaded = True
        print(f"✓ Loaded {len(self.models)} ML models")
        return True
    
    def extract_features_from_analyses(self, analyses: List) -> np.ndarray:
        """
        Extract and aggregate features from analysis data
        Same format as training data
        """
        
        all_audio_features = []
        all_transcriptions = []
        all_emotions = []
        all_text_analyses = []
        
        for analysis in analyses:
            if analysis.audio_features:
                all_audio_features.append(analysis.audio_features)
            if analysis.transcription_data:
                all_transcriptions.append(analysis.transcription_data)
            if analysis.emotions:
                all_emotions.append(analysis.emotions)
            if analysis.semantic_analysis:
                all_text_analyses.append(analysis.semantic_analysis)
        
        # Extract features (same logic as export_training_data.py)
        features = self._aggregate_features(
            all_audio_features,
            all_transcriptions,
            all_emotions,
            all_text_analyses
        )
        
        return features
    
    def _aggregate_features(self, audio_list, trans_list, emotions_list, text_list) -> np.ndarray:
        """Aggregate features from all responses (matches training data format)"""
        
        import statistics
        
        def safe_get(data, *keys, default=0.0):
            for key in keys:
                if isinstance(data, dict):
                    data = data.get(key, {})
                else:
                    return default
            return data if isinstance(data, (int, float)) else default
        
        # Audio features
        speaking_rates = []
        stress_levels = []
        pitch_means = []
        pitch_stds = []
        jitters = []
        shimmers = []
        energies = []
        voice_qualities = []
        
        for audio in audio_list:
            if isinstance(audio, dict) and 'data' in audio:
                audio = audio['data']
            
            speaking_rates.append(safe_get(audio, 'speaking_rate', default=3.0))
            stress_levels.append(safe_get(audio, 'stress_level', default=0.5))
            pitch_means.append(safe_get(audio, 'pitch_mean', default=150.0))
            pitch_stds.append(safe_get(audio, 'pitch_std', default=25.0))
            jitters.append(safe_get(audio, 'jitter', default=0.01))
            shimmers.append(safe_get(audio, 'shimmer', default=0.1))
            energies.append(safe_get(audio, 'energy', default=0.7))
            voice_qualities.append(safe_get(audio, 'voice_quality', default=0.75))
        
        # Transcription features
        fluency_scores = []
        filler_counts = []
        filler_ratios = []
        
        for trans in trans_list:
            if isinstance(trans, dict) and 'data' in trans:
                trans = trans['data']
            
            fluency_scores.append(safe_get(trans, 'fluency_score', default=0.7))
            filler_words = safe_get(trans, 'filler_words', default=[])
            if isinstance(filler_words, list):
                filler_counts.append(len(filler_words))
            else:
                filler_counts.append(0)
            
            word_count = safe_get(trans, 'word_count', default=100)
            filler_ratio = len(filler_words) / word_count if word_count > 0 else 0.0
            filler_ratios.append(filler_ratio)
        
        # Emotion features
        emotion_stabilities = []
        emotion_counts = {'neutral': [], 'happy': [], 'sad': [], 'angry': [], 'fearful': [], 'surprised': []}
        
        for emotions in emotions_list:
            if isinstance(emotions, dict) and 'data' in emotions:
                emotions = emotions['data']
            
            frames = emotions.get('frames', []) if isinstance(emotions, dict) else []
            
            if frames:
                dominant_emotions = [frame.get('dominant_emotion', 'neutral') for frame in frames]
                most_common = max(set(dominant_emotions), key=dominant_emotions.count)
                stability = dominant_emotions.count(most_common) / len(dominant_emotions)
                emotion_stabilities.append(stability)
                
                for frame in frames:
                    for emotion in emotion_counts.keys():
                        score = frame.get(emotion, 0.0)
                        emotion_counts[emotion].append(score)
        
        avg_emotions = {emotion: statistics.mean(scores) if scores else 0.0 
                        for emotion, scores in emotion_counts.items()}
        emotion_map = {'neutral': 0, 'happy': 1, 'sad': 2, 'angry': 3, 'fearful': 4, 'surprised': 5}
        dominant_emotion = max(avg_emotions, key=avg_emotions.get)
        
        # Text features
        clarities = []
        coherences = []
        depths = []
        relevances = []
        
        for text in text_list:
            if isinstance(text, dict) and 'data' in text:
                text = text['data']
            
            clarities.append(safe_get(text, 'clarity', default=70.0))
            coherences.append(safe_get(text, 'coherence', default=70.0))
            depths.append(safe_get(text, 'depth', default=70.0))
            relevances.append(safe_get(text, 'relevance', default=70.0))
        
        # Build feature vector (17 features - removed age from original 18)
        features = np.array([
            statistics.mean(speaking_rates) if speaking_rates else 3.0,
            statistics.mean(stress_levels) if stress_levels else 0.5,
            statistics.mean(pitch_means) if pitch_means else 150.0,
            statistics.mean(pitch_stds) if pitch_stds else 25.0,
            statistics.mean(jitters) if jitters else 0.01,
            statistics.mean(shimmers) if shimmers else 0.1,
            statistics.mean(energies) if energies else 0.7,
            statistics.mean(voice_qualities) if voice_qualities else 0.75,
            statistics.mean(fluency_scores) * 100 if fluency_scores else 70.0,
            statistics.mean(filler_counts) if filler_counts else 0.0,
            statistics.mean(filler_ratios) if filler_ratios else 0.0,
            statistics.mean(emotion_stabilities) if emotion_stabilities else 0.7,
            emotion_map.get(dominant_emotion, 0),
            statistics.mean(clarities) / 100 if clarities else 0.7,
            statistics.mean(coherences) / 100 if coherences else 0.7,
            statistics.mean(depths) / 100 if depths else 0.7,
            statistics.mean(relevances) / 100 if relevances else 0.7,
        ])
        
        return features
    
    def predict(self, features: np.ndarray) -> Dict[str, float]:
        """
        Predict cognitive scores from feature vector
        
        Args:
            features: numpy array of 17 features
            
        Returns:
            Dictionary with 5 cognitive scores
        """
        
        if not self.loaded:
            success = self.load_models()
            if not success:
                raise RuntimeError("Failed to load ML models")
        
        # Reshape features for single prediction
        if len(features.shape) == 1:
            features = features.reshape(1, -1)
        
        # Predict each dimension
        scores = {}
        for target_name, model in self.models.items():
            prediction = model.predict(features)[0]
            # Clip to valid range [0, 100]
            scores[target_name] = float(np.clip(prediction, 0, 100))
        
        return scores
    
    def predict_from_session(self, session_id: str) -> Dict[str, float]:
        """
        Predict scores for a session by loading analyses from database
        
        Args:
            session_id: The session identifier
            
        Returns:
            Dictionary with cognitive scores
        """
        
        from app.database import SessionLocal, Analysis
        
        db = SessionLocal()
        
        try:
            # Load all analyses for this session
            analyses = db.query(Analysis).filter(Analysis.session_id == session_id).all()
            
            if not analyses:
                raise ValueError(f"No analyses found for session {session_id}")
            
            # Extract features
            features = self.extract_features_from_analyses(analyses)
            
            # Predict scores
            scores = self.predict(features)
            
            # Calculate overall score
            scores['overall_score'] = round(sum([
                scores['communication_score'],
                scores['emotional_intelligence_score'],
                scores['analytical_reasoning_score'],
                scores['critical_thinking_score'],
                scores['adaptability_score']
            ]) / 5, 1)
            
            return scores
            
        finally:
            db.close()


# Global instance
ml_engine = MLScoringEngine()


def predict_scores(features: np.ndarray) -> Dict[str, float]:
    """
    Convenience function to predict scores from feature vector
    
    Args:
        features: numpy array of 17 features
        
    Returns:
        Dictionary with cognitive scores
    """
    return ml_engine.predict(features)


def predict_scores_from_session(session_id: str) -> Dict[str, float]:
    """
    Convenience function to predict scores for a session
    
    Args:
        session_id: The session identifier
        
    Returns:
        Dictionary with cognitive scores
    """
    return ml_engine.predict_from_session(session_id)
