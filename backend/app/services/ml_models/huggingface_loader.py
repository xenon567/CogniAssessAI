"""
Hugging Face Model Loader Service

Loads and manages Hugging Face models for inference.
Supports both local models and models from the Hub.
"""

import os
from typing import Dict, List, Union
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Check if transformers is available
try:
    from transformers import (
        AutoModel, AutoTokenizer, AutoModelForSequenceClassification,
        AutoModelForAudioClassification, AutoImageProcessor,
        AutoModelForImageClassification, pipeline, Pipeline
    )
    import torch
    from PIL import Image
    import numpy as np
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    Pipeline = None  # Define Pipeline as None when not available
    logger.warning("transformers not installed. Install with: pip install transformers torch")


class HuggingFaceModelManager:
    """Manages Hugging Face models for inference"""
    
    def __init__(self, models_dir: str = "models/hf_models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.loaded_models: Dict[str, Pipeline] = {}
        if TRANSFORMERS_AVAILABLE:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = "cpu"
        logger.info(f"Using device: {self.device}")
    
    def load_emotion_classifier(self, model_name: str = "j-hartmann/emotion-english-distilroberta-base") -> Pipeline:
        """
        Load emotion classification model (text-based)
        
        Args:
            model_name: HuggingFace model ID or local path
            
        Returns:
            Pipeline for emotion classification
        """
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers not installed")
        
        cache_key = f"emotion_text_{model_name}"
        
        if cache_key in self.loaded_models:
            logger.info(f"Using cached model: {cache_key}")
            return self.loaded_models[cache_key]
        
        try:
            logger.info(f"Loading emotion classifier: {model_name}")
            classifier = pipeline(
                "text-classification",
                model=model_name,
                device=0 if self.device == "cuda" else -1,
                top_k=None  # Return all emotions
            )
            self.loaded_models[cache_key] = classifier
            logger.info(f"Loaded emotion classifier successfully")
            return classifier
        
        except Exception as e:
            logger.error(f"Failed to load emotion classifier: {e}")
            raise
    
    def load_audio_emotion_classifier(self, model_name: str = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition") -> Pipeline:
        """
        Load audio emotion classification model
        
        Args:
            model_name: HuggingFace model ID or local path
            
        Returns:
            Pipeline for audio emotion classification
        """
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers not installed")
        
        cache_key = f"emotion_audio_{model_name}"
        
        if cache_key in self.loaded_models:
            return self.loaded_models[cache_key]
        
        try:
            logger.info(f"Loading audio emotion classifier: {model_name}")
            classifier = pipeline(
                "audio-classification",
                model=model_name,
                device=0 if self.device == "cuda" else -1
            )
            self.loaded_models[cache_key] = classifier
            return classifier
        
        except Exception as e:
            logger.error(f"Failed to load audio emotion classifier: {e}")
            raise
    
    def load_custom_model(self, model_path: str, task: str = "text-classification") -> Pipeline:
        """
        Load custom fine-tuned model from local path or HuggingFace Hub
        
        Args:
            model_path: Path to model (local or HF hub ID)
            task: Task type (text-classification, audio-classification, etc.)
            
        Returns:
            Pipeline for the specified task
        """
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers not installed")
        
        cache_key = f"custom_{task}_{model_path}"
        
        if cache_key in self.loaded_models:
            return self.loaded_models[cache_key]
        
        try:
            logger.info(f"Loading custom model: {model_path}")
            
            # Check if it's a local path
            local_path = self.models_dir / model_path
            if local_path.exists():
                model_path = str(local_path)
            
            classifier = pipeline(
                task,
                model=model_path,
                device=0 if self.device == "cuda" else -1
            )
            
            self.loaded_models[cache_key] = classifier
            logger.info(f"Loaded custom model successfully")
            return classifier
        
        except Exception as e:
            logger.error(f"Failed to load custom model: {e}")
            raise
    
    def predict_emotion_from_text(self, text: str, model_name: str = None) -> Dict:
        """
        Predict emotion from text
        
        Args:
            text: Input text
            model_name: Optional model name (uses default if None)
            
        Returns:
            Dict with emotion predictions
        """
        try:
            classifier = self.load_emotion_classifier(model_name) if model_name else self.load_emotion_classifier()
            results = classifier(text)
            
            # Convert to our format
            emotions = {}
            for result in results[0]:  # top_k=None returns list of dicts
                emotions[result['label']] = result['score']
            
            return {
                "status": "success",
                "confidence": max(emotions.values()),
                "data": {
                    "emotions": emotions,
                    "dominant_emotion": max(emotions, key=emotions.get)
                }
            }
        
        except Exception as e:
            logger.error(f"Emotion prediction failed: {e}")
            return {
                "status": "fallback",
                "confidence": 0.0,
                "reason": f"hf_prediction_failed: {str(e)}",
                "data": {"emotions": {}, "dominant_emotion": "neutral"}
            }
    
    def predict_emotion_from_audio(self, audio_path: str, model_name: str = None) -> Dict:
        """
        Predict emotion from audio file
        
        Args:
            audio_path: Path to audio file
            model_name: Optional model name
            
        Returns:
            Dict with emotion predictions
        """
        try:
            classifier = self.load_audio_emotion_classifier(model_name) if model_name else self.load_audio_emotion_classifier()
            results = classifier(audio_path)
            
            emotions = {r['label']: r['score'] for r in results}
            
            return {
                "status": "success",
                "confidence": max(emotions.values()),
                "data": {
                    "emotions": emotions,
                    "dominant_emotion": max(emotions, key=emotions.get)
                }
            }
        
        except Exception as e:
            logger.error(f"Audio emotion prediction failed: {e}")
            return {
                "status": "fallback",
                "confidence": 0.0,
                "reason": f"hf_audio_failed: {str(e)}",
                "data": {"emotions": {}, "dominant_emotion": "neutral"}
            }
    
    def load_facial_emotion_classifier(self, model_name: str = "trpakov/vit-face-expression") -> Pipeline:
        """
        Load Vision Transformer facial emotion classification model
        
        Args:
            model_name: HuggingFace model ID or local path
            
        Returns:
            Pipeline for facial emotion classification
        """
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers not installed")
        
        cache_key = f"emotion_facial_{model_name}"
        
        if cache_key in self.loaded_models:
            logger.info(f"Using cached facial emotion model: {cache_key}")
            return self.loaded_models[cache_key]
        
        try:
            logger.info(f"Loading facial emotion classifier: {model_name}")
            classifier = pipeline(
                "image-classification",
                model=model_name,
                device=0 if self.device == "cuda" else -1
            )
            self.loaded_models[cache_key] = classifier
            logger.info(f"Loaded facial emotion classifier successfully")
            return classifier
        
        except Exception as e:
            logger.error(f"Failed to load facial emotion classifier: {e}")
            raise
    
    def predict_emotion_from_frame(self, frame, model_name: str = None) -> Dict:
        """
        Predict emotion from video frame (numpy array or PIL Image)
        
        Args:
            frame: Video frame as numpy array (BGR/RGB) or PIL Image
            model_name: Optional model name (uses trpakov/vit-face-expression if None)
            
        Returns:
            Dict with emotion predictions in standard format
        """
        try:
            classifier = self.load_facial_emotion_classifier(model_name) if model_name else self.load_facial_emotion_classifier()
            
            # Convert numpy array to PIL Image if needed
            if isinstance(frame, np.ndarray):
                # Convert BGR to RGB if needed (OpenCV uses BGR)
                if len(frame.shape) == 3 and frame.shape[2] == 3:
                    frame = Image.fromarray(frame[..., ::-1])  # BGR to RGB
                else:
                    frame = Image.fromarray(frame)
            
            # Get predictions
            results = classifier(frame)
            
            # Map ViT labels to our emotion format
            emotion_mapping = {
                'angry': 'angry',
                'disgust': 'disgusted',
                'fear': 'fearful',
                'happy': 'happy',
                'sad': 'sad',
                'surprise': 'surprised',
                'neutral': 'neutral'
            }
            
            # Convert to our standard emotion format
            emotions = {
                'neutral': 0.0,
                'happy': 0.0,
                'sad': 0.0,
                'angry': 0.0,
                'fearful': 0.0,
                'disgusted': 0.0,
                'surprised': 0.0
            }
            
            # Map predictions
            for result in results:
                label = result['label'].lower()
                score = result['score'] * 100  # Convert to percentage
                
                # Map to our emotion keys
                for vit_label, our_label in emotion_mapping.items():
                    if vit_label in label:
                        emotions[our_label] = round(score, 2)
                        break
            
            # Find dominant emotion
            dominant_emotion = max(emotions, key=emotions.get)
            confidence = emotions[dominant_emotion] / 100.0  # Convert back to 0-1
            
            return {
                "status": "success",
                "confidence": round(confidence, 2),
                "data": {
                    "emotions": emotions,
                    "dominant_emotion": dominant_emotion
                }
            }
        
        except Exception as e:
            logger.error(f"Facial emotion prediction failed: {e}")
            return {
                "status": "fallback",
                "confidence": 0.0,
                "reason": f"hf_facial_failed: {str(e)}",
                "data": {
                    "emotions": {
                        'neutral': 70.0, 'happy': 15.0, 'sad': 5.0,
                        'angry': 3.0, 'fearful': 2.0, 'disgusted': 3.0, 'surprised': 2.0
                    },
                    "dominant_emotion": "neutral"
                }
            }
    
    def unload_model(self, cache_key: str):
        """Unload a model from memory"""
        if cache_key in self.loaded_models:
            del self.loaded_models[cache_key]
            if self.device == "cuda":
                torch.cuda.empty_cache()
            logger.info(f"Unloaded model: {cache_key}")
    
    def unload_all_models(self):
        """Unload all models from memory"""
        self.loaded_models.clear()
        if self.device == "cuda":
            torch.cuda.empty_cache()
        logger.info("Unloaded all models")


# Global instance
model_manager = HuggingFaceModelManager()


# Convenience functions
def predict_text_emotion(text: str, model_name: str = None) -> Dict:
    """Quick text emotion prediction"""
    return model_manager.predict_emotion_from_text(text, model_name)


def predict_audio_emotion(audio_path: str, model_name: str = None) -> Dict:
    """Quick audio emotion prediction"""
    return model_manager.predict_emotion_from_audio(audio_path, model_name)


def load_your_model(model_path: str, task: str = "text-classification") -> Pipeline:
    """Load your custom HuggingFace model"""
    return model_manager.load_custom_model(model_path, task)


def transcribe_audio_ensemble(audio_path: str) -> Dict:
    """
    Transcribe audio using ensemble of 2 ASR models:
    1. Whisper Base (OpenAI - multilingual, robust)
    2. Wav2Vec2 Large (Facebook - high accuracy for English)
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dict with ensemble transcription results
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        import librosa
        
        # Load audio with librosa
        audio_array, sr = librosa.load(audio_path, sr=16000)
        
        # Model 1: Whisper Base
        whisper_key = "whisper_base"
        if whisper_key not in model_manager.loaded_models:
            logger.info("Loading openai/whisper-base")
            model_manager.loaded_models[whisper_key] = pipeline(
                "automatic-speech-recognition",
                model="openai/whisper-base",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Model 2: Wav2Vec2 Large
        wav2vec_key = "wav2vec2_large"
        if wav2vec_key not in model_manager.loaded_models:
            logger.info("Loading facebook/wav2vec2-large-960h")
            model_manager.loaded_models[wav2vec_key] = pipeline(
                "automatic-speech-recognition",
                model="facebook/wav2vec2-large-960h",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Get transcriptions from both models
        whisper_result = model_manager.loaded_models[whisper_key]({"array": audio_array, "sampling_rate": sr})
        wav2vec_result = model_manager.loaded_models[wav2vec_key]({"array": audio_array, "sampling_rate": sr})
        
        whisper_text = whisper_result.get('text', '')
        wav2vec_text = wav2vec_result.get('text', '')
        
        # Choose the longer/better transcription (usually more complete)
        if len(whisper_text) > len(wav2vec_text):
            primary_text = whisper_text
            primary_model = "whisper-base"
            secondary_text = wav2vec_text
        else:
            primary_text = wav2vec_text
            primary_model = "wav2vec2-large"
            secondary_text = whisper_text
        
        # Calculate word-level metrics
        words = primary_text.split()
        word_count = len(words)
        
        # Calculate confidence based on agreement between models
        # Simple metric: character-level similarity
        def text_similarity(t1, t2):
            if not t1 or not t2:
                return 0.0
            shorter = min(len(t1), len(t2))
            longer = max(len(t1), len(t2))
            if longer == 0:
                return 1.0
            return shorter / longer
        
        agreement = text_similarity(whisper_text.lower(), wav2vec_text.lower())
        confidence = round(agreement, 2)
        
        logger.info(f"ASR Ensemble: {word_count} words, {confidence:.2f} agreement, primary: {primary_model}")
        
        return {
            "status": "success",
            "confidence": confidence,
            "data": {
                "transcript": primary_text,
                "word_count": word_count,
                "primary_model": primary_model,
                "model_transcriptions": {
                    "whisper_base": whisper_text,
                    "wav2vec2_large": wav2vec_text
                },
                "agreement_score": confidence
            }
        }
    
    except Exception as e:
        logger.error(f"ASR ensemble failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"asr_ensemble_failed: {str(e)}",
            "data": {
                "transcript": "",
                "word_count": 0,
                "primary_model": "none",
                "model_transcriptions": {},
                "agreement_score": 0.0
            }
        }


def analyze_text_emotion_ensemble(text: str) -> Dict:
    """
    Analyze text emotion/sentiment using ensemble of 3 models:
    1. Cardiff Twitter RoBERTa (emotion classification)
    2. J-Hartmann Emotion DistilRoBERTa (7 emotions)
    3. DistilBERT SST-2 (sentiment: positive/negative)
    
    Args:
        text: Input text to analyze
        
    Returns:
        Dict with ensemble emotion and sentiment analysis
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        # Model 1: Cardiff Twitter RoBERTa Emotion
        cardiff_key = "text_emotion_cardiff"
        if cardiff_key not in model_manager.loaded_models:
            logger.info("Loading cardiffnlp/twitter-roberta-base-emotion")
            model_manager.loaded_models[cardiff_key] = pipeline(
                "text-classification",
                model="cardiffnlp/twitter-roberta-base-emotion",
                device=0 if model_manager.device == "cuda" else -1,
                top_k=None
            )
        
        # Model 2: J-Hartmann Emotion DistilRoBERTa
        hartmann_key = "text_emotion_hartmann"
        if hartmann_key not in model_manager.loaded_models:
            logger.info("Loading j-hartmann/emotion-english-distilroberta-base")
            model_manager.loaded_models[hartmann_key] = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=0 if model_manager.device == "cuda" else -1,
                top_k=None
            )
        
        # Model 3: DistilBERT Sentiment
        sentiment_key = "text_sentiment_distilbert"
        if sentiment_key not in model_manager.loaded_models:
            logger.info("Loading distilbert-base-uncased-finetuned-sst-2-english")
            model_manager.loaded_models[sentiment_key] = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Get predictions from all 3 models
        cardiff_result = model_manager.loaded_models[cardiff_key](text)
        hartmann_result = model_manager.loaded_models[hartmann_key](text)
        sentiment_result = model_manager.loaded_models[sentiment_key](text)
        
        # Normalize emotion labels
        emotion_map = {
            'joy': 'joy', 'happiness': 'joy', 'happy': 'joy',
            'sadness': 'sadness', 'sad': 'sadness',
            'anger': 'anger', 'angry': 'anger',
            'fear': 'fear', 'fearful': 'fear',
            'disgust': 'disgust', 'disgusted': 'disgust',
            'surprise': 'surprise', 'surprised': 'surprise',
            'neutral': 'neutral', 'optimism': 'neutral'
        }
        
        # Aggregate emotion scores from both emotion models
        emotion_scores = {}
        
        # Cardiff emotions (weight: 0.5)
        for pred in cardiff_result[0]:
            label = emotion_map.get(pred['label'].lower(), pred['label'].lower())
            score = pred['score'] * 0.5
            emotion_scores[label] = emotion_scores.get(label, 0.0) + score
        
        # Hartmann emotions (weight: 0.5)
        for pred in hartmann_result[0]:
            label = emotion_map.get(pred['label'].lower(), pred['label'].lower())
            score = pred['score'] * 0.5
            emotion_scores[label] = emotion_scores.get(label, 0.0) + score
        
        # Normalize to percentages
        total = sum(emotion_scores.values())
        emotions = {k: round((v / total) * 100, 2) for k, v in emotion_scores.items()}
        
        # Get sentiment (positive/negative)
        sentiment_label = sentiment_result[0]['label']  # POSITIVE or NEGATIVE
        sentiment_score = sentiment_result[0]['score']
        
        # Determine dominant emotion
        dominant_emotion = max(emotions, key=emotions.get)
        
        # Calculate reasoning indicators
        reasoning_score = 0.5  # Baseline
        if sentiment_label == "POSITIVE":
            reasoning_score += 0.2 * sentiment_score
        
        # Text complexity (simple heuristic)
        words = text.split()
        avg_word_length = sum(len(w) for w in words) / len(words) if words else 0
        complexity = min(avg_word_length / 10, 1.0)  # Normalize to 0-1
        
        logger.info(f"Text emotion ensemble: {dominant_emotion}, sentiment: {sentiment_label}")
        
        return {
            "status": "success",
            "confidence": max(emotions.values()) / 100,
            "data": {
                "emotions": emotions,
                "dominant_emotion": dominant_emotion,
                "sentiment": {
                    "label": sentiment_label,
                    "score": round(sentiment_score, 3)
                },
                "reasoning_indicators": {
                    "coherence": round(sentiment_score * 10, 1),
                    "complexity": round(complexity * 10, 1),
                    "emotional_tone": round(emotions.get(dominant_emotion, 50) / 10, 1)
                },
                "model_predictions": {
                    "cardiff": cardiff_result[0][0]['label'],
                    "hartmann": hartmann_result[0][0]['label'],
                    "sentiment": sentiment_label
                }
            }
        }
    
    except Exception as e:
        logger.error(f"Text emotion ensemble failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"text_emotion_ensemble_failed: {str(e)}",
            "data": {
                "emotions": {"neutral": 100},
                "dominant_emotion": "neutral",
                "sentiment": {"label": "NEUTRAL", "score": 0.5},
                "reasoning_indicators": {"coherence": 5, "complexity": 5, "emotional_tone": 5}
            }
        }
    """
    Transcribe audio using ensemble of 2 ASR models:
    1. Whisper Base (OpenAI - multilingual, robust)
    2. Wav2Vec2 Large (Facebook - high accuracy for English)
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dict with ensemble transcription results
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        import librosa
        
        # Load audio with librosa
        audio_array, sr = librosa.load(audio_path, sr=16000)
        
        # Model 1: Whisper Base
        whisper_key = "whisper_base"
        if whisper_key not in model_manager.loaded_models:
            logger.info("Loading openai/whisper-base")
            model_manager.loaded_models[whisper_key] = pipeline(
                "automatic-speech-recognition",
                model="openai/whisper-base",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Model 2: Wav2Vec2 Large
        wav2vec_key = "wav2vec2_large"
        if wav2vec_key not in model_manager.loaded_models:
            logger.info("Loading facebook/wav2vec2-large-960h")
            model_manager.loaded_models[wav2vec_key] = pipeline(
                "automatic-speech-recognition",
                model="facebook/wav2vec2-large-960h",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Get transcriptions from both models
        whisper_result = model_manager.loaded_models[whisper_key]({"array": audio_array, "sampling_rate": sr})
        wav2vec_result = model_manager.loaded_models[wav2vec_key]({"array": audio_array, "sampling_rate": sr})
        
        whisper_text = whisper_result.get('text', '')
        wav2vec_text = wav2vec_result.get('text', '')
        
        # Choose the longer/better transcription (usually more complete)
        if len(whisper_text) > len(wav2vec_text):
            primary_text = whisper_text
            primary_model = "whisper-base"
            secondary_text = wav2vec_text
        else:
            primary_text = wav2vec_text
            primary_model = "wav2vec2-large"
            secondary_text = whisper_text
        
        # Calculate word-level metrics
        words = primary_text.split()
        word_count = len(words)
        
        # Calculate confidence based on agreement between models
        # Simple metric: character-level similarity
        def text_similarity(t1, t2):
            if not t1 or not t2:
                return 0.0
            shorter = min(len(t1), len(t2))
            longer = max(len(t1), len(t2))
            if longer == 0:
                return 1.0
            return shorter / longer
        
        agreement = text_similarity(whisper_text.lower(), wav2vec_text.lower())
        confidence = round(agreement, 2)
        
        logger.info(f"ASR Ensemble: {word_count} words, {confidence:.2f} agreement, primary: {primary_model}")
        
        return {
            "status": "success",
            "confidence": confidence,
            "data": {
                "transcript": primary_text,
                "word_count": word_count,
                "primary_model": primary_model,
                "model_transcriptions": {
                    "whisper_base": whisper_text,
                    "wav2vec2_large": wav2vec_text
                },
                "agreement_score": confidence
            }
        }
    
    except Exception as e:
        logger.error(f"ASR ensemble failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"asr_ensemble_failed: {str(e)}",
            "data": {
                "transcript": "",
                "word_count": 0,
                "primary_model": "none",
                "model_transcriptions": {},
                "agreement_score": 0.0
            }
        }


def predict_facial_emotion(frame) -> Dict:
    """
    Predict facial emotion from video frame using ViT model
    
    Args:
        frame: OpenCV frame (BGR numpy array)
        
    Returns:
        Dict with emotion predictions in standardized format
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        from PIL import Image
        import cv2
        
        # Load ViT facial expression model
        cache_key = "vit_face_expression"
        if cache_key not in model_manager.loaded_models:
            logger.info("Loading trpakov/vit-face-expression model")
            model_manager.loaded_models[cache_key] = pipeline(
                "image-classification",
                model="trpakov/vit-face-expression",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        classifier = model_manager.loaded_models[cache_key]
        
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        
        # Get predictions
        results = classifier(pil_image)
        
        # Map ViT labels to our standard emotions
        emotion_mapping = {
            'angry': 'angry',
            'disgust': 'disgusted',
            'fear': 'fearful',
            'happy': 'happy',
            'sad': 'sad',
            'surprise': 'surprised',
            'neutral': 'neutral'
        }
        
        # Convert to our format (percentages)
        emotions = {emotion_mapping.get(r['label'].lower(), 'neutral'): round(r['score'] * 100, 2) for r in results}
        
        # Ensure all emotions are present
        for std_emotion in ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']:
            if std_emotion not in emotions:
                emotions[std_emotion] = 0.0
        
        dominant_emotion = max(emotions, key=emotions.get)
        
        return {
            "status": "success",
            "confidence": emotions[dominant_emotion] / 100,
            "data": {
                "emotions": emotions,
                "dominant_emotion": dominant_emotion
            }
        }
    
    except Exception as e:
        logger.error(f"ViT facial emotion prediction failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"vit_face_failed: {str(e)}",
            "data": {
                "emotions": {"neutral": 70, "happy": 15, "sad": 5, "angry": 3, "fearful": 2, "disgusted": 3, "surprised": 2},
                "dominant_emotion": "neutral"
            }
        }


def predict_speech_emotion_ensemble(audio_path: str) -> Dict:
    """
    Predict emotion from speech using ensemble of 3 models:
    1. Wav2Vec2 XLS-R (multilingual speech emotion)
    2. HuBERT (speech emotion recognition)
    3. Wav2Vec2 Large (English speech emotion)
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dict with ensemble emotion predictions
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        import librosa
        import numpy as np
        
        # Load audio with librosa (no ffmpeg needed)
        audio_array, sr = librosa.load(audio_path, sr=16000)
        
        # Model 1: Wav2Vec2 XLS-R (best multilingual)
        model1_key = "speech_emotion_xlsr"
        if model1_key not in model_manager.loaded_models:
            logger.info("Loading ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition")
            model_manager.loaded_models[model1_key] = pipeline(
                "audio-classification",
                model="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Model 2: HuBERT (robust speech emotion)
        model2_key = "speech_emotion_hubert"
        if model2_key not in model_manager.loaded_models:
            logger.info("Loading superb/hubert-base-superb-er")
            model_manager.loaded_models[model2_key] = pipeline(
                "audio-classification",
                model="superb/hubert-base-superb-er",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Model 3: Wav2Vec2 (fine-tuned for emotions)
        model3_key = "speech_emotion_wav2vec2"
        if model3_key not in model_manager.loaded_models:
            logger.info("Loading harshit345/xlsr-wav2vec-speech-emotion-recognition")
            model_manager.loaded_models[model3_key] = pipeline(
                "audio-classification",
                model="harshit345/xlsr-wav2vec-speech-emotion-recognition",
                device=0 if model_manager.device == "cuda" else -1
            )
        
        # Get predictions from all 3 models using the loaded audio array
        result1 = model_manager.loaded_models[model1_key]({"array": audio_array, "sampling_rate": sr})
        result2 = model_manager.loaded_models[model2_key]({"array": audio_array, "sampling_rate": sr})
        result3 = model_manager.loaded_models[model3_key]({"array": audio_array, "sampling_rate": sr})
        
        # Normalize emotion labels to standard format
        emotion_map = {
            'angry': 'angry', 'anger': 'angry', 'ang': 'angry',
            'disgust': 'disgusted', 'dis': 'disgusted',
            'fear': 'fearful', 'fea': 'fearful',
            'happy': 'happy', 'hap': 'happy', 'happiness': 'happy',
            'sad': 'sad', 'sadness': 'sad',
            'surprise': 'surprised', 'sur': 'surprised',
            'neutral': 'neutral', 'neu': 'neutral', 'calm': 'neutral'
        }
        
        # Aggregate predictions (weighted ensemble)
        emotion_scores = {}
        weights = [0.4, 0.35, 0.25]  # XLS-R gets highest weight
        
        for result, weight in zip([result1, result2, result3], weights):
            for pred in result:
                label = emotion_map.get(pred['label'].lower(), 'neutral')
                score = pred['score'] * weight
                emotion_scores[label] = emotion_scores.get(label, 0.0) + score
        
        # Normalize to percentages
        total = sum(emotion_scores.values())
        emotions = {k: round((v / total) * 100, 2) for k, v in emotion_scores.items()}
        
        # Ensure all standard emotions are present
        for std_emotion in ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']:
            if std_emotion not in emotions:
                emotions[std_emotion] = 0.0
        
        dominant_emotion = max(emotions, key=emotions.get)
        confidence = emotions[dominant_emotion] / 100
        
        logger.info(f"Speech emotion ensemble: {dominant_emotion} ({confidence:.2f})")
        
        return {
            "status": "success",
            "confidence": confidence,
            "data": {
                "emotions": emotions,
                "dominant_emotion": dominant_emotion,
                "model_predictions": {
                    "xlsr": result1[0]['label'],
                    "hubert": result2[0]['label'],
                    "wav2vec2": result3[0]['label']
                }
            }
        }
    
    except Exception as e:
        logger.error(f"Speech emotion ensemble failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"speech_emotion_ensemble_failed: {str(e)}",
            "data": {
                "emotions": {"neutral": 50, "happy": 20, "sad": 10, "angry": 10, "fearful": 5, "disgusted": 3, "surprised": 2},
                "dominant_emotion": "neutral"
            }
        }


def predict_speech_emotion_single(audio_path: str) -> Dict:
    """
    Predict emotion from speech using SINGLE best model (faster than ensemble)
    Uses: Wav2Vec2 XLS-R (best accuracy, already loaded at startup)
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Dict with emotion predictions
    """
    if not TRANSFORMERS_AVAILABLE:
        raise ImportError("transformers not installed")
    
    try:
        import librosa
        import numpy as np
        
        # Load audio
        audio_array, sr = librosa.load(audio_path, sr=16000)
        
        # Use single best model: Wav2Vec2 XLS-R (on CPU to save GPU memory)
        model_key = "speech_emotion_xlsr"
        if model_key not in model_manager.loaded_models:
            logger.info("Loading ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition (CPU)")
            model_manager.loaded_models[model_key] = pipeline(
                "audio-classification",
                model="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition",
                device=-1  # Force CPU to avoid GPU OOM (model is ~300MB)
            )
        
        # Get prediction
        result = model_manager.loaded_models[model_key]({"array": audio_array, "sampling_rate": sr})
        
        # Normalize emotion labels
        emotion_map = {
            'angry': 'angry', 'anger': 'angry', 'ang': 'angry',
            'disgust': 'disgusted', 'dis': 'disgusted',
            'fear': 'fearful', 'fea': 'fearful',
            'happy': 'happy', 'hap': 'happy', 'happiness': 'happy',
            'sad': 'sad', 'sadness': 'sad',
            'surprise': 'surprised', 'sur': 'surprised',
            'neutral': 'neutral', 'neu': 'neutral', 'calm': 'neutral'
        }
        
        # Convert to percentages
        emotions = {}
        for pred in result:
            label = emotion_map.get(pred['label'].lower(), 'neutral')
            emotions[label] = round(pred['score'] * 100, 2)
        
        # Ensure all standard emotions present
        for std_emotion in ['neutral', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised']:
            if std_emotion not in emotions:
                emotions[std_emotion] = 0.0
        
        dominant_emotion = max(emotions, key=emotions.get)
        confidence = emotions[dominant_emotion] / 100
        
        logger.info(f"Speech emotion (single model): {dominant_emotion} ({confidence:.2f})")
        
        return {
            "status": "success",
            "confidence": confidence,
            "data": {
                "emotions": emotions,
                "dominant_emotion": dominant_emotion
            }
        }
    
    except Exception as e:
        logger.error(f"Speech emotion prediction failed: {e}")
        return {
            "status": "fallback",
            "confidence": 0.0,
            "reason": f"speech_emotion_failed: {str(e)}",
            "data": {
                "emotions": {"neutral": 50, "happy": 20, "sad": 10, "angry": 10, "fearful": 5, "disgusted": 3, "surprised": 2},
                "dominant_emotion": "neutral"
            }
        }


def predict_facial_emotion(frame, model_name: str = None) -> Dict:
    """Quick facial emotion prediction from video frame"""
    return model_manager.predict_emotion_from_frame(frame, model_name)
