"""
ElevenLabs Text-to-Speech Service
High-quality voice generation for interview questions
"""

import os
import logging
from typing import Optional, Dict
import requests
import json

logger = logging.getLogger(__name__)


class ElevenLabsTTS:
    """ElevenLabs Text-to-Speech service for voice interviewer"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ElevenLabs TTS
        
        Args:
            api_key: ElevenLabs API key (optional, will use env var if not provided)
        """
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            logger.warning("ElevenLabs API key not found. TTS will not be available.")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        
        # Voice options (IDs from ElevenLabs)
        self.voices = {
            "rachel": "21m00Tcm4TlvDq8ikWAM",  # Female, calm, professional
            "adam": "pNInz6obpgDQGcFmaJgB",    # Male, deep, confident
            "domi": "AZnzlk1XvdvUeBnXmlld",    # Female, warm, empathetic
            "elli": "MF3mGyEYCl7XYWbV9V6O",    # Female, younger, friendly
            "josh": "TxGEqnHWrfWFTfGW9XjX",    # Male, warm, trustworthy
            "bella": "EXAVITQu4vr4xnSDxMaL",   # Female, soft, nurturing
            "antoni": "ErXwobaYiN019PkySvjV",  # Male, authoritative
        }
        
        # Default voice (warm female for empathetic interviewing)
        self.default_voice = "rachel"
        
    def get_available_voices(self) -> Dict:
        """
        Get list of available voices from ElevenLabs
        
        Returns:
            Dictionary of voice information
        """
        if not self.api_key:
            return {"error": "API key not configured"}
        
        try:
            headers = {"xi-api-key": self.api_key}
            response = requests.get(f"{self.base_url}/voices", headers=headers)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch voices: {e}")
            return {"error": str(e)}
    
    def generate_speech(
        self,
        text: str,
        voice_id: Optional[str] = None,
        model: str = "eleven_multilingual_v2",
        stability: float = 0.5,
        similarity_boost: float = 0.75,
        style: float = 0.0,
        use_speaker_boost: bool = True
    ) -> Optional[bytes]:
        """
        Generate speech audio from text
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID (defaults to rachel)
            model: Model to use (eleven_multilingual_v2 recommended)
            stability: Voice stability (0-1, higher = more stable/monotone)
            similarity_boost: Voice clarity (0-1, higher = closer to original)
            style: Style exaggeration (0-1, higher = more expressive)
            use_speaker_boost: Enhance voice characteristics
            
        Returns:
            Audio bytes (MP3 format) or None if failed
        """
        if not self.api_key:
            logger.error("Cannot generate speech: API key not configured")
            return None
        
        if not voice_id:
            voice_id = self.voices[self.default_voice]
        
        try:
            url = f"{self.base_url}/text-to-speech/{voice_id}"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": model,
                "voice_settings": {
                    "stability": stability,
                    "similarity_boost": similarity_boost,
                    "style": style,
                    "use_speaker_boost": use_speaker_boost
                }
            }
            
            logger.info(f"Generating speech for text (length: {len(text)} chars)")
            response = requests.post(url, json=data, headers=headers, timeout=30)
            response.raise_for_status()
            
            audio_bytes = response.content
            logger.info(f"Generated audio: {len(audio_bytes)} bytes")
            return audio_bytes
            
        except requests.exceptions.RequestException as e:
            logger.error(f"ElevenLabs API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Speech generation failed: {e}", exc_info=True)
            return None
    
    def generate_question_audio(
        self,
        question_text: str,
        question_type: str = "baseline",
        save_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        Generate audio for interview question with appropriate voice settings
        
        Args:
            question_text: Question text
            question_type: Type of question (baseline, positive, negative, stress, cognitive, adaptability)
            save_path: Optional path to save audio file
            
        Returns:
            Audio bytes or None
        """
        # Adjust voice parameters based on question type
        voice_settings = {
            "baseline": {
                "stability": 0.6,
                "similarity_boost": 0.75,
                "style": 0.0,
                "description": "Warm, welcoming tone"
            },
            "positive": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.2,
                "description": "Encouraging, positive tone"
            },
            "negative": {
                "stability": 0.7,
                "similarity_boost": 0.8,
                "style": 0.0,
                "description": "Empathetic, patient tone"
            },
            "stress": {
                "stability": 0.4,
                "similarity_boost": 0.7,
                "style": 0.3,
                "description": "Slightly urgent, focused tone"
            },
            "cognitive": {
                "stability": 0.6,
                "similarity_boost": 0.75,
                "style": 0.1,
                "description": "Curious, interested tone"
            },
            "adaptability": {
                "stability": 0.6,
                "similarity_boost": 0.75,
                "style": 0.1,
                "description": "Thoughtful, open tone"
            }
        }
        
        settings = voice_settings.get(question_type, voice_settings["baseline"])
        
        logger.info(f"Generating audio for {question_type} question with {settings['description']}")
        
        audio_bytes = self.generate_speech(
            text=question_text,
            stability=settings["stability"],
            similarity_boost=settings["similarity_boost"],
            style=settings["style"]
        )
        
        if audio_bytes and save_path:
            try:
                with open(save_path, "wb") as f:
                    f.write(audio_bytes)
                logger.info(f"Saved audio to {save_path}")
            except Exception as e:
                logger.error(f"Failed to save audio: {e}")
        
        return audio_bytes
    
    def generate_acknowledgment_audio(
        self,
        acknowledgment_text: str,
        save_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        Generate audio for acknowledgment/thank you message
        
        Args:
            acknowledgment_text: Acknowledgment text
            save_path: Optional path to save audio file
            
        Returns:
            Audio bytes or None
        """
        logger.info("Generating acknowledgment audio")
        
        audio_bytes = self.generate_speech(
            text=acknowledgment_text,
            stability=0.7,  # More stable for short responses
            similarity_boost=0.8,
            style=0.1
        )
        
        if audio_bytes and save_path:
            try:
                with open(save_path, "wb") as f:
                    f.write(audio_bytes)
                logger.info(f"Saved acknowledgment audio to {save_path}")
            except Exception as e:
                logger.error(f"Failed to save acknowledgment audio: {e}")
        
        return audio_bytes


# Convenience functions
def generate_interview_audio(
    question_text: str,
    question_type: str = "baseline"
) -> Optional[bytes]:
    """
    Generate audio for interview question
    
    Args:
        question_text: Question text
        question_type: Type of question
        
    Returns:
        Audio bytes or None
    """
    tts = ElevenLabsTTS()
    return tts.generate_question_audio(question_text, question_type)


def test_elevenlabs_connection() -> bool:
    """
    Test ElevenLabs API connection
    
    Returns:
        True if connection successful, False otherwise
    """
    tts = ElevenLabsTTS()
    
    if not tts.api_key:
        logger.error("No API key configured")
        return False
    
    # Test with simple text
    audio = tts.generate_speech("Hello, this is a test.", stability=0.5)
    
    if audio:
        logger.info("✅ ElevenLabs connection successful")
        return True
    else:
        logger.error("❌ ElevenLabs connection failed")
        return False
