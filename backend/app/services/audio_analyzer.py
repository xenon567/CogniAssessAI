"""
Audio Analysis Service
Extracts acoustic features from audio files using librosa
"""
import librosa
import numpy as np
from typing import Dict
import logging

logger = logging.getLogger(__name__)

# Use single best speech emotion model (not ensemble for speed)
try:
    from app.services.ml_models.huggingface_loader import predict_speech_emotion_single
    HF_SPEECH_AVAILABLE = True
    logger.info("Using single best HF model for speech emotion detection (faster)")
except ImportError:
    HF_SPEECH_AVAILABLE = False
    logger.info("HuggingFace speech models not available, using acoustic features only")


async def analyze_audio(audio_path: str) -> Dict:
    """
    Analyze audio file and extract features
    
    Args:
        audio_path: Path to the audio file
        
    Returns:
        Dictionary containing audio features with status and confidence
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        # Load audio file (optimized: 16kHz mono for speed)
        y, sr = librosa.load(audio_path, sr=16000, mono=True, duration=30)  # Limit to 30s max
        
        # Check if audio is valid
        if len(y) == 0:
            logger.warning(f"Audio file is empty: {audio_path}")
            return {
                "status": "fallback",
                "confidence": 0.3,
                "reason": "audio_file_empty",
                "data": {
                    "pitch_mean": 150.0,
                    "pitch_std": 25.0,
                    "energy": 0.5,
                    "speaking_rate": 3.0,
                    "pause_ratio": 0.2,
                    "voice_quality": 0.7,
                    "jitter": 0.01,
                    "shimmer": 0.03,
                    "stress_level": 0.5
                }
            }
        
        # Extract pitch (fundamental frequency) - optimized with reduced hop_length
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr, hop_length=1024)  # Increased hop for speed
        pitch_values = []
        # Sample every 4th frame for speed
        for t in range(0, pitches.shape[1], 4):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        
        pitch_mean = float(np.mean(pitch_values)) if pitch_values else 0.0
        pitch_std = float(np.std(pitch_values)) if pitch_values else 0.0
        
        # Extract energy/amplitude (optimized)
        rms = librosa.feature.rms(y=y, hop_length=1024)[0]
        energy = float(np.mean(rms))
        
        # Speaking rate estimation (optimized)
        zcr = librosa.feature.zero_crossing_rate(y, hop_length=1024)[0]
        speaking_rate = float(np.mean(zcr) * 10)
        
        # Pause detection (simplified)
        threshold = np.mean(rms) * 0.1
        pauses = np.sum(rms < threshold)
        pause_ratio = float(pauses / len(rms))
        
        # Voice quality (optimized)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=1024)[0]
        voice_quality = float(np.mean(spectral_centroids) / 1000)
        
        # Simplified stress calculation (skip expensive jitter/shimmer for speed)
        # Use pitch and energy variance as stress proxies
        jitter = float(pitch_std / (pitch_mean + 1e-6)) if pitch_mean > 0 else 0.0
        shimmer = float(np.std(rms) / (np.mean(rms) + 1e-6))
        stress_level = min((jitter * 2 + shimmer * 3), 1.0)
        
        # Calculate confidence based on data quality
        confidence = 1.0
        if not pitch_values:
            confidence *= 0.7  # No pitch detected
            logger.info(f"No pitch detected in audio: {audio_path}")
        if energy < 0.01:
            confidence *= 0.8  # Very low energy
            logger.info(f"Low energy detected in audio: {audio_path}")
        
        status = "success" if confidence > 0.7 else "partial"
        
        # Add HuggingFace speech emotion detection (single model for speed)
        speech_emotions = {}
        if HF_SPEECH_AVAILABLE:
            try:
                emotion_result = predict_speech_emotion_single(audio_path)
                if emotion_result['status'] == 'success':
                    speech_emotions = emotion_result['data']['emotions']
                    logger.info(f"Speech emotions: {emotion_result['data']['dominant_emotion']}")
            except Exception as e:
                logger.warning(f"Speech emotion detection failed: {e}")
        
        result_data = {
            "pitch_mean": pitch_mean,
            "pitch_std": pitch_std,
            "energy": energy,
            "speaking_rate": speaking_rate,
            "pause_ratio": pause_ratio,
            "voice_quality": min(voice_quality, 1.0),  # Cap at 1.0
            "jitter": round(jitter, 4),
            "shimmer": round(shimmer, 4),
            "stress_level": round(stress_level, 3)
        }
        
        # Add speech emotions if available
        if speech_emotions:
            result_data["speech_emotions"] = speech_emotions
            result_data["dominant_speech_emotion"] = max(speech_emotions, key=speech_emotions.get)
        
        return {
            "status": status,
            "confidence": round(confidence, 2),
            "data": result_data
        }
        
    except Exception as e:
        logger.error(f"Error analyzing audio: {e}", exc_info=True)
        # Return fallback values on error
        return {
            "status": "fallback",
            "confidence": 0.3,
            "reason": f"audio_load_failed: {str(e)}",
            "data": {
                "pitch_mean": 150.0,
                "pitch_std": 25.0,
                "energy": 0.5,
                "speaking_rate": 3.0,
                "pause_ratio": 0.2,
                "voice_quality": 0.7,
                "jitter": 0.01,
                "shimmer": 0.03,
                "stress_level": 0.5
            }
        }


def calculate_confidence_from_audio(audio_features: Dict | Dict) -> float:
    """
    Calculate confidence score based on audio features
    
    Args:
        audio_features: Dictionary of audio features or Dict with data key
        
    Returns:
        Confidence score (0-1)
    """
    # Handle dict format with status/confidence/data
    if isinstance(audio_features, dict) and 'data' in audio_features:
        audio_features = audio_features['data']
    
    # Higher energy typically indicates confidence
    energy_score = min(audio_features.get("energy", 0.5) * 2, 1.0)
    
    # Consistent pitch indicates steady voice
    pitch_consistency = 1.0 - min(audio_features.get("pitch_std", 25.0) / 50.0, 1.0)
    
    # Moderate speaking rate is ideal (not too fast or slow)
    rate = audio_features.get("speaking_rate", 3.0)
    rate_score = 1.0 - abs(rate - 3.5) / 3.5
    
    # Lower pause ratio indicates fluency
    pause_score = 1.0 - audio_features.get("pause_ratio", 0.2)
    
    # Combine scores
    confidence = (energy_score * 0.3 + 
                 pitch_consistency * 0.3 + 
                 rate_score * 0.2 + 
                 pause_score * 0.2)
    
    return float(confidence)
