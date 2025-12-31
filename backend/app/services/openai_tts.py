"""
OpenAI Text-to-Speech Service
High-quality voice generation using OpenAI's TTS API
"""

import os
import logging
from typing import Optional, Literal
from openai import OpenAI

logger = logging.getLogger(__name__)

VoiceType = Literal["alloy", "echo", "fable", "onyx", "nova", "shimmer"]


class OpenAITTS:
    """OpenAI Text-to-Speech service for voice interviewer"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI TTS
        
        Args:
            api_key: OpenAI API key (optional, will use env var if not provided)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("OpenAI API key not found. TTS will not be available.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key)
        
        # Voice mapping for different question types
        self.voices = {
            "alloy": "Neutral, balanced",
            "echo": "Male, calm, professional",
            "fable": "British accent, warm",
            "onyx": "Deep male, authoritative",
            "nova": "Female, friendly, energetic",
            "shimmer": "Female, warm, empathetic"
        }
        
        # Default voice (warm, empathetic female for interviewing)
        self.default_voice: VoiceType = "shimmer"
        
    def generate_speech(
        self,
        text: str,
        voice: VoiceType = "shimmer",
        model: str = "tts-1",
        speed: float = 1.0
    ) -> Optional[bytes]:
        """
        Generate speech audio from text
        
        Args:
            text: Text to convert to speech
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            model: Model to use (tts-1 or tts-1-hd for higher quality)
            speed: Speech speed (0.25 to 4.0, default 1.0)
            
        Returns:
            Audio bytes (MP3 format) or None if failed
        """
        if not self.client:
            logger.error("Cannot generate speech: OpenAI client not initialized")
            return None
        
        try:
            logger.info(f"Generating speech for text (length: {len(text)} chars, voice: {voice})")
            
            response = self.client.audio.speech.create(
                model=model,
                voice=voice,
                input=text,
                speed=speed
            )
            
            audio_bytes = response.content
            logger.info(f"Generated audio: {len(audio_bytes)} bytes")
            return audio_bytes
            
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
        # Select voice and speed based on question type
        voice_settings = {
            "baseline": {
                "voice": "shimmer",
                "speed": 0.95,
                "description": "Warm, welcoming tone"
            },
            "positive": {
                "voice": "nova",
                "speed": 1.0,
                "description": "Encouraging, positive tone"
            },
            "negative": {
                "voice": "shimmer",
                "speed": 0.9,
                "description": "Empathetic, patient tone"
            },
            "stress": {
                "voice": "onyx",
                "speed": 1.1,
                "description": "Slightly urgent, focused tone"
            },
            "cognitive": {
                "voice": "echo",
                "speed": 0.95,
                "description": "Curious, interested tone"
            },
            "adaptability": {
                "voice": "shimmer",
                "speed": 0.95,
                "description": "Thoughtful, open tone"
            }
        }
        
        settings = voice_settings.get(question_type, voice_settings["baseline"])
        
        logger.info(f"Generating audio for {question_type} question with {settings['description']}")
        
        audio_bytes = self.generate_speech(
            text=question_text,
            voice=settings["voice"],
            speed=settings["speed"]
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
            voice="shimmer",
            speed=0.95
        )
        
        if audio_bytes and save_path:
            try:
                with open(save_path, "wb") as f:
                    f.write(audio_bytes)
                logger.info(f"Saved acknowledgment audio to {save_path}")
            except Exception as e:
                logger.error(f"Failed to save acknowledgment audio: {e}")
        
        return audio_bytes


def test_openai_tts() -> bool:
    """
    Test OpenAI TTS connection
    
    Returns:
        True if connection successful, False otherwise
    """
    tts = OpenAITTS()
    
    if not tts.client:
        logger.error("No OpenAI client initialized")
        return False
    
    # Test with simple text
    audio = tts.generate_speech("Hello, this is a test.", voice="shimmer")
    
    if audio:
        logger.info("✅ OpenAI TTS is working")
        return True
    else:
        logger.error("❌ OpenAI TTS connection failed")
        return False
